"""Mix the experts. Weights for day t come only from days < t. Per zone, robust regression (IRLS) on an exponentially weighted past,
pulled toward the pooled weights, which are themselves pulled toward the plain average."""
import numpy as np
def irls(X,y,w,w0,lam,it=12):
    b=w0.copy(); K=X.shape[1]; s=np.median(abs(y-X@b))+1e-6
    for _ in range(it):
        r=abs(y-X@b); v=w/np.maximum(r,.15*s); A=X.T@(X*v[:,None]); c=X.T@(y*v); R=lam*np.trace(A)/K; b=np.linalg.solve(A+R*np.eye(K),c+R*w0)
    return b
def mix(E,P,hl=60,win=240,lz=.02,lp=.02,warm=45,blocks=1):
    """E [K,n,z,24] causal forecasts; P [n,z,24] truth. returns [n,z,24]. Works on spreads to the plain mean so weights need not sum to one exactly."""
    K,n,Z,_=E.shape; m=np.nanmean(E,0); out=m.copy(); D=np.nan_to_num((E-m).transpose(1,2,3,0)); Y=P-m; ok=np.isfinite(P).all(2)&np.isfinite(E).all((0,3)); W=np.zeros((n,Z,blocks,K))
    PO={}
    for t in range(warm,n):
        a=max(0,t-win); w=.5**((t-1-np.arange(a,t))/hl); sc=np.nanmedian(abs(Y[a:t]),(0,2))+1e-3; k=ok[a:t]
        for g in range(blocks):
            H=slice(g*24//blocks,(g+1)*24//blocks); q=24//blocks
            X=(D[a:t,:,H]/sc[None,:,None,None])[k].reshape(-1,K); y=(Y[a:t,:,H]/sc[None,:,None])[k].reshape(-1); ww=np.repeat(np.repeat(w[:,None],Z,1)[k],q)
            if (t-warm)%7==0 or t==warm: PO[g]=irls(X,y,ww,np.zeros(K),lp)
            p0=PO[g]
            for z in range(Z):
                kz=k[:,z]
                if kz.sum()<30: b=p0
                else: b=irls(D[a:t,z,H][kz].reshape(-1,K)/sc[z],(Y[a:t,z,H][kz]/sc[z]).reshape(-1),np.repeat(w[kz],q),p0,lz)
                W[t,z,g]=b; out[t,z,H]=m[t,z,H]+D[t,z,H]@b
    return out,W
