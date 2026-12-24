"""Lock tomorrow's forecasts and paper trades before the auctions close, or settle finished days.
live.py fetch DAY      the real prices the models look back on (all public since the afternoon before last); can run hours ahead
live.py lock DAY       needs prices through the day before and last night's weather; each zone is left out from ten minutes before its own auction closes
live.py settle         scores every locked day whose real prices are out
live.py rehearse DAY   the same as lock for a day up to 2025-12-20 and without the clock; writes rehearsal/DAY.json, never the ledger
Paper only: this program has no way to send an order anywhere. Prices are used, never written to the ledger (licence: see entsoe.py)."""
import sys,os,json,hashlib,datetime as D,numpy as np
from zones import ZONES,lock_by
BACK=1500   # days of prices the models look back on: their longest window is 1456 days, plus two weeks of lags
FROM='2024-10-01'; NAMES=('gbm','lear','learx','pool','dnn')
now=lambda:D.datetime.now(D.UTC); day_=D.date.fromisoformat
def opened(): assert os.path.exists('SEALED.json') and os.path.exists('FROZEN.json'),'no live day before the sealed test: FROZEN.json or SEALED.json is missing'
def fetch(day,sealed=True):
    import entsoe
    last=day_(day)-D.timedelta(1); first=last-D.timedelta(BACK); entsoe.load(first,last,sealed=sealed)
    def there(): P,_=entsoe.table(last,last,sealed=sealed); return [z for j,z in enumerate(ZONES) if np.isfinite(P[0,j]).sum()>=22]
    have=there(); lack=[z for z in ZONES if z not in have]   # a file is named after its last day, so what is stored was fetched for this same night: only zones still without prices are asked for again
    if lack:
        try: entsoe.load(first,last,zones=lack,sealed=sealed,fresh=8); have=there()
        except entsoe.EntsoeError as e:
            have=there()   # some may have come before it failed
            if not have: raise
            print('no second look at',' '.join(lack),'-',entsoe.hide(e))
    print('prices of',last,'for',len(have),'of',len(ZONES),'zones'+(', missing '+' '.join(z for z in ZONES if z not in have) if len(have)<len(ZONES) else '')); return have
def forecast(day,have,od,sealed=True):
    """Every model's forecast for `day`. Days since the last lock are caught up. Returns the record, without the times."""
    import panel,gfs,ecmwf,experts; from desk import experts as rd,clean,final,published,frame; from feats import load; import battery as B
    prev=day_(day)-D.timedelta(1); [m.day(prev) for m in (gfs,ecmwf)]; w=[os.path.exists(f'{x}/{prev:%Y%m%d}.npz') for x in ('wx','ec')]; print('weather GFS, ECMWF',w,flush=True); assert any(w),'no weather at all'
    pn=f'data/live_{day}.npz'; panel.from_store(day,pn,sealed,first=str(prev-D.timedelta(BACK)),hide_last=True,new=str(prev-D.timedelta(3))); last=json.load(open('state.json'))['days'][-1]; d0=str(day_(last)+D.timedelta(1)); experts.run(pn,d0,day,od)
    for k in NAMES: np.savez(f'all/{k}.tmp.npz',O=np.concatenate([np.load(f'all/{k}.npz')['O'],np.load(f'{od}/{k}.npz')['O']])); os.replace(f'all/{k}.tmp.npz',f'all/{k}.npz')
    n=(day_(day)-day_(FROM)).days+1; json.dump(dict(days=[day]),open('state.json','w')); E=rd('all'); assert len(E['lear'])==n,(len(E['lear']),n)
    f=frame(pn,FROM,n); E={k:clean(v,f['Pall'],f['i']) for k,v in E.items()}; F=final(E,load(pn),f['i'],first=n-1)[-1]; pub={k:v[-1] for k,v in published(E).items()}; r=dict(delivery=day,weather=dict(gfs=w[0],ecmwf=w[1]),forecast={},trades={},rivals={},lock_by={},skipped=[])
    for j,k in enumerate(f['zones']):
        if k not in have or not np.isfinite(F[j]).all(): r['skipped'].append(k); continue
        r['forecast'][k]=[round(float(x),2) for x in F[j]]; r['trades'][k]=[round(float(x),3) for x in B.schedule(F[j])]; r['rivals'][k]={q:[round(float(x),2) for x in v[j]] for q,v in pub.items()}; r['lock_by'][k]=lock_by(k,day_(day)).strftime('%Y-%m-%dT%H:%M:%SZ')
    return r
def only(r,keep):
    for q in ('forecast','trades','rivals','lock_by'): r[q]={k:v for k,v in r[q].items() if k in keep}
def lock(day):
    opened(); last=max(lock_by(z,day_(day)) for z in ZONES); assert now()<last,'too late: every auction may be closed'; have=fetch(day); r=forecast(day,have,f'live/run_{day}')
    t=now(); late=[k for k in r['forecast'] if t>=lock_by(k,day_(day))]; only(r,set(r['forecast'])-set(late)); assert r['forecast'],'finished too late'
    r.update(locked_at=t.strftime('%Y-%m-%dT%H:%M:%SZ'),late=late,code=json.load(open('FROZEN.json'))['files']); s=json.dumps(r,sort_keys=True,separators=(',',':')); os.makedirs('ledger',exist_ok=True); assert not os.path.exists(f'ledger/{day}.json'),'already locked'; open(f'ledger/{day}.json','w').write(s)
    h=hashlib.sha256(s.encode()).hexdigest(); prevh=open('ledger/chain.txt').read().split()[-1] if os.path.exists('ledger/chain.txt') else '0'; open('ledger/chain.txt','a').write(f"{day} {r['locked_at']} {h} {hashlib.sha256((prevh+h).encode()).hexdigest()}\n"); print('locked',day,len(r['forecast']),'zones, too late for',late or 'none','skipped',r['skipped'] or 'none',h)
def rehearse(day):
    import entsoe
    assert day_(day)<entsoe.SEAL and not os.path.exists('ledger'),'only days before the sealed year, and in a copy of this folder: it adds to all/'; t=now(); have=fetch(day,sealed=False); r=forecast(day,have,f'rehearsal/run_{day}',sealed=False); r['seconds']=round((now()-t).total_seconds()); json.dump(r,open(f'rehearsal/{day}.json','w')); print('rehearsed',day,len(r['forecast']),'zones in',r['seconds'],'s, skipped',r['skipped'] or 'none')
def settle():
    """Errors and paper profit. The yardsticks "naive" and "yesterday" are rebuilt here from real prices and never stored."""
    import panel,battery as B,entsoe; opened(); out={}; L=[json.load(open(f'ledger/{f}')) for f in sorted(os.listdir('ledger')) if f[0]=='2' and f.endswith('.json')]
    if L: a,b=(day_(L[q]['delivery']) for q in (0,-1)); entsoe.load(a-D.timedelta(7),b,sealed=True,fresh=8)
    for r in L:
        d=day_(r['delivery']); Q,R=entsoe.table(d-D.timedelta(7),d,sealed=True); Q=panel.tidy(Q)[0]; P,Y=Q[7],Q[6]; N=Q[0] if d.weekday() in (0,5,6) else Q[6]; o={}
        for k,v in r['forecast'].items():
            j=panel.ZN.index(k); p=P[j]; real=R[7,j]; rv=dict(r['rivals'][k],naive=N[j],yesterday=Y[j])
            if not np.isfinite(p).all(): continue
            e=lambda x:float(abs(np.array(x)-p)[real].mean()); o[k]=dict(err=dict(DESK=e(v),**{q:e(x) for q,x in rv.items() if np.isfinite(x).all()}),pnl=dict(DESK=float(B.settle(np.array(r['trades'][k]),p)),**{q:float(B.settle(B.schedule(x),p)) for q,x in rv.items() if np.isfinite(x).all()}))
        if o: out[r['delivery']]=o
    json.dump(out,open('settled.json','w')); print({k:len(v) for k,v in out.items()}); return out
if __name__=='__main__':
    c=sys.argv[1]
    if c=='settle': settle()
    elif c=='fetch': opened(); fetch(sys.argv[2])
    else: dict(lock=lock,rehearse=rehearse)[c](sys.argv[2])
