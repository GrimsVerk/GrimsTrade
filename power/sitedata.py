"""Numbers for the desk page (site/data.json). No downloaded price is written: only our forecasts, plans, errors and paper results."""
import os,json,numpy as np
from desk import experts,clean,published; from feats import load; import battery as B
from sealed import SMALL
OPEN=os.path.exists('SEALED.json'); RES,DIR,PN=('SEALED','all','data/full.npz') if OPEN else ('dev/DEV','dev','data/dev.npz')   # the sealed year once it is done, the practice year before
R=json.load(open(RES+'.json')); LIVE=[k for k in R['all']['_vs_best_per_zone']['zone'] if k not in SMALL]; z=np.load(RES+'.npz'); F=z['desk']; days=[str(d) for d in z['days']]; D=load(PN); i=int(np.searchsorted(D['days'],days[0])); P=D['P'][i:i+len(days)]; Z=D['zones']
E=experts(DIR); pub=published({k:clean(E[k],D['P'],i) for k in ('lear','dnn')})['LEAR+DNN']; S={}
for t in range(len(days)-28,len(days)):
    d=dict(forecast={},trades={},err={},pnl={})
    for k in LIVE:
        j=Z.index(k)
        if not np.isfinite(F[t,j]).all(): continue
        x=B.schedule(F[t,j]); d['forecast'][k]=[round(float(v),1) for v in F[t,j]]; d['trades'][k]=[round(float(v),2) for v in x]
        if np.isfinite(P[t,j]).all(): d['err'][k]=[round(float(abs(F[t,j]-P[t,j]).mean()),1),round(float(abs(pub[t,j]-P[t,j]).mean()),1)]; d['pnl'][k]=round(float(B.settle(x,P[t,j])),1)
    S[days[t]]=d
v=R['main']['_vs_best_per_zone']; b={k:np.mean([R['battery'][k][q] for q in LIVE]) for k in ('perfect','DESK','LEAR+DNN','naive')}
gain=v['mean']; lo=min(v['zone'].items(),key=lambda q:q[1]); hi=max(v['zone'].items(),key=lambda q:q[1]); print(gain,lo,hi,b,{k:len(d['forecast']) for k,d in S.items()})
T=json.load(open('site/text.json')); json.dump(dict(text=T,days=S,test=dict(zone=v['zone']),money=[['Perfect foresight',b['perfect'],False],['The desk',b['DESK'],True],['Best rival',b['LEAR+DNN'],False],['Simple rule',b['naive'],False]],record=[]),open('site/data.json','w'),separators=(',',':'))
