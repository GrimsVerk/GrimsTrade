"""Shared cross-border inputs. Everything for day t uses P[:t] and weather/fuel/calendar rows <= t."""
import numpy as np
NB=dict(AT='DE CZ HU SI IT CH',BE='FR NL DE GB',BG='RO GR RS MK',HR='SI HU RS IT',CZ='DE PL SK AT',DK='DE NO SE NL',EE='FI LV LT',FI='SE EE NO',FR='DE BE ES IT CH GB',DE='NL FR PL CZ AT DK CH',GR='BG IT MK',HU='AT SK RO HR RS SI',IE='GB FR',IT='FR CH AT SI GR',LV='EE LT FI',LT='LV PL SE EE',ME='RS IT HR',NL='DE BE NO GB DK',MK='GR BG RS',NO='SE DK DE NL',PL='DE CZ SK LT SE',PT='ES FR',RO='BG HU RS',RS='HU RO BG HR ME',SK='CZ HU PL AT',SI='AT HR IT HU',ES='PT FR',SE='NO FI DK PL DE',CH='DE FR IT AT',GB='FR NL BE IE NO')
def lag(a,k): return np.concatenate([np.full((k,)+a.shape[1:],np.nan),a[:-k]])
def load(pn):
    z=np.load(pn); D={k:z[k] for k in z.files}
    for k in ('P','H','F','hol'): D[k]=D[k].astype('f8')
    D['zones']=[str(x) for x in D['zones']]; dv=D['days'].astype('datetime64[D]'); D['dow']=(dv.view('i8')+3)%7; D['doy']=(dv-dv.astype('datetime64[Y]').astype('datetime64[D]')).astype(int)
    D['Pf']=ffill(D['P']); D['H']=ffill(D['H']); D['F']=ffill(D['F']); D['W']=np.stack([D['H'][:,:,0],.6*D['H'][:,:,1]+.4*D['H'][:,:,3],D['H'][:,:,2]],2)  # temp, wind, sun
    return D
def ffill(a): # past-only fill
    a=a.copy()
    for t in range(1,len(a)): m=~np.isfinite(a[t]); a[t][m]=a[t-1][m]
    return a
def blk(a,k=6): return a.reshape(a.shape[:-1]+(k,24//k)).mean(-1)
import os
VAR=os.environ.get('VAR','ans')
def wide(D,j):
    """own lags hourly, own weather hourly, neighbours in 4-hour blocks"""
    P,W,F=D['Pf'],D['W'],D['F']; z=D['zones']; nb=[z.index(k) for k in NB[z[j]].split()]; n=len(P)
    c=[lag(P[:,j],k) for k in (1,2,3,7)]+[W[:,j,q] for q in range(3)]+[blk(lag(W[:,j,q],k)) for q in range(3) for k in (1,7)]
    c+=[blk(W[:,i,q]) for i in nb for q in range(3)]+[blk(lag(P[:,i],1)) for i in nb]+[blk(W[:,i,q]-lag(W[:,i,q],1)) for i in [j]+nb[:3] for q in (1,2)]
    m=np.stack([lag(P[:,j],k) for k in range(1,8)]); c+=[blk(m.mean(0)),np.nan_to_num(F),blk(W[:,:,1].mean(1)),blk(W[:,:,2].mean(1)),lag(P[:,j],1)[:,[23]]]
    if 'a' in VAR: c+=[blk(W[:,:,q],3 if q<2 else 2).reshape(n,-1) for q in range(3)]     # every country's weather
    if 'p' in VAR: c+=[lag(P[:,:,:],1).mean(2)]                                             # every country's mean price yesterday
    if 'n' in VAR: # crude leftover demand: cold/heat minus wind and sun, and its square
        w=np.nanmean(W[:,[j]+nb],1); q=lambda x:(x-np.nanmean(x[:300]))/np.nanstd(x[:300]); r=q(w[:,1])+q(w[:,2]); c+=[r*r,r*q(w[:,0]),np.maximum(q(w[:,1]),0)**2,np.maximum(q(w[:,2]),0)**2]
    if 's' in VAR: yr=np.arange(n)[:,None]/365.; c+=[W[:,j,2]*yr,blk(np.nanmean(W[:,nb,2],1))*yr,W[:,j,1]*yr] # growing solar and wind fleets
    return np.hstack([x.reshape(n,-1) for x in c])
def dums(D,j): 
    a=2*np.pi*D['doy']/365.25; h=D['hol'][:,j:j+1]; hl=np.nan_to_num(lag(h,1))
    return np.hstack([np.eye(7)[D['dow']],h,hl,np.c_[np.sin(a),np.cos(a),np.sin(2*a),np.cos(2*a)]])
