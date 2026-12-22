"""The frozen scorer. Error = mean absolute error, EUR/MWh, per zone; pooled = mean over zones of MAE / naive MAE.
Naive = same hour a week ago on Mon, Sat, Sun; yesterday otherwise. Test: per-day pooled loss difference, HAC (7 lags)."""
import numpy as np,math
def naive(P,dow):
    f=np.full_like(P,np.nan); f[1:]=P[:-1]; w=np.isin(dow,[0,5,6]); k=np.where(w)[0]; k=k[k>=7]; f[k]=P[k-7]; return f
def dm(d,L=7):
    d=d[np.isfinite(d)]; x=d-d.mean(); v=(x@x)/len(d)
    for l in range(1,L+1): v+=2*(1-l/(L+1))*(x[l:]@x[:-l])/len(d)
    return d.mean()/math.sqrt(max(v,1e-12)/len(d))
def score(F,P,N,zones,bench):
    """F: dict name->[day,zone,24]; P truth; N naive. Only cells every method and the truth have are scored."""
    ok=np.isfinite(P)&np.isfinite(N)
    for f in F.values(): ok&=np.isfinite(f)
    E={k:np.where(ok,abs(f-P),np.nan) for k,f in F.items()}; nm=np.nanmean(np.where(ok,abs(N-P),np.nan),(0,2))
    z={k:np.nanmean(e,(0,2)) for k,e in E.items()}; day={k:np.nanmean(np.nanmean(e,2)/nm,1) for k,e in E.items()}
    r={k:dict(rel=float(np.nanmean(z[k]/nm)),mae=float(np.nanmean(z[k])),zone={q:float(v) for q,v in zip(zones,z[k])}) for k in F}
    for k in F: r[k]['gain']=1-r[k]['rel']/r[bench]['rel']; r[k]['t']=0 if k==bench else dm(day[k]-day[bench]); r[k]['wins']=int((z[k]<z[bench]).sum())
    r['_naive']={q:float(v) for q,v in zip(zones,nm)}; r['_cells']=int(ok.sum()); return r
