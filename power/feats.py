"""Shared cross-border inputs. Everything for day t uses P[:t] and weather/fuel/calendar rows <= t."""
import numpy as np,warnings; warnings.filterwarnings("ignore",message="Mean of empty slice|All-NaN slice")
def lag(a,k): return np.concatenate([np.full((k,)+a.shape[1:],np.nan),a[:-k]])
def load(pn):
    z=np.load(pn); D={k:z[k] for k in z.files}
    for k in ('P','H','F','hol'): D[k]=D[k].astype('f8')
    D['zones']=[str(x) for x in D['zones']]; dv=D['days'].astype('datetime64[D]'); D['dow']=(dv.view('i8')+3)%7; D['doy']=(dv-dv.astype('datetime64[Y]').astype('datetime64[D]')).astype(int)
    zn=D['zones']; D['nb']=[[zn.index(k) for k in str(x).split()] for x in D['nb']]; ar=[str(x) for x in D['area']]; D['areas']=[[j for j,a in enumerate(ar) if a==c] for c in dict.fromkeys(ar)]   # neighbours, and the zones of each country
    D['Pf']=before(ffill(D['P']),D['nb']); D['H']=ffill(D['H']); D['F']=ffill(D['F']); D['W']=np.stack([D['H'][:,:,0],.6*D['H'][:,:,1]+.4*D['H'][:,:,3],D['H'][:,:,2]],2)  # temp, wind, sun
    D['WA'],D['PA']=[np.stack([D[k][:,g].mean(1) for g in D['areas']],1) for k in ('W','Pf')]   # the same per country: enough for far-away influences, and a third fewer inputs
    return D
def ffill(a): # past-only fill
    a=a.copy()
    for t in range(1,len(a)): m=~np.isfinite(a[t]); a[t][m]=a[t-1][m]
    return a
def before(P,nb):
    """Prices of the days before a zone's own history starts: the mean of its neighbours that day, or of all zones. Only ever used as an input; such days are never learned from."""
    P=P.copy(); miss=~np.isfinite(P).all(2)
    for _ in range(3):
        for j in range(P.shape[1]):
            r=np.where(miss[:,j])[0]
            if len(r): P[r,j]=np.nanmean(P[r][:,nb[j]],1); 
        miss=~np.isfinite(P).all(2)
        if not miss.any(): break
    for t,j in np.argwhere(miss): P[t,j]=np.nanmean(P[t],0) if np.isfinite(P[t]).any() else np.nan
    return P
def blk(a,k=6): return a.reshape(a.shape[:-1]+(k,24//k)).mean(-1)
import os
VAR=os.environ.get('VAR','ans')
def wide(D,j):
    """own lags hourly, own weather hourly, neighbours in 4-hour blocks"""
    P,W,F=D['Pf'],D['W'],D['F']; nb=D['nb'][j]; n=len(P); WA,PA=D['WA'],D['PA']
    c=[lag(P[:,j],k) for k in (1,2,3,7)]+[W[:,j,q] for q in range(3)]+[blk(lag(W[:,j,q],k)) for q in range(3) for k in (1,7)]
    c+=[blk(W[:,i,q]) for i in nb for q in range(3)]+[blk(lag(P[:,i],1)) for i in nb]+[blk(W[:,i,q]-lag(W[:,i,q],1)) for i in [j]+nb[:3] for q in (1,2)]
    m=np.stack([lag(P[:,j],k) for k in range(1,8)]); c+=[blk(m.mean(0)),np.nan_to_num(F),blk(WA[:,:,1].mean(1)),blk(WA[:,:,2].mean(1)),lag(P[:,j],1)[:,[23]]]
    if 'a' in VAR: c+=[blk(WA[:,:,q],3 if q<2 else 2).reshape(n,-1) for q in range(3)]     # every country's weather
    if 'p' in VAR: c+=[lag(PA,1).mean(2)]                                             # every country's mean price yesterday
    if 'n' in VAR: # crude leftover demand: cold/heat minus wind and sun, and its square
        w=np.nanmean(W[:,[j]+nb],1); q=lambda x:(x-np.nanmean(x[:300]))/np.nanstd(x[:300]); r=q(w[:,1])+q(w[:,2]); c+=[r*r,r*q(w[:,0]),np.maximum(q(w[:,1]),0)**2,np.maximum(q(w[:,2]),0)**2]
    if 's' in VAR: yr=np.arange(n)[:,None]/365.; c+=[W[:,j,2]*yr,blk(np.nanmean(W[:,nb,2],1))*yr,W[:,j,1]*yr] # growing solar and wind fleets
    return np.hstack([x.reshape(n,-1) for x in c])
def dums(D,j): 
    a=2*np.pi*D['doy']/365.25; h=D['hol'][:,j:j+1]; hl=np.nan_to_num(lag(h,1))
    return np.hstack([np.eye(7)[D['dow']],h,hl,np.c_[np.sin(a),np.cos(a),np.sin(2*a),np.cos(2*a)]])
