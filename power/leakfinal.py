"""Peeking test of the last step (clean, mix, correcting model): scramble prices from day T on and every expert's forecast after T; the desk's forecast for days <= T must not move, later days must."""
import numpy as np,sys
from feats import load; from desk import experts,clean,final
def go(D,E,i): E={k:clean(v.copy(),D['P'],i) for k,v in E.items()}; return final(E,D,i)
z=dict(np.load('data/dev.npz')); i=int(np.searchsorted(z['days'],'2024-10-01')); m=min(150,len(experts("dev")["lear"])); E0={k:v[:m] for k,v in experts('dev').items()}; import tempfile,os
def D_(y): 
    f=tempfile.mktemp(suffix='.npz',dir='data'); np.savez(f,**{k:(v if k in ('zones','nb','area') else v[:i+m]) for k,v in y.items()}); d=load(f); os.remove(f); return d
A=go(D_(z),E0,i); bad=0
for t in (116,120):   # a refit day (60+7*8) and mid-block
    y={k:v.copy() for k,v in z.items()}; r=np.random.default_rng(0); y['P'][i+t:]=r.normal(500,300,y['P'][i+t:].shape)
    for k in ('H','F','hol'): y[k][i+t+1:]=r.normal(3,2,y[k][i+t+1:].shape)
    E1={k:v.copy() for k,v in E0.items()}
    for v in E1.values(): v[t+1:]+=r.normal(0,80,v[t+1:].shape)
    B=go(D_(y),E1,i); mv=np.nanmax(abs(A[:t+1]-B[:t+1])); af=np.nanmax(abs(A[t+1:]-B[t+1:])); ok=mv<1e-3 and af>0; bad+=not ok; print('clean' if ok else 'LEAK','final row',t,'moved',mv,'after',af,flush=True)
sys.exit(bad)
