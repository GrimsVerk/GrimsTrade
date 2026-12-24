"""Run every forecaster on PANEL for FROM..TO, results in OUTDIR/<name>.npz as [day,zone,member,24]. Same code for development, the sealed year and live.
python experts.py PANEL FROM TO OUTDIR [names]
Long runs: one process per zone and method, finished parts are kept, so a stopped run goes on where it was. Short runs (live, up to 20 days): each core takes a
quarter of the zones in one go, which saves the start-up time. JOBS = processes at once (default: the cores). SLOT = a command to put before each, if cores are shared."""
import sys,os,subprocess,numpy as np,time
MEMBERS=dict(pool=3,dnn=4); PROG=dict(gbm='x_gbm.py',lear='base_lear.py',learx='x_learx.py')
PARTS=12   # of the last step in long runs
def go(jobs):
    """Run (OUT, settings, command, last words) side by side; each writes OUT.npz only when it is complete."""
    py=sys.executable; cores=sorted(os.sched_getaffinity(0)); par=int(os.environ.get('JOBS',len(cores))); slot=os.environ.get('SLOT',''); env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
    free=list(range(par)); R=[]; bad=[]
    while jobs or R:
        for x in list(R):
            if x[0].poll() is not None:
                R.remove(x); free.append(x[2])
                if x[0].returncode: bad.append(x[1])
        if bad: [x[0].wait() for x in R]; raise RuntimeError(f'failed: {bad}')
        while jobs and free:
            o,e,cmd,zs=jobs.pop(0); c=free.pop(0); pin=slot or f'taskset -c {cores[c%len(cores)]}'
            R.append((subprocess.Popen(f'{pin} {py} {cmd} {o}.tmp.npz {zs} && mv {o}.tmp.npz {o}.npz',shell=True,env=dict(env,**e),stdout=subprocess.DEVNULL),o,c))
        time.sleep(.2)
def last_step(pn,d0,od):
    """The desk's final forecast for all days the forecasters have, [day,zone,24], made in parts that a stopped run finds again."""
    f=lambda q:f'{od}/part_desk_{q}'; go([(f(q),{},f'desk.py {pn} {d0} {od} {q} {PARTS}','') for q in range(PARTS) if not os.path.exists(f(q)+'.npz')]); R=[np.load(f(q)+'.npz')['O'] for q in range(PARTS)]
    O=R[0].copy()
    for x in R[1:]: m=~np.isfinite(O); O[m]=x[m]
    [os.remove(f(q)+'.npz') for q in range(PARTS)]; return O
def run(pn,d0,d1,od,names=('gbm','lear','learx','pool','dnn')):
    os.makedirs(od,exist_ok=True); nz=len(np.load(pn)['zones']); T=time.time(); par=int(os.environ.get('JOBS',len(os.sched_getaffinity(0))))
    short=(np.datetime64(d1)-np.datetime64(d0)).astype(int)<20; groups=[list(range(q,nz,par)) for q in range(min(par,nz))] if short else [[z] for z in range(nz)]
    jobs=[]; parts={}   # the nets first: they are the longest single jobs
    for n in names:
        if os.path.exists(f'{od}/{n}.npz'): continue
        parts[n]=[(f'{od}/part_{n}_{q}',{'MEMBER':str(q)},f'nets.py {n} {pn} {d0} {d1}','') for q in range(MEMBERS[n])] if n in MEMBERS else [(f'{od}/part_{n}_{g[0]}',{},f'{PROG[n]} {pn} {d0} {d1}',' '.join(map(str,g))) for g in groups]
        jobs+=[p for p in parts[n] if not os.path.exists(p[0]+'.npz')]
    jobs.sort(key=lambda p:'nets' not in p[2]); go(jobs)
    for n,ps in parts.items():
        z=[np.load(p[0]+'.npz') for p in ps]
        if n in MEMBERS: O=np.concatenate([x['O'] for x in z],2)
        else: O=np.concatenate([x['O'] for x in z],1)[:,np.argsort(np.concatenate([x['js'] for x in z]))]
        np.savez(f'{od}/tmp_{n}.npz',O=O); os.replace(f'{od}/tmp_{n}.npz',f'{od}/{n}.npz'); [os.remove(p[0]+'.npz') for p in ps]
    print(f'experts {d0} to {d1}: {time.time()-T:.0f} s',flush=True)
if __name__=='__main__': run(*sys.argv[1:5],*([tuple(sys.argv[5].split(','))] if len(sys.argv)>5 else []))
