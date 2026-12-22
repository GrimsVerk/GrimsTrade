"""Build the panel every model reads. python panel.py PRICES.pkl OUT.npz LASTDAY
Day D row holds: P = prices of D (the target). X = inputs for D that were public before D's auction (11:00 UTC on D-1):
weather from the 00Z run of D-1, fuel closes up to D-2, calendar. Models may use P[:D] (all prices through D-1) and X[:D+1]."""
import sys,json,os,numpy as np,pandas as pd,holidays,shapely,requests,datetime as DT
Z={'AT':'Austria','BE':'Belgium','BG':'Bulgaria','HR':'Croatia','CZ':'Czechia','DK':'Denmark','EE':'Estonia','FI':'Finland','FR':'France','DE':'Germany','GR':'Greece','HU':'Hungary','IE':'Ireland','IT':'Italy','LV':'Latvia','LT':'Lithuania','ME':'Montenegro','NL':'Netherlands','MK':'North Macedonia','NO':'Norway','PL':'Poland','PT':'Portugal','RO':'Romania','RS':'Serbia','SK':'Slovakia','SI':'Slovenia','ES':'Spain','SE':'Sweden','CH':'Switzerland','GB':'United Kingdom'}
ZN=list(Z); D0='2021-01-01'
LA=np.arange(71,34.4,-.5); LO=np.arange(-11,31.1,.5)
OFF={'DE':[(54,7),(54.5,13.5)],'NL':[(53,4),(52,3.5)],'BE':[(51.5,3)],'DK':[(56,7.5),(55.5,7.5),(56.5,11)],'GB':[(54,1.5),(53.5,1.5),(52,2),(58,-2.5),(55,2)],'FR':[(47,-2.5),(50,0)],'SE':[(56,12.5),(57,18)],'PL':[(55,17)],'NO':[(59,3)],'IE':[(53,-6)]}
def masks():
    g=json.load(open('data/ne50.json'))['features']; xx,yy=np.meshgrid(LO,LA); M={}
    for k,v in Z.items():
        for f in g:
            p=f['properties']
            if p['ISO_A2_EH']==k or p['ADMIN']==v:
                m=shapely.contains_xy(shapely.from_geojson(json.dumps(f['geometry'])),xx,yy); break
        if m.sum()<2: raise Exception(k)
        M[k]=m
    return M
def curve(w): # rough fleet power curve
    return 1/(1+np.exp(-(w-8.5)/1.6))
def weather(days):
    M=masks(); n=len(days); H=np.full((n,len(ZN),4,24),np.nan,'f4'); G=np.full((n,3,5,10,11),np.nan,'f4') # G: coarse map temp,wind,sun
    for i,d in enumerate(days):
        f=f'wx/{d-pd.Timedelta(days=1):%Y%m%d}.npz'
        if not os.path.exists(f): continue
        a=np.load(f)['a'].astype('f4'); off=int(round((pd.Timestamp(d,tz='Europe/Brussels').tz_convert('UTC')-pd.Timestamp(d,tz='UTC')).total_seconds()/3600)) # -1 or -2
        t=np.arange(24)+off+24+.5; ws=np.hypot(a[1],a[2]); pw=curve(ws); st=np.arange(24,49,3); mid=st[1:]-1.5
        for j,k in enumerate(ZN):
            m=M[k]; te=a[0][:,m].mean(1); wi=pw[:,m].mean(1); so=a[3][1:][:,m].mean(1)
            H[i,j,0]=np.interp(t,st,te); H[i,j,1]=np.interp(t,st,wi); H[i,j,2]=np.interp(t,mid,so)
            if k in OFF: q=[(int(round((71-y)*2)),int(round((x+11)*2))) for y,x in OFF[k]]; H[i,j,3]=np.interp(t,st,np.mean([pw[:,u,v] for u,v in q],0))
            else: H[i,j,3]=H[i,j,1]
        c=lambda z:np.stack([z[s][:70,:77].reshape(10,7,11,7).mean((1,3)) for s in (0,2,4,6,8)])
        G[i,0]=c(a[0]); G[i,1]=c(pw); sr=np.concatenate([a[3][1:2],a[3][1:]]); G[i,2]=c(sr)
    return H,G
def weather2(days):
    M=masks(); n=len(days); H=np.full((n,len(ZN),4,24),np.nan,'f4')
    for i,d in enumerate(days):
        f=f'ec/{d-pd.Timedelta(days=1):%Y%m%d}.npz'
        if not os.path.exists(f): continue
        a=np.load(f)['a'].astype('f4'); off=int(round((pd.Timestamp(d,tz='Europe/Brussels').tz_convert('UTC')-pd.Timestamp(d,tz='UTC')).total_seconds()/3600)); t=np.arange(24)+off+24+.5; st=np.arange(24,49,3); mid=st[1:]-1.5; pw=curve(a[1]*1.4)
        for j,k in enumerate(ZN):
            m=M[k]; H[i,j,0]=np.interp(t,st,a[0][:,m].mean(1)); H[i,j,1]=np.interp(t,st,pw[:,m].mean(1)); H[i,j,2]=np.interp(t,mid,a[3][1:][:,m].mean(1)); H[i,j,3]=H[i,j,1]
            if k in OFF: q=[(int(round((71-y)*2)),int(round((x+11)*2))) for y,x in OFF[k]]; H[i,j,3]=np.interp(t,st,np.mean([pw[:,u,v] for u,v in q],0))
    return H
def consensus(H,E,fit=400):
    """Average of the two weather models. ECMWF is first mapped to the GFS scale per zone and variable, on its first 400 days only; where it is missing, GFS alone."""
    O=H.copy()
    for v in range(4):
        for j in range(H.shape[1]):
            ok=np.isfinite(E[:,j,v]).all(1)&np.isfinite(H[:,j,v]).all(1); k=np.where(ok)[0][:fit]
            if len(k)<60: continue
            x,y=E[k,j,v].ravel(),H[k,j,v].ravel(); b=((x-x.mean())*(y-y.mean())).mean()/x.var(); m=(E[:,j,v]-x.mean())*b+y.mean(); O[ok,j,v]=.5*H[ok,j,v]+.5*m[ok]
            only=np.isfinite(E[:,j,v]).all(1)&~np.isfinite(H[:,j,v]).all(1); O[only,j,v]=m[only]
    return O
def fuels(days):
    out=[]
    for s in ('TTF=F','MTF=F','CO2.L'):
        r=requests.get(f'https://query1.finance.yahoo.com/v8/finance/chart/{s}',params=dict(period1=1600000000,period2=int(days[-1].timestamp())+86400,interval='1d'),headers={'User-Agent':'Mozilla/5.0'},timeout=60).json()['chart']['result'][0]
        x=pd.Series(r['indicators']['quote'][0]['close'],index=pd.to_datetime(r['timestamp'],unit='s').normalize()).dropna(); x=x[~x.index.duplicated()]
        out.append(x.reindex(pd.date_range(x.index[0],days[-1])).ffill().reindex(days-pd.Timedelta(days=2)).values)  # closes through D-2
    return np.stack(out,1)
def prices(pk,days):
    d=pd.read_pickle(pk) if isinstance(pk,str) else pk; P=np.full((len(days),len(ZN),24),np.nan); global RAW; RAW=np.zeros((len(days),len(ZN),24),bool)
    for j,k in enumerate(ZN):
        x=d[d.country==Z[k]].groupby('utc').price.mean(); loc=x.index.tz_localize('UTC').tz_convert('Europe/Brussels')
        t=x.groupby([loc.tz_localize(None).normalize(),loc.hour]).mean().unstack().reindex(days)   # DST: autumn doubles averaged
        t=t.reindex(columns=range(24)); 
        ok=t.isna().sum(axis=1)<=2; RAW[:,j]=t.notna().values; t=t.interpolate(axis=1,limit_direction='both').where(ok)      # spring gap filled
        P[:,j]=t.values
    return P
def build(pk,last,out,wxcache='data/wxfeat.npz'):
    days=pd.date_range(D0,last); P=prices(pk,days)
    if os.path.exists(wxcache) and len((c:=np.load(wxcache))['H'])>=len(days): H,G=c['H'][:len(days)],c['G'][:len(days)]
    else: H,G=weather(days); np.savez(wxcache,H=H,G=G)
    F=fuels(days); hol=np.array([[d.date() in h for d in days] for h in [holidays.country_holidays(k,years=range(2021,2028)) for k in ZN]],'f4').T
    np.savez(out,days=days.strftime('%Y-%m-%d').values.astype('U10'),zones=np.array(ZN),P=P,real=RAW,**dict(H=(consensus(H,np.load('data/wxec.npz')['H'][:len(days)]) if os.path.exists('data/wxec.npz') and not os.environ.get('NOEC') else H),G=G,F=F,hol=hol))
    return P,H,F
if __name__=='__main__':
    P,H,F=build(sys.argv[1],sys.argv[3],sys.argv[2]); print(P.shape); m=np.isnan(P).any(2)
    print('missing days per zone',{k:int(m[:,j].sum()) for j,k in enumerate(ZN) if m[:,j].any()}); print('missing weather',int(np.isnan(H).any((1,2,3)).sum()),'missing fuel',np.isnan(F).sum(0))
    print('wx zone means',{k:[round(float(np.nanmean(H[:,j,q])),2) for q in range(4)] for j,k in enumerate(ZN)})
    print('last-year-of-dev mean, sd, share<0',{k:(round(np.nanmean(P[-365:,j]),1),round(np.nanstd(P[-365:,j]),1),round((P[-365:,j]<0).mean(),3)) for j,k in enumerate(ZN)})
