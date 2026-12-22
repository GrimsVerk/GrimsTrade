"""Any model that peeks fails here. Scramble all prices from day T on and all inputs after day T; forecasts for days <= T must not move, later ones must.
Row dates come from the output's own d0. Run once with T on a refit day (= FROM) and once in the middle.
python leaktest.py PANEL SCRIPT-ARGS-TEMPLATE FROM TO T [T..]   template uses {panel} {d0} {d1} {out}
python leaktest.py --panel PRICES.pkl T   rebuilds the panel from scrambled raw prices and checks no input for day <= T moves"""
import sys,os,subprocess,numpy as np,tempfile
def model(pn,cmd,d0,d1,Ts):
    z=dict(np.load(pn)); bad=0
    with tempfile.TemporaryDirectory(dir='data') as td:
        n=int(np.searchsorted(z['days'],d1))+1; z={k:(v[:n] if k!='zones' else v) for k,v in z.items()}; a=int(np.searchsorted(z['days'],d0))
        def go(tag,y): np.savez(f'{td}/{tag}.npz',**y); subprocess.run(cmd.format(panel=f'{td}/{tag}.npz',out=f'{td}/o{tag}.npz',d0=d0,d1=d1),shell=True,check=True,stdout=subprocess.DEVNULL); return np.load(f'{td}/o{tag}.npz')['O']
        A=go('base',z); assert len(A)==n-a
        for T in Ts:
            i=int(np.searchsorted(z['days'],T)); y={k:v.copy() for k,v in z.items()}; r=np.random.default_rng(0); y['P'][i:]=r.normal(500,300,y['P'][i:].shape)
            for k in ('H','G','F','hol'): y[k][i+1:]=r.normal(3,2,y[k][i+1:].shape)
            B=go('s'+T,y); k=i-a+1; mv=np.nanmax(abs(A[:k]-B[:k])); nanok=(np.isnan(A[:k])==np.isnan(B[:k])).all(); aft=np.nanmax(abs(A[k:]-B[k:])) if k<len(A) else 0
            ok=mv<1e-3 and nanok and aft>0; bad+=not ok; print('clean' if ok else 'LEAK OR BROKEN TEST',T,'rows<=T',k,'moved',float(mv),'after',float(aft),flush=True)
    sys.exit(bad)
if __name__=='__main__':
    if sys.argv[1]=='--panel':
        import pandas as pd,panel; T=sys.argv[3]; d=pd.read_pickle(sys.argv[2]); e=d.copy(); m=e.utc>=pd.Timestamp(T)-pd.Timedelta(hours=2); m=m&(e.utc.dt.tz_localize('UTC').dt.tz_convert('Europe/Brussels').dt.tz_localize(None)>=pd.Timestamp(T)); e.loc[m,'price']=999.
        r=[]; F0=panel.requests.get
        for q,x in enumerate((d,e)):
            f=f'data/_lt{q}.npz'; panel.build(x,'2025-12-20',f); r.append(dict(np.load(f))); os.remove(f)
        i=int(np.searchsorted(r[0]['days'],T)); same=all(np.array_equal(r[0][k],r[1][k],equal_nan=True) for k in ('H','G','F','hol')); p=np.array_equal(r[0]['P'][:i],r[1]['P'][:i],equal_nan=True); print('panel clean' if same and p and (r[1]['P'][i:]==999).any() else 'PANEL LEAK')
    else: model(sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4],sys.argv[5:])
