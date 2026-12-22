"""Lock tomorrow's forecasts and paper trades before the auctions close, or settle finished days.
live.py lock [DELIVERY-DAY]   needs prices through the day before; refuses after the deadline (10:00 UTC on the day before)
live.py settle               scores every locked day whose real prices are out
Paper only: this program has no way to send an order anywhere."""
import sys,os,json,hashlib,io,zipfile,datetime as D,numpy as np,pandas as pd,requests
URL='https://storage.googleapis.com/emb-prod-bkt-publicdata/public-downloads/price/outputs/european_wholesale_electricity_price_data_hourly.zip'
LIVE=[k for k in 'AT BE BG HR CZ DK EE FI FR DE GR HU IE IT LV LT NL NO PL PT RO RS SK SI ES SE CH'.split()]
def ember():
    r=requests.get(URL,timeout=300); d=pd.read_csv(zipfile.ZipFile(io.BytesIO(r.content)).open('all_countries.csv')); d=d.rename(columns={'Country':'country','Datetime (UTC)':'utc','Price (EUR/MWhe)':'price'}); d['utc']=pd.to_datetime(d['utc']); return d,r.headers['Last-Modified']
def lock(day):
    import panel,gfs,ecmwf,experts; from desk import experts as rd,clean,final,published,frame; from feats import load; import battery as B
    prev=D.date.fromisoformat(day)-D.timedelta(1); dead=D.datetime.combine(prev,D.time(10),D.UTC); now=lambda:D.datetime.now(D.UTC)
    assert now()<dead,'too late: the auction may be closed'; d,mod=ember()
    P=panel.prices(d,pd.date_range(day,day)-pd.Timedelta(days=1)); have=[k for j,k in enumerate(panel.ZN) if np.isfinite(P[0,j]).all()]; print('prices of the day before for',len(have),'countries; file dated',mod); assert set(LIVE)-set(have)<={'IE'},set(LIVE)-set(have)
    gfs.day(prev); ecmwf.day(prev); w=[os.path.exists(f'{x}/{prev:%Y%m%d}.npz') for x in ('wx','ec')]; print('weather GFS, ECMWF',w); assert w[0]
    days=pd.date_range(panel.D0,day); new=pd.date_range(prev-D.timedelta(3),day)
    for f,fn in (('wxfeat',panel.weather),('wxec',panel.weather2)):
        c=dict(np.load(f'data/{f}.npz')); n=len(days); r=fn(new); r=dict(H=r[0],G=r[1]) if isinstance(r,tuple) else dict(H=r)
        for k in c: c[k]=np.concatenate([c[k][:n-len(new)],r[k]])
        np.savez(f'data/{f}.npz',**c)
    pn=f'data/live_{day}.npz'; panel.build(d,day,pn); last=sorted(json.load(open('state.json'))['days'])[-1]; d0=str(D.date.fromisoformat(last)+D.timedelta(1)); od=f'live/run_{day}'; experts.run(pn,d0,day,od)
    for k in ('gbm','lear','learx','pool','dnn'): np.savez(f'all/{k}.npz',O=np.concatenate([np.load(f'all/{k}.npz')['O'],np.load(f'{od}/{k}.npz')['O']]))
    ds=[str(x.date()) for x in pd.date_range('2024-10-01',day)]; json.dump(dict(days=ds),open('state.json','w'))
    E=rd('all'); f=frame(pn,'2024-10-01',len(ds)); E={k:clean(v,f['Pall'],f['i']) for k,v in E.items()}; F=final(E,load(pn),f['i'],first=len(ds)-1)[-1]; pub={k:v[-1] for k,v in published(E).items()}; z=f['zones']; rec=dict(delivery=day,locked_at=now().strftime('%Y-%m-%dT%H:%M:%SZ'),price_file=mod,ecmwf=w[1],code=json.load(open('FROZEN.json'))['files'] if os.path.exists('FROZEN.json') else None,forecast={},trades={},rivals={})
    for j,k in enumerate(z):
        if k not in LIVE or k not in have: continue
        rec['forecast'][k]=[round(float(x),2) for x in F[j]]; rec['trades'][k]=[round(float(x),3) for x in B.schedule(F[j])]; rec['rivals'][k]={q:[round(float(x),2) for x in v[j]] for q,v in pub.items()}   # forecasts only: no downloaded price is ever written to the ledger
    assert now()<dead,'finished too late'; s=json.dumps(rec,sort_keys=True,separators=(',',':')); os.makedirs('ledger',exist_ok=True); assert not os.path.exists(f'ledger/{day}.json'),'already locked'; open(f'ledger/{day}.json','w').write(s)
    h=hashlib.sha256(s.encode()).hexdigest(); prevh=open('ledger/chain.txt').read().split()[-1] if os.path.exists('ledger/chain.txt') else '0'; open('ledger/chain.txt','a').write(f"{day} {rec['locked_at']} {h} {hashlib.sha256((prevh+h).encode()).hexdigest()}\n"); print('locked',day,len(rec['forecast']),'countries',h)
def settle():
    import panel,battery as B; d,mod=ember(); out={}
    for f in sorted(x for x in os.listdir('ledger') if x.endswith('.json') and x[0]=='2'):
        r=json.load(open(f'ledger/{f}')); Q=panel.prices(d,pd.date_range(end=r['delivery'],periods=8)); P=Q[7]; Y=Q[6]; N=Q[0] if pd.Timestamp(r['delivery']).dayofweek in (0,5,6) else Q[6]; o={}
        for k,v in r['forecast'].items():
            j=panel.ZN.index(k); p=P[j]; r['rivals'][k].update(naive=list(N[j]),yesterday=list(Y[j]))   # rebuilt here, never stored
            if not np.isfinite(p).all(): continue
            e=lambda x:float(abs(np.array(x)-p).mean()); o[k]=dict(real=[round(float(x),2) for x in p],err=dict(DESK=e(v),**{q:e(x) for q,x in r['rivals'][k].items()}),pnl=dict(DESK=float(B.settle(np.array(r['trades'][k]),p)),**{q:float(B.settle(B.schedule(x),p)) for q,x in r['rivals'][k].items()}))
        if o: out[r['delivery']]=o
    json.dump(out,open('settled.json','w')); print({k:len(v) for k,v in out.items()}); return out
if __name__=='__main__':
    if sys.argv[1]=='lock': lock(sys.argv[2] if len(sys.argv)>2 else str(D.datetime.now(D.UTC).date()+D.timedelta(1)))
    else: settle()
