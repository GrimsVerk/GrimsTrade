"""From the experts' forecasts to the desk's final forecast. Used unchanged for development, the sealed year and live."""
import os, sys, numpy as np, stack
from combine import mix
from score import naive
from feats import load
OWN=('learx','gbm','pool'); PUB=('lear','dnn')
def experts(od,names=OWN+PUB): return {n:np.load(f'{od}/{n}.npz')['O'].astype('f8') for n in names}   # [day,zone,member,24]
def clean(o,P0,i):  # a member that explodes is held inside the last 60 days' range, widened; P0 = prices, i = index of o[0]
    for t in range(len(o)):
        r=P0[max(0,i+t-60):i+t]; lo,hi=np.nanmin(r,(0,2)),np.nanmax(r,(0,2)); w=.35*(hi-lo); o[t]=np.clip(o[t],(lo-w)[:,None,None],(hi+w)[:,None,None])
    return o
def published(E): 
    L,D=E['lear'].mean(2),E['dnn'].mean(2); return {'LEAR':L,'DNN':D,'LEAR+DNN':(L+D)/2}
def members(E):
    M=[E['learx'][:,:,k] for k in range(E['learx'].shape[2])]+[E['gbm'][:,:,0],E['pool'].mean(2),E['lear'].mean(2),E['dnn'].mean(2)]
    M=np.stack(M); m=np.nanmean(M,0); return np.where(np.isfinite(M),M,m)
def final(E,D,i,first=None,part=None):
    """D = feats.load(panel), i = its index of the experts' first day. Weighted mix, then the correcting model. first = only that row on is needed (live)."""
    M=members(E); P=D['P'][i:i+M.shape[1]]; return stack.run(M,D,i,mix(M,P)[0],nt=len(os.sched_getaffinity(0)),first=first,part=part)
def frame(pn,d0,n):
    z=np.load(pn); days=z['days']; i=int(np.searchsorted(days,d0)); D=(days.astype('datetime64[D]').view('i8')+3)%7; P=z['P']; N=naive(P,D); Y=np.full_like(P,np.nan); Y[1:]=P[:-1]
    T=np.where(z['real'],P,np.nan) if 'real' in z.files else P   # hours that were interpolated are never scored
    return dict(days=days[i:i+n],P=P[i:i+n],T=T[i:i+n],N=N[i:i+n],Y=Y[i:i+n],zones=[str(x) for x in z['zones']],i=i,Pall=P)
if __name__=='__main__':   # one part of the last step, for long runs: python desk.py PANEL FROM FOLDER Q K OUT
    pn,d0,od,q,k,out=sys.argv[1:7]; E=experts(od); f=frame(pn,d0,len(E['lear'])); E={a:clean(v,f['Pall'],f['i']) for a,v in E.items()}; np.savez(out,O=final(E,load(pn),f['i'],part=(int(q),int(k))))
