"""The paper battery: 1 MW / 2 MWh, 88% round trip, at most one full cycle a day, empty at midnight, wear 5 EUR per MWh delivered.
schedule(f) plans on a FORECAST; settle(plan, real) pays REAL auction prices. Exact optimum by linear programming on the LP dual is overkill:
with 1 MW and 2 MWh the best plan charges in hours i,j and discharges later, so a small dynamic programme over stored energy is exact on a fine grid."""
import numpy as np, numba as nb
ETA=.88**.5; WEAR=5.; FEE=.14; CUT=.10
G=40  # energy grid cells for 2 MWh stored (0.05 MWh)
@nb.njit(cache=True)
def _dp(p,eta,wear,fee,Gc):
    T=len(p); cap=2.; de=cap/Gc; up=int(np.floor(eta/de+1e-9)); dn=int(np.floor(1/eta/de+1e-9)); 
    # state: energy cell e, throughput used u (cells charged so far, max Gc)
    V=np.full((T+1,Gc+1,Gc+1),-1e18); V[T,0,:]=0.; A=np.zeros((T,Gc+1,Gc+1),nb.int32)
    for t in range(T-1,-1,-1):
        for e in range(Gc+1):
            for u in range(e,Gc+1):
                b=V[t+1,e,u]; a=0
                for k in range(1,min(up,Gc-e,Gc-u)+1):
                    q=k*de/eta; v=-q*(p[t]+fee)+V[t+1,e+k,u+k]
                    if v>b+1e-9: b=v; a=k
                for k in range(1,min(dn,e)+1):
                    q=k*de*eta; v=q*(p[t]-fee-wear)+V[t+1,e-k,u]
                    if v>b+1e-9: b=v; a=-k
                V[t,e,u]=b; A[t,e,u]=a
    x=np.zeros(T); e=u=0
    for t in range(T):
        a=A[t,e,u]
        if a>0: x[t]=-a*de/eta; u+=a
        elif a<0: x[t]=-a*de*eta
        e+=a
    return x
def schedule(f): return _dp(np.asarray(f,float),ETA,WEAR,FEE,G)      # MWh per hour, + sell, - buy
def settle(x,p,fee=FEE,cut=CUT,wear=WEAR):
    g=(x*p).sum()-fee*abs(x).sum()-wear*x[x>0].sum(); return g-cut*max(g,0) 
if __name__=='__main__':
    z=np.load('data/dev.npz'); j=list(z['zones']).index('DE'); P=z['P'][:,j]; d=z['days']; import time; t=time.time()
    for y in ('2023','2024','2025'):
        k=[i for i,x in enumerate(d) if x.startswith(y) and np.isfinite(P[i]).all() and i>0]; pf=np.array([settle(schedule(P[i]),P[i],cut=0) for i in k]); nv=np.array([settle(schedule(P[i-1]),P[i],cut=0) for i in k])
        print(y,'perfect',round(pf.mean()*365),'yesterday',round(nv.mean()*365),round(nv.sum()/pf.sum(),3))
    print('%.0fs'%(time.time()-t))
