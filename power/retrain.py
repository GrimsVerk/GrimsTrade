"""From an ENTSO-E key to frozen models, one command: python retrain.py
Loads prices up to 2025-12-20 only, checks them, builds the inputs, runs every forecaster over the practice year, scores it, tests every model for
peeking, and freezes. It stops at the first step that fails, and a second start goes on where the first one stopped. About two and a half hours on 4 free cores, most of a day on one.
python retrain.py check          key and prices only (some minutes), then the data report
python retrain.py delete-ember   after the freeze: removes the development prices from Ember and everything made from them
Never touches the sealed year: the loader refuses prices from 2025-12-21 on, and nothing here asks for them."""
import sys,os,json,time,shutil,subprocess,datetime as D,numpy as np
import entsoe,panel,sealed; from zones import ZONES
LAST='2025-12-20'; FROM=sealed.FROM; ENOUGH=.95   # share of the last 1,460 days a zone must have
LEAKDAYS=('2025-03-01','2025-04-02',['2025-03-01','2025-03-19'])   # a stretch, and the days from which prices are scrambled: a refit day and one in mid-block
EMBER=['data/dev.pkl','attic/ember','lab','dev_yahoo','fake','old','out','attack','chk','dev_f.npz']   # everything that holds Ember's or Yahoo's prices or came from them
d_=D.date.fromisoformat; LOG='RETRAIN.json'
def say(step,**k):
    r=json.load(open(LOG)) if os.path.exists(LOG) else {}; r[step]=dict(k,at=D.datetime.now(D.UTC).isoformat(timespec='seconds')); json.dump(r,open(LOG,'w'),indent=1); print(f'--- {step}',k if step!='code' else len(k['files']),flush=True)
def sh(cmd):
    pre=os.environ.get('SLOT',''); r=subprocess.run(f'{pre} {sys.executable} {cmd}',shell=True,capture_output=True,text=True); print(r.stdout.strip()[-1500:],flush=True)
    if r.returncode: sys.exit(f'STOPPED: {cmd}\n{r.stderr[-1500:]}')
    return r.stdout
def keep_old():
    """The Ember panel and forecasts lie where the new ones go: put them aside once."""
    if os.path.exists('data/dev.npz') and not os.path.exists('data/prices/.entsoe'):
        os.makedirs('attic/ember/dev',exist_ok=True); [shutil.move(f'data/{f}',f'attic/ember/{f}') for f in ('dev.npz','dev_w.npz') if os.path.exists(f'data/{f}')]; [shutil.move(f'dev/{f}',f'attic/ember/dev/{f}') for f in os.listdir('dev')]
    os.makedirs('data/prices',exist_ok=True); os.makedirs('dev',exist_ok=True); open('data/prices/.entsoe','w').close()
def corrected(k,days,x):
    """The development prices with their own mistakes, found on 2026-12-23, taken out. Each was settled by evidence that does not come from the comparison itself."""
    d=np.array(days)
    if k in ('DE','AT'): x[d>='2025-10-01']=np.nan   # they hold the average of the common auction and the exchange's own second one, in every hour (1920 of 1920). Position 1 is the common one: 32% of Germany's quarter-hours cost exactly what DK1's do, with position 2 none
    if k=='IE':                                      # one day late: moved back, they equal ENTSO-E's. ENTSO-E's fall with the wind of the same day (-0.64; the others with the day before's) and are low on Saturday and Sunday (the others on Sunday and Monday)
        x[:-1]=x[1:].copy(); x[-1]=np.nan; x[np.char.startswith(d,'2023-07')]=np.nan   # July 2023: only ENTSO-E's follow the wind
        lng=[round((entsoe.day0(d_(s)+D.timedelta(1))-entsoe.day0(d_(s)))/entsoe.H) for s in days]; x[[i for i in range(len(days)) if lng[i]!=24 or lng[min(i+1,len(days)-1)]!=24]]=np.nan   # clock changes: there one day back is not 24 hours back
        x[d>='2025-10-01']=np.nan                    # from here the two differ by 4 euro on average. Cause not found. ENTSO-E offers one hourly series, and that is what we use
    return x
def against_ember():
    """Zones that are one country must agree with the development prices of the same days. Only shares are shown."""
    f='attic/ember/dev.npz'
    if not os.path.exists(f): return {}
    z=np.load(f); zn=[str(x) for x in z['zones']]; days=[str(x) for x in z['days']]; P,R=entsoe.table(d_(days[0]),d_(days[-1])); out={}
    for j,k in enumerate(ZONES):
        if k in zn: e=abs(P[:,j]-corrected(k,days,np.where(z['real'][:,zn.index(k)],z['P'][:,zn.index(k)],np.nan))); e=e[np.isfinite(e)]; out[k]=dict(hours=len(e),within_10_cents=round(float((e<.1).mean()),4) if len(e) else None)
    return out
def prices():
    if not entsoe.probe(): sys.exit('STOPPED: no key that works. See the head of entsoe.py.')
    t=time.time(); a,b=d_(panel.D0),d_(LAST); entsoe.load(a,b); R=entsoe.report(a,b); P,_=entsoe.table(b-D.timedelta(1459),b); full=(np.isfinite(P).sum(2)>=22).mean(0); thin=[z for j,z in enumerate(ZONES) if full[j]<ENOUGH and z not in sealed.SMALL]; m=against_ember(); off=[k for k,v in m.items() if v['hours'] and v['within_10_cents']<.99]
    say('prices',seconds=round(time.time()-t),zones=len(ZONES),thin=thin,no_price_at_all=[z for z in ZONES if not R[z]['first']],starts={z:R[z]['first'] for z in ZONES if R[z]['first'] and R[z]['first']>panel.D0},differs_from_development_prices=off,agreement={k:v['within_10_cents'] for k,v in m.items()})
    if thin or off: sys.exit('STOPPED: look at the report above. Zones with too few days, or that differ from the prices we knew, need a decision in zones.py or entsoe.py, not a guess.')
def tests():
    a,b,T=LEAKDAYS; T=' '.join(T); nz=len(ZONES); zs=' '.join(str(j) for j in sorted({0,nz//2,nz-1})); done=json.load(open(LOG)).get('peeking',{}).get('clean',[])
    todo={'panel':f'leaktest.py --panel {LAST} {T.split()[1]}',**{p:f'leaktest.py data/dev.npz "{sys.executable} {p}.py {{panel}} {{d0}} {{d1}} {{out}} {zs}" {a} {b} {T}' for p in ('base_lear','x_learx','x_gbm')},**{k:f'leaktest.py data/dev.npz "MEMBER=0 {sys.executable} nets.py {k} {{panel}} {{d0}} {{d1}} {{out}}" {a} {b} {T}' for k in ('pool','dnn')},'last step':'leakfinal.py'}
    for k,c in todo.items():
        if k not in done: sh(c); done.append(k); say('peeking',clean=done)
def same_code():
    """Results of an earlier start count only if the code is still the same; otherwise everything but the prices is made again."""
    c=sealed.fp(); r=json.load(open(LOG)) if os.path.exists(LOG) else {}; old=r.get('code')
    if old and old['files']!=c:
        print('the code changed since the last start: forecasts, score and tests are made again'); os.remove(LOG); [os.remove(f'dev/{f}') for f in os.listdir('dev')]
        if os.path.exists('data/dev.npz'): os.remove('data/dev.npz')
    say('code',files=c)
def main():
    assert not os.path.exists('SEALED.json'),'the sealed test is done: no retraining on this record'
    keep_old(); prices()
    if sys.argv[1:]==['check']: return
    same_code()
    if not os.path.exists('data/dev.npz'): P,H=panel.from_store(LAST,'data/dev.tmp.npz'); assert np.isfinite(H).all((1,2,3)).mean()>.95,'weather files are missing'; os.replace('data/dev.tmp.npz','data/dev.npz'); [os.remove(f'dev/{f}') for f in os.listdir('dev')]; say('panel',days=len(P),days_without_weather=int((~np.isfinite(H).all((1,2,3))).sum()))
    import experts; t=time.time(); experts.run('data/dev.npz',FROM,LAST,'dev'); say('forecasters',seconds_this_time=round(time.time()-t))
    if 'practice score' not in json.load(open(LOG)) or not os.path.exists('dev/DEV.json'):
        sh('sealed.py dev'); R=json.load(open('dev/DEV.json')); say('practice score',vs_best_published=R['main']['_vs_best_per_zone']['mean'],zones=R['main']['_vs_best_per_zone']['n'],zones_won=R['main']['_vs_best_per_zone']['zones_won'],zones_5pct=R['main']['_vs_best_per_zone']['zones_5pct'])
    tests(); sh('sealed.py freeze'); json.dump(dict(days=[LAST]),open('state.json','w')); say('frozen',files=len(json.load(open('FROZEN.json'))['files'])); print('Done. Next, once and by the coordinator: python sealed.py run')
def delete_ember():
    assert os.path.exists('FROZEN.json') and json.load(open(LOG)).get('frozen'),'only after the ENTSO-E models are frozen'
    for f in EMBER:
        if os.path.isdir(f): shutil.rmtree(f)
        elif os.path.exists(f): os.remove(f)
        else: continue
        print('deleted',f)
if __name__=='__main__': delete_ember() if sys.argv[1:]==['delete-ember'] else main()
