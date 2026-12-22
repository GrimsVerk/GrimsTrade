"""Any model that peeks fails here. Scramble all prices from day T on and all inputs after day T; forecasts for days <= T must not move, later ones must.
Row dates come from the output's own d0. Run once with T on a refit day (= FROM) and once in the middle.
python leaktest.py PANEL SCRIPT-ARGS-TEMPLATE FROM TO T [T..]   template uses {panel} {d0} {d1} {out}
python leaktest.py --panel LASTDAY T   rebuilds the panel from scrambled prices and checks that no input, and no price before day T, moves"""
WORDS=('zones','nb','area')   # labels per zone, not days
import sys,os,subprocess,numpy as np,tempfile
def model(pn,cmd,d0,d1,Ts):
    z=dict(np.load(pn)); bad=0
    with tempfile.TemporaryDirectory(dir='data') as td:
        n=int(np.searchsorted(z['days'],d1))+1; z={k:(v if k in WORDS else v[:n]) for k,v in z.items()}; a=int(np.searchsorted(z['days'],d0))
        def go(tag,y): np.savez(f'{td}/{tag}.npz',**y); subprocess.run(cmd.format(panel=f'{td}/{tag}.npz',out=f'{td}/o{tag}.npz',d0=d0,d1=d1),shell=True,check=True,stdout=subprocess.DEVNULL); return np.load(f'{td}/o{tag}.npz')['O']
        A=go('base',z); assert len(A)==n-a
        for T in Ts:
            i=int(np.searchsorted(z['days'],T)); y={k:v.copy() for k,v in z.items()}; r=np.random.default_rng(0); y['P'][i:]=r.normal(500,300,y['P'][i:].shape)
            for k in ('H','F','hol'): y[k][i+1:]=r.normal(3,2,y[k][i+1:].shape)
            B=go('s'+T,y); k=i-a+1; mv=np.nanmax(abs(A[:k]-B[:k])); nanok=(np.isnan(A[:k])==np.isnan(B[:k])).all(); aft=np.nanmax(abs(A[k:]-B[k:])) if k<len(A) else 0
            ok=mv<1e-3 and nanok and aft>0; bad+=not ok; print('clean' if ok else 'LEAK OR BROKEN TEST',T,'rows<=T',k,'moved',float(mv),'after',float(aft),flush=True)
    sys.exit(bad)
if __name__=='__main__':
    if sys.argv[1]=='--panel':
        import datetime as D,panel,entsoe; last,T=sys.argv[2:4]; P,R=entsoe.table(D.date.fromisoformat(panel.D0),D.date.fromisoformat(last),panel.ZN); i=(D.date.fromisoformat(T)-D.date.fromisoformat(panel.D0)).days; r=[]
        for q in (0,1):
            X=P.copy(); X[i:]=np.where(R[i:],999.,np.nan) if q else X[i:]; f=f'data/_lt{q}.npz'; panel.build(X,R,last,f); r.append(dict(np.load(f))); os.remove(f)
        same=all(np.array_equal(r[0][k],r[1][k],equal_nan=True) for k in ('H','F','hol')); p=np.array_equal(r[0]['P'][:i],r[1]['P'][:i],equal_nan=True); ok=same and p and (r[1]['P'][i:]==999).any(); print('panel clean' if ok else 'PANEL LEAK',T); sys.exit(not ok)
    else: model(sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4],sys.argv[5:])
