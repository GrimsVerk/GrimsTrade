"""Own model 2: boosted trees per zone over hours, predicting the change from a one-week blend. Refit every 28 days."""
import sys,time,numpy as np,lightgbm as lgb
from feats import *
import os
GV=os.environ.get('GV','zt'); LR=float(os.environ.get('LR',.05)); HLF=float(os.environ.get('HLF',900))
def run(pn,d0,d1,js,step=int(os.environ.get('ST',14)),win=1300,trees=int(os.environ.get('TR',300))):
    D=load(pn); P,W,WA,PA=D['Pf'],D['W'],D['WA'],D['PA']; days=D['days']; n=len(days); a,b=np.searchsorted(days,d0),np.searchsorted(days,d1)+1; O=np.full((b-a,len(js),1,24),np.nan)
    for q,j in enumerate(js):
        nb=D['nb'][j]; far=[a for a,m in enumerate(D['areas']) if j not in m and not set(m)<=set(nb)]; r=lambda v:np.repeat(v[:,None],24,1); L=[lag(P[:,j],k) for k in range(1,8)]; m7=np.mean(L,0); T=time.time()
        F=[r(D['dow']),np.tile(np.arange(24),(n,1)),r(D['doy']),r(D['hol'][:,j]),L[0],L[1],L[2],L[6],m7,r(L[0].mean(1)),r(L[0].min(1)),r(L[0].max(1)),r(L[0][:,23]),r(L[6].mean(1)),np.std(L,0)]
        M=np.concatenate([W[:,[j]+nb],WA.mean(1,keepdims=True)],1)
        for i in range(M.shape[1]):
            for v in range(3): x=M[:,i,v]; F+=[x,x-lag(x,1)] if i<4 else [x]
        for v in range(3): x=M[:,0,v]; F+=[x-lag(x,7),r(x.mean(1)),r(x.max(1)),np.mean([lag(x,k) for k in range(1,8)],0)-x]
        F+=[lag(P[:,i],1) for i in nb]+[r(D['F'][:,0]),r(D['F'][:,1]),r(D['F'][:,2])]
        if 'z' in GV: F+=[WA[:,a,v] for a in far for v in (1,2)]     # every other country's wind and sun
        if 'y' in GV: F+=[r(PA[:,a][np.maximum(np.arange(n)-1,0)].mean(1)) for a in range(PA.shape[1])]   # every country's mean price yesterday
        if 't' in GV: yr=np.arange(n)[:,None]/365.; F+=[W[:,j,2]*yr,W[:,j,1]*yr]
        X=np.stack(F,-1).astype('f4'); oy=np.isfinite(D['P'][:,j]).all(1)&np.isfinite(X[:,:,:20]).all((1,2))
        for t in range(a,b,step):
            e=min(t+step,b); tr=np.arange(max(8,t-win),t); tr=tr[oy[tr]]
            if len(tr)<120: continue
            sc=np.array([max(np.median(abs(P[k-28 if k>=28 else 0:k,j]-np.median(P[k-28 if k>=28 else 0:k,j]))),3.) for k in range(max(8,t-win),e)]); s=np.ones(n); s[max(8,t-win):e]=sc
            Y=(P[:,j]-m7)/s[:,None]; Y=np.arcsinh(Y); wt=np.repeat(.5**((t-tr)/HLF),24)
            g=lgb.train(dict(objective='l1',learning_rate=LR,num_leaves=40,min_data_in_leaf=60,feature_fraction=.35,bagging_fraction=.7,bagging_freq=1,num_threads=1,verbose=-1,seed=1,max_bin=63,lambda_l2=5),lgb.Dataset(X[tr].reshape(-1,X.shape[-1]),Y[tr].reshape(-1),weight=wt),trees)
            O[t-a:e-a,q,0]=np.sinh(g.predict(X[t:e].reshape(-1,X.shape[-1]),num_threads=1).reshape(-1,24))*s[t:e,None]+m7[t:e]
        print(j,'%.0fs'%(time.time()-T),flush=True)
    return O
if __name__=='__main__':
    pn,d0,d1,out=sys.argv[1:5]; js=[int(x) for x in sys.argv[5:]]; O=run(pn,d0,d1,js); np.savez(out,O=O,js=js,d0=d0,d1=d1)
