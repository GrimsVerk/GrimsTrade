"""python nets.py dnn|pool PANEL FROM TO OUT
dnn  = published method 2 (Lago et al. 2021 DNN: one two-layer net per zone, 24 outputs, MAE, Adam, early stopping, 4-member average), same inputs as LEAR.
pool = own model 3: one net trained on all zones at once, wide cross-border inputs, predicts change from the past week.
Full retrain every 56 days, warm-start fine-tune every 7 days (all on past data only)."""
import os,sys,time,functools,numpy as np,jax,jax.numpy as jnp,optax
from feats import *; from base_lear import design,med_mad
def init(k,sz,z=None):
    P=[]
    for a,b in zip(sz[:-1],sz[1:]):
        k,s=jax.random.split(k); sh=(a,b) if z is None else (z,a,b); P.append([jax.random.normal(s,sh)*np.sqrt(2/a),jnp.zeros(sh[:-2]+(b,))])
    P[-1][0]=P[-1][0]*.1; return P
def fwd(p,x,key=None,dr=0.):
    for i,(w,b) in enumerate(p):
        x=x@w+b
        if i<len(p)-1:
            x=jax.nn.relu(x) if i%2==0 else jax.nn.softplus(x)
            if key is not None and dr>0: key,s=jax.random.split(key); x=x*jax.random.bernoulli(s,1-dr,x.shape)/(1-dr)
    return x
vf=jax.vmap(fwd,(0,0,0,None))
@functools.partial(jax.jit,static_argnames=('bs','ep','dr','vm'))
def train(p,X,Y,M,Xv,Yv,Mv,key,lr,wd,bs,ep,dr,vm):
    """scan epochs, keep best-on-validation params. vm: leading zone axis"""
    ax=1 if vm else 0; n=X.shape[ax]; nb=n//bs; o=optax.adamw(optax.cosine_decay_schedule(lr,ep*nb,.05),weight_decay=wd); s=o.init(p); nz=X.shape[0] if vm else 1
    f=(lambda p,x,k,d:vf(p,x,jax.random.split(k,nz),d)) if vm else fwd
    zl=lambda p,x,y,m,k,d:(jnp.abs(f(p,x,k,d)-y).mean(-1)*m)
    def step(c,ik):
        p,s=c; i,k=ik; g=jax.grad(lambda p:(l:=zl(p,jnp.take(X,i,ax),jnp.take(Y,i,ax),jnp.take(M,i,ax),k,dr)).sum(-1).sum()/bs)(p); u,s=o.update(g,s,p); return (optax.apply_updates(p,u),s),0.
    def epoch(c,k):
        p,s,bp,bv=c; a,b=jax.random.split(k); I=jax.random.permutation(a,n)[:nb*bs].reshape(nb,bs); (p,s),_=jax.lax.scan(step,(p,s),(I,jax.random.split(b,nb)))
        h=vf(p,Xv,jax.random.split(k,nz),0.) if vm else fwd(p,Xv); v=(jnp.abs(h-Yv).mean(-1)*Mv).sum(-1)/jnp.maximum(Mv.sum(-1),1)
        if vm: 
            t=v<bv; bp=jax.tree.map(lambda n,o:jnp.where(t.reshape((-1,)+(1,)*(n.ndim-1)),n,o),p,bp)
        else: t=v<bv; bp=jax.tree.map(lambda n,o:jnp.where(t,n,o),p,bp)
        return (p,s,bp,jnp.where(t,v,bv)),v
    b0=jnp.full((nz,),1e9) if vm else 1e9; (p,s,bp,bv),_=jax.lax.scan(epoch,(p,s,p,b0),jax.random.split(key,ep)); return bp,bv,p
def tens(D,kind,a0):
    P=D['P']; nz=P.shape[1]; Xs=[]
    for j in range(nz):
        if kind=='dnn': A,U=design(D['Pf'],D['H'],D['F'],D['hol'],D['dow'],j); Xs.append((A,U))
        else: Xs.append((wide(D,j),dums(D,j)))
    return np.stack([x[0] for x in Xs]),np.stack([x[1] for x in Xs])   # [z,n,f]
def pad(L): 
    return L
def run(kind,pn,d0,d1,full=56,fine=7,win=1456):
    D=load(pn); P=D['P']; Pf=D['Pf']; days=D['days']; nz=P.shape[1]; a,b=np.searchsorted(days,d0),np.searchsorted(days,d1)+1; A,U=[],[]
    for j in range(nz):
        if kind=='dnn': x,u=design(Pf,D['H'],D['F'],D['hol'],D['dow'],j)
        else: x,u=wide(D,j),dums(D,j)
        A.append(x); U.append(u)
    f=max(x.shape[1] for x in A); A=np.stack([np.pad(x,((0,0),(0,f-x.shape[1]))) for x in A]).astype('f4'); U=np.stack(U).astype('f4'); okx=np.isfinite(A).all(2).T; oky=np.isfinite(P).all(2)
    cf=[dict(h=(240,160),lr=1e-3,dr=.1,s=1),dict(h=(320,120),lr=7e-4,dr=.2,s=2),dict(h=(180,180),lr=1.5e-3,dr=.05,s=3),dict(h=(280,200),lr=5e-4,dr=.0,s=4)] if kind=='dnn' else [dict(h=(384,192),lr=1e-3,dr=.25,s=1),dict(h=(256,256,128),lr=1e-3,dr=.2,s=2),dict(h=(512,128),lr=7e-4,dr=.35,s=3)]
    if os.environ.get('MEMBER'): cf=[cf[int(os.environ['MEMBER'])]]   # one member per process; seeds depend on the member and day only
    O=np.full((b-a,nz,len(cf),24),np.nan); S={}; T=time.time()
    for t in range(a,b,fine):
        e=min(t+fine,b); lo=max(8,t-win); isf=(t-a)%full==0; VL=84 if kind=='dnn' else 42
        if isf: # scaling fixed at each full retrain, from the past only
            m=np.nanmedian(np.where(okx.T[:,lo:t,None],A[:,lo:t],np.nan),1); sd=np.nanmedian(abs(A[:,lo:t]-m[:,None]),1)/.6745; sd=np.where(np.isfinite(sd)&(sd>1e-3),sd,np.fmax(np.nanstd(A[:,lo:t],1),1e-3)); m=np.nan_to_num(m); S['m'],S['s']=m,np.nan_to_num(sd,nan=1.)
            q=np.stack([med_mad(P[lo:t,j].reshape(-1))for j in range(nz)]); S['q']=q.astype('f4')
        X=np.clip(np.nan_to_num(np.arcsinh((A[:,lo:e]-S['m'][:,None])/S['s'][:,None])),-6,6)
        if kind=='pool':
            rm=np.stack([np.nanmean(np.stack([lag(Pf[:,j],k)[lo:e] for k in range(1,8)]),0) for j in range(nz)]); rs=np.stack([np.nanmean(abs(np.stack([lag(Pf[:,j],k)[lo:e] for k in range(1,15)])-rm[j]),(0,2)) for j in range(nz)])[:,:,None]+2
            ty=np.arcsinh((np.nan_to_num(P[lo:e].transpose(1,0,2))-rm)/rs); X[:,:,:0]; 
            pr=np.clip(np.concatenate([np.arcsinh((lag(Pf[:,j],k)[lo:e]-rm[j])/rs[j])[None] for j in range(nz) for k in (1,)],0),-6,6); X=np.concatenate([X,pr,np.log(rs),np.clip(rm.mean(2,keepdims=True)/rs/10,-6,6)],2)
        else: ty=np.arcsinh((np.nan_to_num(P[lo:e].transpose(1,0,2))-S['q'][:,0][:,None,None])/S['q'][:,1][:,None,None])
        X=np.concatenate([X,U[:,lo:e]]+([np.repeat(np.eye(nz)[:,None],e-lo,1)] if kind=='pool' else []),2).astype('f4'); X=np.nan_to_num(X); ty=np.nan_to_num(ty).astype('f4')
        M=(okx&oky)[lo:e].T.astype('f4'); age=.5**((t-1-np.arange(lo,t))/450.); n=t-lo; rng=np.random.default_rng(t); va=np.zeros(n,bool)
        # validation = random past weeks for full fits
        wk=np.arange(n)//7; va[np.isin(wk,rng.choice(wk.max()+1,VL//7,replace=False))]=1; Mt=M[:,:n]*age
        for ci,c in enumerate(cf):
            key=jax.random.PRNGKey(c['s']*1000+t)
            if kind=='dnn':
                nt=(n-VL)//32*32; ti=np.where(~va)[0][-nt:]; vi=np.where(va)[0]
                if isf: p=init(key,(X.shape[2],)+c['h']+(24,),nz); r=train(p,X[:,ti],ty[:,ti],Mt[:,ti],X[:,vi],ty[:,vi],M[:,vi],key,c['lr'],1e-3,32,45,c['dr'],True)[0]
                else: ti=np.arange(n)[-448:]; r=train(S[ci],X[:,ti],ty[:,ti],M[:,ti],X[:,n-7:n],ty[:,n-7:n]*0,M[:,n-7:n]*0,key,1e-4,1e-3,32,2,c['dr'],True)[2]
                S[ci]=r; h=np.asarray(vf(r,X[:,n:],jax.random.split(key,nz),0.)); 
            else:
                fl=lambda x,i:x[:,i].reshape((-1,)+x.shape[2:]); ti=np.where(~va)[0]; vi=np.where(va)[0]
                if isf: p=init(key,(X.shape[2],)+c['h']+(24,)); r=train(p,fl(X,ti),fl(ty,ti),fl(Mt,ti),fl(X,vi),fl(ty,vi),fl(M,vi),key,c['lr'],1e-2,256,16,c['dr'],False)[0]
                else: ti=np.arange(n)[-364:]; r=train(S[ci],fl(X,ti),fl(ty,ti),fl(M,ti),fl(X,ti[-7:]),fl(ty,ti[-7:]),fl(M,ti[-7:])*0,key,1.5e-4,1e-2,256,1,c['dr'],False)[2]
                S[ci]=r; h=np.asarray(fwd(r,X[:,n:].reshape(-1,X.shape[2]))).reshape(nz,e-t,24)
            h=np.sinh(np.clip(h,-7,7)); y=h*rs[:,n:]+rm[:,n:] if kind=='pool' else h*S['q'][:,1][:,None,None]+S['q'][:,0][:,None,None]
            y=np.where(okx[t:e].T[:,:,None],y,np.nan); O[t-a:e-a,:,ci]=y.transpose(1,0,2)
        if isf or t==a+fine: print(days[t],'%.0fs'%(time.time()-T),'mae',np.round(np.nanmean(abs(np.nanmean(O[:e-a],2)-P[a:e])),2),flush=True)
    return O
if __name__=='__main__':
    kind,pn,d0,d1,out=sys.argv[1:6]; O=run(kind,pn,d0,d1); np.savez(out,O=O,js=np.arange(O.shape[1]),d0=d0,d1=d1)
