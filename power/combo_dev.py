import numpy as np,time,os,sys
from feats import load; import stack; from combine import mix; from desk import clean
D=load('data/dev.npz'); i=int(np.searchsorted(D['days'],'2024-10-01')); P=D['P'][i:]; R=D['P']; k=np.arange(len(P))>=len(P)-365
g=lambda n:(np.load(f'dev/{n}.npz')['O'] if os.path.exists(f'dev/{n}.npz') else np.concatenate([np.load(f'dev/part_{n}_{j}.npz')['O'] for j in range(30)],1)).astype(float)
lx,le=clean(g('learx'),R,i),clean(g('lear'),R,i); M=[lx[:,:,q] for q in range(3)]+[le.mean(2)]
for n in ('gbm','pool','dnn'):
    try: o=clean(g(n),R,i); M.append(o.mean(2)); print('have',n)
    except FileNotFoundError: pass
L=le.mean(2); e=lambda x:np.nanmean(abs(x-P)[k],(0,2)); b=e(L)
if 'dnn' in sys.argv: pass
def rep(n,x): v=e(x); print(f'{n:22s} MAE {v.mean():.3f} better than LEAR {100*(1-v/b).mean():.2f}% wins {(v<b).sum()} >=5% {(1-v/b>=.05).sum()}',flush=True)
M=np.stack(M); M=np.where(np.isfinite(M),M,np.nanmean(M,0)); rep('learx avg',lx.mean(2)); rep('plain mean',M.mean(0))
t=time.time(); F1=mix(M,P)[0]; rep('mix',F1); print('%.0fs'%(time.time()-t)); t=time.time(); F2=stack.run(M,D,i,nt=1,step=14); rep('stack',F2); print('%.0fs'%(time.time()-t)); rep('mix+stack /2',(F1+F2)/2); np.savez('dev_f.npz',F1=F1,F2=F2)
