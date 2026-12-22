import numpy as np,glob
from first import *
lx=np.concatenate([np.load(f'dev/part_learx_{j}.npz')['O'] for j in range(30)],1); k=slice(-365,None); g=[]
for f in sorted(glob.glob('dev/part_lear_*.npz'))+(['dev/lear.npz'] if __import__('os').path.exists('dev/lear.npz') else []):
    if 'tmp' in f: continue
    q=np.load(f); js=q['js'] if 'js' in q.files else range(30)
    for a,j in enumerate(js):
        o=q['O'][:,a]; e=lambda x:float(np.nanmean(abs(x[k]-P[k,j]))); L=e(o.mean(1)); X=e(lx[:,j].mean(1)); g.append(1-X/L); print(zn[j],'naive %.2f lear %.2f learx %.2f gain %.1f%% both %.2f'%(e(N[:,j]),L,X,100*(1-X/L),e((o.mean(1)+lx[:,j].mean(1))/2)))
print('mean gain',np.mean(g))
