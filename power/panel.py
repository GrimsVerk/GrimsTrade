"""Build the panel every model reads. python panel.py OUT.npz LASTDAY
Day D row holds: P = prices of D (the target). X = inputs for D that were public before D's auction: weather from the 00Z run of D-1, calendar.
Models may use P[:D] (all prices through D-1) and X[:D+1]. Days are Brussels days in every zone, as the auctions count them."""
import os,sys,datetime as DT,numpy as np,pandas as pd,holidays
import entsoe; from zones import ZONES
ZN=list(ZONES); D0='2021-01-01'   # Italy's present zones start on this day
HERE=os.path.dirname(os.path.abspath(__file__)); _m=np.load(f'{HERE}/masks.npz'); assert [str(x) for x in _m['zones']]==ZN,'masks.npz is for other zones: run masks.py'
ROW,COL,WGT=_m['row'].astype(int),_m['col'].astype(int),_m['w'].astype('f4')   # which weather cells speak for which zone
WX={'wx':'data/wxfeat.npz','ec':'data/wxec.npz'}   # raw folder of each weather model -> its table [day,zone,(temp,wind,sun,wind at sea),24]
def curve(w): # rough fleet power curve
    return 1/(1+np.exp(-(w-8.5)/1.6))
def weather(days,folder):
    """The 00Z run of the day before, for the 24 local hours of each day. wx = GFS (wind at 100 m), ec = ECMWF (10 m wind, scaled up). Days without a file stay empty."""
    H=np.full((len(days),len(ZN),4,24),np.nan,'f4'); st=np.arange(24,49,3); mid=st[1:]-1.5
    for i,d in enumerate(days):
        f=f'{folder}/{d-pd.Timedelta(days=1):%Y%m%d}.npz'
        if not os.path.exists(f): continue
        a=np.load(f)['a'][:,:,ROW,COL].astype('f4'); off=int(round((pd.Timestamp(d,tz='Europe/Brussels').tz_convert('UTC')-pd.Timestamp(d,tz='UTC')).total_seconds()/3600)); t=np.arange(24)+off+24+.5   # off: -1 or -2
        pw=curve(np.hypot(a[1],a[2]) if folder=='wx' else a[1]*1.4)
        for q,(x,s) in enumerate(((a[0],st),(pw,st),(a[3][1:],mid),(pw,st))):
            y=x@WGT[:,q].T; k=np.clip(np.searchsorted(s,t)-1,0,len(s)-2); g=np.clip((t-s[k])/(s[k+1]-s[k]),0,1)[:,None]; H[i,:,q]=(y[k]*(1-g)+y[k+1]*g).T
    return H
def consensus(H,E,fit=400):
    """Average of the two weather models. ECMWF is first mapped to the GFS scale per zone and variable, on its first 400 days only; where it is missing, GFS alone."""
    O=H.copy()
    for v in range(4):
        for j in range(H.shape[1]):
            e=np.isfinite(E[:,j,v]).all(1); h=np.isfinite(H[:,j,v]).all(1); ok=e&h; k=np.where(ok)[0][:fit]
            if len(k)<60: continue
            x,y=E[k,j,v].ravel(),H[k,j,v].ravel(); b=((x-x.mean())*(y-y.mean())).mean()/x.var(); m=(E[:,j,v]-x.mean())*b+y.mean(); O[ok,j,v]=.5*H[ok,j,v]+.5*m[ok]; O[e&~h,j,v]=m[e&~h]
    return O
def tidy(P):
    """At most two missing hours of a day are filled from the hours beside them (the clock change in spring); a day with more is empty. Returns prices and which hours are real."""
    real=np.isfinite(P); n=(~real).sum(2); P=P.copy(); h=np.arange(24)
    for t,j in np.argwhere(n>0):
        P[t,j]=np.interp(h,h[real[t,j]],P[t,j][real[t,j]]) if n[t,j]<=2 else np.nan
    return P,real
def tables(days,new=None):
    """Both weather tables up to the last of `days`. What is stored is used; only days beyond it, and those from `new` on, are worked out from the raw files."""
    r={}
    for folder,f in WX.items():
        old=np.load(f)['H'] if os.path.exists(f) else np.empty((0,len(ZN),4,24),'f4'); n=min(len(old),len(days) if new is None else int(np.searchsorted(days,pd.Timestamp(new))))
        r[folder]=np.concatenate([old[:n],weather(days[n:],folder)]) if n<len(days) else old[:n]
        if n<len(days): np.savez(f+'.tmp.npz',H=r[folder]); os.replace(f+'.tmp.npz',f)
    return r['wx'],r['ec']
def build(P,real,last,out,new=None):
    """P, real: [day,zone,24] from D0 to `last`, as entsoe.table gives them (a last row that is still unknown may be empty)."""
    days=pd.date_range(D0,last); assert P.shape==(len(days),len(ZN),24),P.shape; P,real=tidy(np.where(real,P,np.nan)); H,E=tables(days,new)
    cal={c:holidays.country_holidays(c,years=range(2021,days[-1].year+2)) for c in {v[1] for v in ZONES.values()}}; hol=np.array([[d.date() in cal[ZONES[k][1]] for d in days] for k in ZN],'f4').T
    np.savez(out,days=days.strftime('%Y-%m-%d').values.astype('U10'),zones=np.array(ZN),nb=np.array([ZONES[k][2] for k in ZN]),area=np.array([ZONES[k][1] for k in ZN]),P=P,real=real,H=consensus(H,E),F=np.zeros((len(days),3)),hol=hol)   # F: no fuel prices (the only daily source reachable is one the project excludes)
    return P,H
def from_store(last,out,sealed=False,where=None,first=D0,hide_last=False,new=None):
    """The panel from the stored ENTSO-E prices. first: prices before it are left empty (the live desk fetches only what the models look back on).
    hide_last: the last day is the one to forecast; its price is kept out even if the store has it."""
    a,b,l=DT.date.fromisoformat(D0),DT.date.fromisoformat(first),DT.date.fromisoformat(last)-DT.timedelta(int(hide_last)); P,R=entsoe.table(b,l,ZN,where,sealed); up,down=(b-a).days,int(hide_last); pad=lambda x,v:np.concatenate([np.full((up,)+x.shape[1:],v,x.dtype),x,np.full((down,)+x.shape[1:],v,x.dtype)])
    return build(pad(P,np.nan),pad(R,False),last,out,new)
if __name__=='__main__':
    P,H=from_store(sys.argv[2],sys.argv[1]); m=np.isnan(P).any(2); s=[int(np.argmin(m[:,j])) for j in range(len(ZN))]; print(P.shape,'days without a full price per zone after its first:',{k:int(m[s[j]:,j].sum()) for j,k in enumerate(ZN) if m[s[j]:,j].any()}); print('days without GFS weather',int(np.isnan(H).any((1,2,3)).sum()))
