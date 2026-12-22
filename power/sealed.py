"""The one attempt at the sealed year (delivery days 2025-12-21 to 2026-12-20).
sealed.py freeze            write FROZEN.json: a fingerprint of every file that makes a forecast or a score
sealed.py dev               score the practice year (2024-12-21 to 2025-12-20)
sealed.py run               refuses unless every fingerprint matches and no result exists; downloads the sealed prices, runs, scores, writes SEALED.json.
                            The coordinator runs it, once."""
import sys,os,json,hashlib,datetime as D,numpy as np
CODE='zones.py entsoe.py masks.py masks.json gfs.py ecmwf.py panel.py feats.py base_lear.py nets.py x_learx.py x_gbm.py stack.py experts.py combine.py desk.py score.py battery.py sealed.py'.split()
fp=lambda:{f:hashlib.sha256(open(f,'rb').read()).hexdigest() for f in CODE if os.path.exists(f)}
S0,S1='2025-12-21','2026-12-20'; FROM='2024-10-01'   # FROM: first day the forecasters are run on; the mix and the correcting model need a run-up
SMALL=('ME','MK')   # two small markets with short histories, shown apart
def evaluate(pn,d0,od,s0,s1,out):
    from desk import experts,clean,final,published,frame; from score import score,dm; from feats import load; import battery as B
    E=experts(od); n=len(E['lear']); f=frame(pn,d0,n); E={k:clean(v,f['Pall'],f['i']) for k,v in E.items()}
    fx=final(E,load(pn),f['i'])
    a,b=np.searchsorted(f['days'],s0),np.searchsorted(f['days'],s1)+1; pub=published(E); z=f['zones']; cut=lambda x:x[a:b]
    F={'DESK':cut(fx),**{k:cut(v) for k,v in pub.items()},'own LEARX':cut(E['learx'].mean(2)),'own GBM':cut(E['gbm'][:,:,0]),'own POOL':cut(E['pool'].mean(2)),'yesterday':cut(f['Y'])}
    main=[j for j,k in enumerate(z) if k not in SMALL]; R={}
    for nm,js in (('main',main),('all',list(range(len(z))))):
        R[nm]=score({k:v[:,js] for k,v in F.items()},f['T'][a:b][:,js],f['N'][a:b][:,js],[z[j] for j in js],'LEAR+DNN')
        zz=R[nm]; best={q:min(zz[k]['zone'][q] for k in ('LEAR','DNN','LEAR+DNN')) for q in zz['DESK']['zone']}; g={q:1-zz['DESK']['zone'][q]/best[q] for q in best}
        zz['_vs_best_per_zone']=dict(mean=float(np.mean(list(g.values()))),zones_won=sum(v>0 for v in g.values()),zones_5pct=sum(v>=.05 for v in g.values()),n=len(g),zone=g)
    bat={k:np.full((b-a,len(z)),np.nan) for k in ('perfect','DESK','LEAR','DNN','LEAR+DNN','naive','yesterday')}; T=f['T'][a:b]
    src=dict(F,perfect=f['P'][a:b],naive=f['N'][a:b])
    for k in bat:
        for j in range(len(z)):
            for t in range(b-a):
                if np.isfinite(T[t,j]).all() and all(np.isfinite(src[q][t,j]).all() for q in bat): bat[k][t,j]=B.settle(B.schedule(src[k][t,j]),T[t,j])
    m={k:np.nanmean(v,0)*365 for k,v in bat.items()}; R['battery']={k:{q:float(x) for q,x in zip(z,v)} for k,v in m.items()}
    R['battery_test']={k:dict(eur_mw_yr=float(np.nanmean((bat['DESK']-bat[k])[:,main])*365),t=float(dm(np.nanmean((bat['DESK']-bat[k])[:,main],1)))) for k in ('LEAR','DNN','LEAR+DNN','naive','yesterday')}
    json.dump(R,open(out,'w'),indent=1); np.savez(out.replace('.json','.npz'),desk=fx,days=f['days'],bat=np.stack(list(bat.values())),batk=list(bat)); return R
def show(R):
    for nm in ('main','all'):
        r=R[nm]; print(nm,r['_vs_best_per_zone']['n'],'zones, cells',r['_cells'],'vs best published per zone:',{k:(round(v,4) if isinstance(v,float) else v) for k,v in r['_vs_best_per_zone'].items() if k!='zone'})
        for k,v in r.items():
            if k[0]!='_': print(f"   {k:10s} MAE {v['mae']:.2f} rel {v['rel']:.4f} better than LEAR+DNN by {100*v['gain']:+.2f}% t {v['t']:+.1f} zones won {v['wins']}")
    print('battery EUR/MW/yr, mean of main zones:',{k:round(np.mean([x for q,x in v.items() if q not in SMALL])) for k,v in R['battery'].items()}); print('desk minus',R['battery_test'])
if __name__=='__main__':
    if sys.argv[1]=='freeze': json.dump(dict(time=D.datetime.now(D.UTC).isoformat(),files=fp()),open('FROZEN.json','w'),indent=1); print(open('FROZEN.json').read())
    elif sys.argv[1]=='dev': show(evaluate('data/dev.npz',FROM,'dev','2024-12-21','2025-12-20','dev/DEV.json'))
    elif sys.argv[1]=='run':
        assert json.load(open('FROZEN.json'))['files']==fp(),'code changed after the freeze'; assert not os.path.exists('SEALED.json'),'already used'
        import panel,experts,entsoe
        entsoe.load(D.date.fromisoformat(S0),D.date.fromisoformat(S1),sealed=True); panel.from_store(S1,'data/full.npz',sealed=True); experts.run('data/full.npz',S0,S1,'seal'); os.makedirs('all',exist_ok=True)
        for k in ('gbm','lear','learx','pool','dnn'): np.savez(f'all/{k}.npz',O=np.concatenate([np.load(f'dev/{k}.npz')['O'],np.load(f'seal/{k}.npz')['O']]))
        json.dump(dict(days=[S1]),open('state.json','w')); show(evaluate('data/full.npz',FROM,'all',S0,S1,'SEALED.json'))
