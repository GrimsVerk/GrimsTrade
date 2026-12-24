"""Own model 1: LEAR widened with neighbours' weather and prices. Windows 180, 364, 728, all."""
import sys,time,numpy as np
from base_lear import cd,path,RAT,med_mad
from feats import *
def run(pn,d0,d1,js,WIN=(364,728,1456),step=1,pen=14):
    D=load(pn); P=D['P']; days=D['days']; a,b=np.searchsorted(days,d0),np.searchsorted(days,d1)+1; O=np.full((b-a,len(js),len(WIN),24),np.nan)
    for q,j in enumerate(js):
        X=wide(D,j); X=np.where(np.isfinite(X),X,np.nan); U=dums(D,j); ok=np.isfinite(X).all(1); oy=ok&np.isfinite(P[:,j]).all(1); LR={}; W={}; T=time.time()
        for t in range(a,b):
            if not ok[t]: continue
            rec=P[max(0,t-60):t,j]; lo,hi=np.nanmin(rec),np.nanmax(rec)
            for w,win in enumerate(WIN):
                tr=np.arange(max(8,t-win),t); tr=tr[oy[tr]]
                if len(tr)<90: continue
                m,s=med_mad(X[tr]); A=np.hstack([np.arcsinh((X[tr]-m)/s),U[tr]]); x=np.concatenate([np.arcsinh((X[t]-m)/s),U[t]])
                wt=.5**((t-tr)/(win/2.)); wt/=wt.mean(); Y=P[tr,j]; my,sy=med_mad(Y); Y=np.arcsinh((Y-my)/sy); am=(A*wt[:,None]).mean(0); ym=(Y*wt[:,None]).mean(0); A=A-am; Y=Y-ym
                sd=np.sqrt((A*A*wt[:,None]).mean(0)); sd[sd<1e-6]=1; A=A/sd; x=(x-am)/sd; Aw=A*wt[:,None]; G=A.T@Aw; C=Aw.T@Y; yy=(Y**2*wt[:,None]).sum(0)
                for h in range(24):
                    c=C[:,h].copy()
                    if (t-a)%pen==0 or (w,h) not in LR: LR[w,h]=path(G,c,yy[h],len(tr),RAT)
                    B=W.get((w,h),np.zeros(len(c))).copy(); B,_=cd(G,c,LR[w,h]*abs(c).max(),B,G@B,60,1e-3); W[w,h]=B
                    O[t-a,q,w,h]=min(max(np.sinh(np.clip(B@x+ym[h],-8,8))*sy[h]+my[h],lo-.35*(hi-lo)),hi+.35*(hi-lo))
        print(j,'%.0fs'%(time.time()-T),flush=True)
    return O
if __name__=='__main__':
    pn,d0,d1,out=sys.argv[1:5]; js=[int(x) for x in sys.argv[5:]]; O=run(pn,d0,d1,js); np.savez(out,O=O,js=js,d0=d0,d1=d1)
