import sys; from first import *
js=[9,11,2,24,7]; Q=P[-120:]; B=None
for v in sys.argv[1:]:
    o=np.load(f'out/e_{v}.npz')['O']; r=[np.nanmean(abs(o[:,i].mean(1)-Q[:,j])) for i,j in enumerate(js)]; B=B or r; print(v,np.round(r,2),'rel',np.round(np.mean(np.array(r)/B),4),'per window',[np.round(np.mean([np.nanmean(abs(o[:,i,w]-Q[:,j]))/B[i] for i,j in enumerate(js)]),3) for w in range(o.shape[2])])
