"""Own model 4: learns the mix's remaining mistakes across all zones together. One boosted-tree model, refit every 7 days on past days only.
Predicts (price - mix) / recent error size from the forecasters' disagreement, recent mistakes, weather, the hours beside it and the neighbours; returns the mix plus that correction."""
import numpy as np, lightgbm as lgb
def inputs(M,D,i,b):
    """M [K,n,z,24] forecasts, b the mix, i = index in the panel of M's first day -> X [n,z,24,features], which of them is a category, error size S, miss r."""
    K,n,Z,_=M.shape; P=D['P'][i:i+n]; Pf=D['Pf']; W=D['W'][i:i+n]; W1=D['W'][i-1:i+n-1]; W7=np.mean([D['W'][i-k:i+n-k] for k in range(1,8)],0); r=P-b; rr=np.nan_to_num(r)
    L1=Pf[i-1:i+n-1]; L7=Pf[i-7:i+n-7]; m7=np.mean([Pf[i-k:i+n-k] for k in range(1,8)],0); day=lambda x:np.repeat(x.mean(-1,keepdims=True),24,-1); g=lambda x:np.broadcast_to(x,b.shape); back=lambda x,k:np.concatenate([np.zeros_like(x[:k]),x[:-k]])
    ew=np.zeros_like(rr); ab=np.zeros((n,Z)); s=np.nanmean(abs(L1-L7),2)+3; a=np.zeros((Z,24)); q=np.nanmedian(s[:7],0)*.5   # running bias and error size, from past days only
    for t in range(n): ew[t]=a; ab[t]=q; a=.85*a+.15*rr[t]; q=.95*q+.05*abs(rr[t]).mean(1)
    S=(ab+1)[:,:,None]; l1=back(rr,1)
    F=[(m-b)/S for m in M]+[(b-m7)/S,(b-L1)/S,(b-day(b))/S,day(b)/S,b,ew/S,l1/S,day(l1)/S,g(day(l1).mean(1,keepdims=True)/S.mean(1,keepdims=True)),day(ew)/S]
    F+=[W[:,:,1],W[:,:,2],W[:,:,0],W[:,:,1]-W1[:,:,1],W[:,:,2]-W1[:,:,2],W[:,:,0]-W7[:,:,0],W[:,:,1]-W7[:,:,1],W[:,:,2]-W7[:,:,2]]+[g(W[:,:,v].mean(1,keepdims=True)) for v in (1,2)]+[g(b.min(2,keepdims=True))/S,g(b.max(2,keepdims=True))/S,g(np.nanstd(M,0).mean(2,keepdims=True)/S)]
    F+=[g(np.arange(24)[None,None]),g(np.arange(Z)[None,:,None]),g(D['dow'][i:i+n,None,None]),g(D['hol'][i:i+n,:,None])]; cat=[len(F)-3]
    nb=lambda x:np.stack([x[:,q].mean(1) for q in D['nb']],1); one=lambda x,k:np.stack([x[:,q[min(k,len(q)-1)]] for q in D['nb']],1)
    F+=[(nb(b)-b)/S,nb(l1/S),nb(ew/S)]+[(one(b,k)-b)/S for k in range(3)]+[(nb(L1)-L1)/S]                                                      # neighbours: price gap, their recent misses
    F+=[nb(W[:,:,1]),nb(W[:,:,2]),nb(W[:,:,1]-W1[:,:,1]),nb(W[:,:,2]-W1[:,:,2]),nb(W[:,:,0]-W7[:,:,0])]                                         # neighbours: weather
    R=lambda x,k:np.roll(x,k,2); F+=[(R(b,k)-b)/S for k in (1,-1,2,-2)]+[np.argsort(np.argsort(b,2),2).astype(float),R(l1,1)/S,R(l1,-1)/S]     # the hours beside it, and its rank in the day
    F+=[back(rr,2)/S,back(rr,7)/S,g(l1[:,:,-4:].mean(2,keepdims=True)/S),(L1-L7)/S,g(S),g((L1.max(2,keepdims=True)-L1.min(2,keepdims=True))/S)] # older misses, size of the market's moves
    return np.stack([np.asarray(f,'f4') for f in F],-1),cat,S,r
def run(M,D,i,base,warm=60,step=7,win=420,trees=250,nt=4,seeds=(1,2,3),first=None,part=None):
    """returns [n,z,24]. first = skip fits whose block ends before this row (live needs only the last block).
    part = (q,k): make only every k-th refit, starting with number q; rows of the other refits stay empty. The refits do not depend on each other."""
    K,n,Z,_=M.shape; b=base; out=b.copy(); X,cat,S,r=inputs(M,D,i,b); ok=np.isfinite(r).all(2); Y=np.arcsinh(r/S)
    for t in range(warm,n,step):
        e=min(t+step,n)
        if first is not None and e<=first: continue
        if part and (t-warm)//step%part[1]!=part[0]: out[t:e]=np.nan; continue
        a=max(3,t-win); k=ok[a:t]; w=np.repeat(np.repeat(.5**((t-1-np.arange(a,t))/180.)[:,None],Z,1)[k],24)
        ds=lgb.Dataset(X[a:t][k].reshape(-1,X.shape[-1]),Y[a:t][k].reshape(-1),weight=w,categorical_feature=cat,params=dict(max_bin=127,cat_smooth=50,verbose=-1),free_raw_data=False); h=0.
        for sd in seeds: h=h+lgb.train(dict(objective='l1',learning_rate=.03,num_leaves=48,min_data_in_leaf=400,feature_fraction=.5,bagging_fraction=.6,bagging_freq=1,num_threads=nt,verbose=-1,seed=sd,max_bin=127,lambda_l2=20,cat_smooth=50,deterministic=True,force_row_wise=True),ds,trees).predict(X[t:e].reshape(-1,X.shape[-1]),num_threads=nt)/len(seeds)
        out[t:e]=b[t:e]+np.sinh(np.clip(h.reshape(e-t,Z,24),-3,3))*S[t:e]
    return out
