"""Run every forecaster on PANEL for FROM..TO, 4 processes, results in OUTDIR/<name>.npz as [day,zone,member,24]. Same code for development, the sealed year and live.
python experts.py PANEL FROM TO OUTDIR [names]"""
import sys,os,subprocess,numpy as np,itertools,time
def run(pn,d0,d1,od,names=('gbm','lear','learx','pool','dnn')):
    os.makedirs(od,exist_ok=True); py=sys.executable; nz=len(np.load(pn)['zones']); env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'); T=time.time()
    prog=dict(gbm='x_gbm.py',lear='base_lear.py',learx='x_learx.py'); jobs=[(n,z) for n in names if n in prog for z in range(nz)]; R=[]
    jobs=[(n,z) for n,z in jobs if not os.path.exists(f'{od}/part_{n}_{z}.npz')]
    while jobs or R:
        R=[(p,w) for p,w in R if p.poll() is None or (p.returncode!=0 and (_ for _ in ()).throw(Exception(w)))]
        while jobs and len(R)<4:
            n,z=jobs.pop(0); o=f'{od}/part_{n}_{z}'; R.append((subprocess.Popen(f'{py} {prog[n]} {pn} {d0} {d1} {o}.tmp.npz {z} && mv {o}.tmp.npz {o}.npz',shell=True,env=env,stdout=subprocess.DEVNULL),o))
        time.sleep(.3)
    for n in names:
        if n in prog: np.savez(f'{od}/{n}.npz',O=np.concatenate([np.load(f'{od}/part_{n}_{z}.npz')['O'] for z in range(nz)],1)); [os.remove(f'{od}/part_{n}_{z}.npz') for z in range(nz)]
        elif not os.path.exists(f'{od}/{n}.npz'): subprocess.run([py,'nets.py',n,pn,d0,d1,f'{od}/{n}.npz'],check=True)
        print(n,'%.0fs'%(time.time()-T),flush=True)
if __name__=='__main__': run(*sys.argv[1:5],*([tuple(sys.argv[5].split(','))] if len(sys.argv)>5 else []))
