"""Published method 1: LEAR (Lago et al. 2021), given the same public inputs as our models. Lasso per hour, asinh-median scaling,
penalty by AIC (re-picked weekly), refit daily, average of 4 windows (56, 84, 1092, 1456 days).
python base_lear.py PANEL FROM TO OUT ZONE_IDX..."""
import sys,numpy as np,numba as nb,time
@nb.njit(cache=True,fastmath=True)
def cd(G,c,lam,b,q,it=200,tol=1e-4):  # min .5 b'Gb - c'b + lam|b| ; q=G@b kept
    p=len(b); act=np.arange(p)
    for s in range(it):
        mx=0.
        for j in range(p):
            if s%10 and b[j]==0.: continue
            g=G[j,j]
            if g<1e-9: continue
            r=c[j]-q[j]+g*b[j]; n=(np.sign(r)*max(abs(r)-lam,0.))/g; d=n-b[j]
            if d!=0.:
                b[j]=n; q+=d*G[j]; mx=max(mx,abs(d))
        if mx<tol and s%10==0: break
    return b,q
@nb.njit(cache=True,fastmath=True)
def path(G,c,yy,n,ratios):
    p=len(c); b=np.zeros(p); q=np.zeros(p); lm=np.abs(c).max(); best=1e18; bl=lm
    for r in ratios:
        b,q=cd(G,c,lm*r,b,q,60,1e-3); rss=max(yy-2*(b@c)+b@q,1e-9); df=(b!=0).sum()
        if df>.5*n: break
        a=n*np.log(rss/n)+2*df
        if a<best: best=a; bl=lm*r
    return bl/lm
RAT=np.logspace(0,-3.2,28)
def med_mad(a):
    m=np.nanmedian(a,0); s=np.nanmedian(abs(a-m),0)/.6745; return m,np.where(s<1e-6,1,s)
def design(P,H,F,hol,dow,j):
    n=len(P); lag=lambda a,k:np.concatenate([np.full((k,)+a.shape[1:],np.nan),a[:-k]])
    ex=[H[:,j,0],H[:,j,1]+H[:,j,3],H[:,j,2]]
    cols=[lag(P[:,j],k) for k in (1,2,3,7)]+[lag(e,k) if k else e for e in ex for k in (0,1,7)]
    return np.hstack(cols+[np.nan_to_num(F)]),np.hstack([np.eye(7)[dow],hol[:,j:j+1]])
def run(pn,d0,d1,js,WIN=(56,84,1092,1456)):
    z=np.load(pn); days=z['days']; P,H,F,hol=[z[k].astype('f8') for k in ('P','H','F','hol')]; dow=np.array([np.datetime64(d).astype('datetime64[D]').view('i8') for d in days]); dow=(dow+3)%7
    a,b=np.searchsorted(days,d0),np.searchsorted(days,d1)+1; O=np.full((b-a,len(js),len(WIN),24),np.nan)
    for q,j in enumerate(js):
        X,D=design(P,H,F,hol,dow,j); ok=np.isfinite(X).all(1); oy=ok&np.isfinite(P[:,j]).all(1); LR={}; W={}
        T=time.time()
        for t in range(a,b):
            if not ok[t]: # weather or price gap: fill with last known row value
                X[t]=np.where(np.isfinite(X[t]),X[t],X[t-1]); 
            rec=P[max(0,t-60):t,j]; lo,hi=np.nanmin(rec),np.nanmax(rec)
            for w,win in enumerate(WIN):
                tr=np.arange(max(8,t-win),t); tr=tr[oy[tr]]
                if len(tr)<40: continue
                m,s=med_mad(X[tr]); s=np.maximum(s,.25*X[tr].std(0)+1e-6); A=np.hstack([np.arcsinh((X[tr]-m)/s),D[tr]]); x=np.concatenate([np.arcsinh((X[t]-m)/s),D[t]]); x=np.clip(x,A.min(0)-.5,A.max(0)+.5)  # guards the original lacks: near-constant inputs (night sun) made short windows explode
                Y=P[tr,j]; my,sy=med_mad(Y); Y=np.arcsinh((Y-my)/sy); am,ym=A.mean(0),Y.mean(0); A=A-am; Y=Y-ym; sd=A.std(0); sd[sd<1e-6]=1; A/=sd; x=(x-am)/sd
                G=A.T@A; C=A.T@Y; yy=(Y**2).sum(0)
                for h in range(24):
                    c=C[:,h].copy()
                    if (t-a)%7==0 or (w,h) not in LR: LR[w,h]=path(G,c,yy[h],len(tr),RAT)
                    B=W.get((w,h),np.zeros(len(c))).copy(); B,_=cd(G,c,LR[w,h]*abs(c).max(),B,G@B); W[w,h]=B
                    O[t-a,q,w,h]=min(max(np.sinh(np.clip(B@x+ym[h],-8,8))*sy[h]+my[h],lo-.35*(hi-lo)),hi+.35*(hi-lo))
        print(j,'%.0fs'%(time.time()-T),flush=True)
    return O
if __name__=='__main__':
    pn,d0,d1,out=sys.argv[1:5]; js=[int(x) for x in sys.argv[5:]]; O=run(pn,d0,d1,js); np.savez(out,O=O,js=js,d0=d0,d1=d1)
