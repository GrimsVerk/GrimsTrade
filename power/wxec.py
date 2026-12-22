import numpy as np,pandas as pd,sys
from concurrent.futures import ProcessPoolExecutor
from panel import *
if __name__=='__main__':
    d=pd.date_range(D0,sys.argv[1]); ch=np.array_split(np.arange(len(d)),4)
    with ProcessPoolExecutor(4) as ex: H=np.concatenate(list(ex.map(weather2,[d[c] for c in ch])))
    np.savez('data/wxec.npz',H=H); print(H.shape,'days with ECMWF',int(np.isfinite(H[:,0,0]).all(1).sum()))
