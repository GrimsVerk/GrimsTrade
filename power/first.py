import numpy as np,glob,sys
from score import *
z=np.load('data/dev.npz'); D0='2024-10-01'; i=np.searchsorted(z['days'],D0); P=z['P'][i:]; zn=[str(x) for x in z['zones']]; dow=(z['days'].astype('datetime64[D]').view('i8')+3)%7; N=naive(z['P'],dow)[i:]
def get(p):
    O=None
    for f in glob.glob(f'out/{p}_[0-9].npz'):
        q=np.load(f); o=q['O']
        if O is None: O=np.full((len(P),30)+o.shape[2:],np.nan)
        O[:,q['js']]=o
    return O
if __name__=='__main__':
    g=get('gbm'); l=get('lear')
    for j in range(30):
        e=lambda f:np.nanmean(abs(f-P)[:,j]).round(2) if f is not None else None
        if np.isfinite(g[:,j]).any(): print(zn[j],'naive',e(N),'gbm',e(g[:,:,0]),'lear',e(l.mean(2)) if l is not None and np.isfinite(l[:,j]).any() else '-', 'both',e((g[:,:,0]+l.mean(2))/2) if l is not None else '')
