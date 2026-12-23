"""Day-ahead prices per price zone from the ENTSO-E Transparency Platform (document type A44), averaged to hours. Paper use only.

entsoe.py probe              one small question about June 2025: does the key work, and in which form?
entsoe.py load FIRST LAST    prices of delivery days FIRST..LAST (Brussels days) into data/prices/, what is there already is kept
entsoe.py report FIRST LAST  what the stored files hold: first day, gaps, odd replies. No price is printed.

The key. ENTSO-E's guide names two ways: the HTTP header SECURITY_TOKEN, or the address parameter securityToken. Here:
  ENTSOE_TOKEN set      the header is used, so the key is in no address; if the server refuses that once, the parameter
  ENTSOE_TOKEN not set  nothing is sent: a network proxy must add the header SECURITY_TOKEN (value: the key alone, no word before it)
The key is cut out of every message this file prints or raises.

The licence. Prices belong to the power exchanges and are not on ENTSO-E's free re-use list: use them, name the source, never publish
them. So nothing here may be committed, put on a page or kept in a GitHub cache.

Seen in the first real replies (2026-12-23): about 30 seconds a request whatever its size, and now and then a gateway error 599, hence several side by side;
Bulgaria in leva until 21 January 2022 (converted at the legal rate); Romania in lei until 17 June 2021 (left out: that rate floats); no Irish prices for the
autumn clock change of 2021, 2022 and 2023 (left empty); a second auction for DE and AT on every day, always with position 2.

Prices from SEAL on are refused unless the caller passes sealed=True: only the sealed test and the live desk do."""
import os,sys,re,io,time,json,threading,zipfile,random,datetime as D,xml.etree.ElementTree as ET,numpy as np
from concurrent.futures import ThreadPoolExecutor
from zones import ZONES,CET
URL='https://web-api.tp.entsoe.eu/api'; _u=os.environ.get('ENTSOE_FAKE',''); URL=_u if _u.startswith('http://127.0.0.1:') else URL; FAKE=URL==_u   # a rehearsal server on this machine, nowhere else
SEAL=D.date(2025,12,21)   # first sealed delivery day
QUARTERS=D.datetime(2025,9,30,22,tzinfo=D.UTC)                    # from delivery day 1 October 2025 the common auction sells quarter-hours
PER_MIN=int(os.environ.get('ENTSOE_PER_MIN',240))                 # the limit is 400 a minute per key; past it the key is shut out for minutes
WIDE,MOST=(int(x) for x in os.environ.get('ENTSOE_WIDE','4 16').split())                                                    # requests side by side: at the start, and at most
PEG={'BGN':1.95583}   # Bulgaria's prices were in leva until January 2022. The lev was tied to the euro by law at this rate, so the conversion is exact; no other currency is converted
UTC=D.UTC; H=D.timedelta(hours=1)
class EntsoeError(Exception): pass
class KeyRefused(EntsoeError): pass
class BadReply(EntsoeError): pass          # not what the API sends: try again
class TooMuch(EntsoeError): pass           # more than one reply may hold: ask for less
class Sealed(EntsoeError): pass
def token(): return (os.environ.get('ENTSOE_TOKEN') or '').strip()
def hide(text):
    text=re.sub(r'(?i)(security_?token[\'"]?\s*[=:]\s*[\'"]?)[^&\s\'"<>,)}]+',r'\1<hidden>',str(text)); k=token()
    return text.replace(k,'<hidden>') if k else text

# ---- reading a reply -------------------------------------------------------------------------------------------------
def _t(s): return D.datetime.fromisoformat(s.strip().replace('Z','+00:00')).astimezone(UTC)
def _res(s):
    m=re.fullmatch(r'PT(?:(\d+)H)?(?:(\d+)M)?',s.strip()); n=(int(m[1] or 0)*60+int(m[2] or 0)) if m else 0
    if not n or 60%n: raise BadReply(f'unknown time step {s!r}')
    return n
def parse(content):
    """The series in one reply (XML, or a zip of XML files). [] when ENTSO-E says it has no data.
    One series: dict(zone EIC, seq, contract, currency, unit, step minutes, points {UTC start: price})."""
    if isinstance(content,str): content=content.encode()
    if content[:2]==b'PK':
        with zipfile.ZipFile(io.BytesIO(content)) as z: return [s for n in sorted(z.namelist()) for s in parse(z.read(n))]
    try: root=ET.fromstring(content)
    except ET.ParseError as e: raise BadReply(f'not XML, or cut short: {e}') from None
    for x in root.iter(): x.tag=x.tag.rsplit('}',1)[-1]
    if root.tag=='Acknowledgement_MarketDocument':
        why=' '.join((r.findtext('text') or '').strip() for r in root.iter('Reason'))
        if 'no matching data' in why.lower(): return []
        if 'exceeds' in why.lower() and 'limit' in why.lower(): raise TooMuch(hide(why))
        raise BadReply('ENTSO-E answered: '+hide(why)[:300])
    if root.tag!='Publication_MarketDocument': raise BadReply(f'unexpected document {root.tag}')
    out=[]
    for ts in root.findall('TimeSeries'):
        g=lambda k:(ts.findtext(k) or '').strip()
        s=dict(zone=g('in_Domain.mRID'),seq=int(g('classificationSequence_AttributeInstanceComponent.position') or 0),contract=g('contract_MarketAgreement.type'),currency=g('currency_Unit.name'),unit=g('price_Measure_Unit.name'),curve=g('curveType') or 'A01')
        for p in ts.findall('Period'):
            a,b=_t(p.findtext('timeInterval/start')),_t(p.findtext('timeInterval/end')); n=_res(p.findtext('resolution')); step=D.timedelta(minutes=n); N=round((b-a)/step)
            if N<1 or a+N*step!=b: raise BadReply(f'the period {a} to {b} does not fit steps of {n} minutes')
            v={}
            for q in p.findall('Point'):
                k=int(q.findtext('position')); x=(q.findtext('price.amount') or '').strip()
                if not 1<=k<=N: raise BadReply(f'position {k} in a period of {N}')
                x=float(x) if x else float('nan'); 
                if k in v and v[k]!=x: raise BadReply(f'position {k} twice with two prices')
                v[k]=x
            if s['curve']=='A03':   # "variable sized blocks": a position that is left out repeats the one before
                last=float('nan')
                for k in range(1,N+1): last=v.setdefault(k,last)
            out.append(dict(s,step=n,start=a,points={a+(k-1)*step:x for k,x in v.items() if x==x}))
    return out
def hourly(series,eic,note=None):
    """{UTC hour: price}. One auction per hour: position 1, or the series without a position; never the exchange's own second auction (Austria and
    Germany have one). Euro per MWh, or leva at their fixed rate. An hour needs all its parts. If the same hour is there in two steps, the one the common auction sells is used:
    hours before 1 October 2025, the shortest step after. A later series replaces an earlier one with the same step."""
    note={} if note is None else note; best={}
    def say(k): note[k]=note.get(k,0)+1
    for s in series:
        if s['zone']!=eic: say('other zone'); continue
        if s['contract'] not in ('','A01'): say('not day-ahead'); continue
        if s['seq']>1: say(f"auction {s['seq']} left out"); continue
        per=1. if s['currency']=='EUR' else PEG.get(s['currency'])
        if per is None or s['unit'] not in ('MWH',''): say(f"{s['currency']} per {s['unit']} left out"); continue
        if per!=1: say(f"{s['currency']} turned into euro")
        hrs={}
        for t,x in s['points'].items(): hrs.setdefault(t.replace(minute=0),{})[t.minute]=x
        for h,parts in hrs.items():
            if len(parts)!=60//s['step']: say('hours with parts missing'); continue
            rank=(s['seq']==1,(-s['step'] if h>=QUARTERS else s['step'])); x=sum(parts.values())/len(parts)/per; old=best.get(h)
            if old and rank==old[0] and abs(old[1]-x)>.005: say('hours sent twice with two prices')
            if old is None or rank>=old[0]: best[h]=(rank,x,s['step'])
    return {h:v[1] for h,v in best.items()}

# ---- asking ----------------------------------------------------------------------------------------------------------
class Client:
    def __init__(self,session=None,sleep=time.sleep,clock=time.monotonic,until=None,per_min=PER_MIN,tries=8):
        import requests; self.rq=requests; self.s=session or requests.Session(); self.sleep,self.clock,self.until=sleep,clock,until; self.gap=60/per_min; self.next=0.; self.pause=0.; self.lock=threading.Lock(); self.tries=tries; self.mode='header' if token() else 'proxy'; self.asked=0
        self.gate=threading.Condition(); self.open=0; self.wide=WIDE; self.raising=True; self.batch=[]; self.trouble=0; self.base=None; self.steps=[]
        if session is None: self.s.mount('https://',requests.adapters.HTTPAdapter(pool_maxsize=MOST))
    def _wait(self,s):
        if self.until is not None and self.clock()+s>self.until: raise EntsoeError('no time left')
        if s>0: self.sleep(s)
    def _turn(self):   # one request per gap, for all threads together; a pause after "too many requests" holds them all
        with self.lock: now=self.clock(); t=max(now,self.next,self.pause); self.next=t+self.gap; self.asked+=1
        self._wait(t-now)
    def _enter(self):
        with self.gate:
            while self.open>=self.wide: self.gate.wait()
            self.open+=1
    def _leave(self,seconds,trouble,refused):
        """How many requests may run side by side. After each batch of good replies: two more while they come as fast as the first batch did; if they slow down by
        a third, or more than a tenth of a batch fails, two fewer and never up again. "Too many requests": back to the start at once, and never up again."""
        with self.gate:
            self.open-=1; self.trouble+=trouble
            if refused: self.wide,self.raising,self.batch,self.trouble=WIDE,False,[],0
            elif not trouble: self.batch.append(seconds)
            if len(self.batch)>=max(8,self.wide):
                m=sorted(self.batch)[len(self.batch)//2]; self.base=self.base or m; slow=m>self.base*4/3 or self.trouble>len(self.batch)/10; self.steps.append((self.wide,round(m,1)))
                if slow: self.wide,self.raising=max(WIDE,self.wide-2),False
                elif self.raising: self.wide=min(MOST,self.wide+2)
                self.batch,self.trouble=[],0
            self.gate.notify_all()
    def ask(self,params):
        """The body of one good reply. Tries again on a lost connection, a server error, a cut reply and "too many requests"."""
        why=''
        for n in range(self.tries):
            self._turn(); mode=self.mode; p=dict(params); h={'User-Agent':'paper-power-desk','Accept':'application/xml'}
            if mode=='header': h['SECURITY_TOKEN']=token()
            elif mode=='param': p['securityToken']=token()
            wait=min(2**(n+1),60)*(.8+.4*random.random())
            self._enter(); t=self.clock(); code=0
            try: r=self.s.get(URL,params=p,headers=h,timeout=(20,120),allow_redirects=False); code=r.status_code   # a redirect would carry the key elsewhere
            except self.rq.RequestException as e: why=f'no connection ({type(e).__name__})'
            finally: self._leave(self.clock()-t,code not in (200,400,401,403,429),code==429)
            if not code: self._wait(wait); continue
            if code in (401,403):
                if mode=='header' and self.mode=='header': self.mode='param'; continue   # one other way, once
                if mode!=self.mode: continue                                             # another thread has just switched
                raise KeyRefused(f'ENTSO-E or the proxy refused the request ({code}), key sent as {mode}: '+hide(re.sub(r'<[^>]+>|\s+',' ',r.text))[:200])
            if code==429:
                try: wait=float(r.headers.get('Retry-After') or 0)
                except ValueError: wait=0
                wait=max(wait,60.*(n+1)); self.pause=self.clock()+wait; why='too many requests'; self._wait(0); continue
            if code in (200,400):
                try: return parse(r.content)
                except BadReply as e: why=str(e)
                if code==400 and 'answered' in why: raise EntsoeError(why)
            else: why=f'HTTP {code}'
            self._wait(wait)
        raise EntsoeError(f'gave up after {self.tries} tries: {why}')
    def series(self,eic,a,b,page=100):
        """Every series of one zone for UTC [a,b). A reply holds at most 100, so ask on while pages come back full. Halves the stretch if it is too long."""
        out=[]; f=lambda t:t.astimezone(UTC).strftime('%Y%m%d%H%M')
        try:
            for off in range(0,4801,page):
                r=self.ask({'documentType':'A44','contract_MarketAgreement.type':'A01','in_Domain':eic,'out_Domain':eic,'periodStart':f(a),'periodEnd':f(b),'offset':off}); out+=r
                if len(r)<page: return out
            raise TooMuch('more than 4900 series')
        except TooMuch:
            if b-a<=D.timedelta(days=1): raise
            m=a+D.timedelta(days=(b-a).days//2); return self.series(eic,a,m)+self.series(eic,m,b)

# ---- storing: one small file per zone and half-year ------------------------------------------------------------------
DIR='data/prices'
day0=lambda d:D.datetime.combine(d,D.time(),CET).astimezone(UTC)   # a delivery day starts at midnight in Brussels
def chunks(a,b):
    while a<=b:
        e=min(D.date(a.year,6,30) if a.month<7 else D.date(a.year,12,31),b); yield a,e; a=e+D.timedelta(1)
def get(cl,zone,a,b,sealed=False):
    """Hourly prices of delivery days a..b as {UTC hour: price}, plus a dict of oddities. Anything outside a..b in the reply is dropped unseen."""
    if b>=SEAL and not sealed: raise Sealed(f'{b} is in or after the sealed year')
    note={}; lo,hi=day0(a),day0(b+D.timedelta(1)); h=hourly(cl.series(ZONES[zone][0],lo,hi),ZONES[zone][0],note)
    return {t:x for t,x in h.items() if lo<=t<hi},note
def load(first,last,zones=None,sealed=False,client=None,where=None,fresh=0):
    """Fetch what is not stored yet. A file whose last days are still open is fetched again, and so are the files of the last `fresh` days. Returns the notes."""
    where=where or DIR; os.makedirs(where,exist_ok=True); cl=client or Client(); todo=[]; notes={}
    for z in zones or ZONES:
        for a,b in chunks(first,last):
            f=f'{where}/{z}_{a}_{b}.npz'
            if not os.path.exists(f) or (last-b).days<fresh: todo.append((z,a,b,f))
    def one(q):
        z,a,b,f=q; h,note=get(cl,z,a,b,sealed); t=sorted(h); np.savez(f+'.tmp.npz',hour=np.array([int(x.timestamp())//3600 for x in t],'i8'),price=np.array([h[x] for x in t],'f8')); os.replace(f+'.tmp.npz',f)
        want=round((day0(b+D.timedelta(1))-day0(a))/H); note.update(hours=len(t),missing=want-len(t)); json.dump(note,open(f[:-4]+'.json','w')); return f'{z} {a} {b}',note
    with ThreadPoolExecutor(MOST) as ex:
        for k,n in ex.map(one,todo): notes[k]=n
    print(f'ENTSO-E: {len(todo)} files fetched with {cl.asked} requests, key sent as {cl.mode}, side by side and seconds each: {cl.steps[:1]+cl.steps[-1:]}',flush=True); return notes
def table(first,last,zones=None,where=None,sealed=False):
    """Stored prices as one array [day, zone, 24] of Brussels days first..last, and which hours are real. The clock change: the missing hour in spring stays empty,
    the doubled hour in autumn is the mean of the two."""
    if last>=SEAL and not sealed: raise Sealed(f'{last} is in or after the sealed year')
    where=where or DIR; zones=list(zones or ZONES); n=(last-first).days+1; S=np.zeros((n,len(zones),24)); C=np.zeros_like(S,int); a,b=int(day0(first).timestamp())//3600,int(day0(last+D.timedelta(1)).timestamp())//3600
    di=np.full(b-a,-1); hi=np.zeros(b-a,int)
    for k in range(b-a): t=D.datetime.fromtimestamp((a+k)*3600,CET); di[k]=(t.date()-first).days; hi[k]=t.hour
    seen={}
    for f in sorted(os.listdir(where)):
        m=re.fullmatch(r'(.+)_(\d{4}-\d\d-\d\d)_(\d{4}-\d\d-\d\d)\.npz',f)
        if not m or m[1] not in zones or m[3]<str(first) or m[2]>str(last): continue
        q=np.load(f'{where}/{f}'); j=zones.index(m[1]); d=seen.setdefault(j,{})
        for t,x in zip(q['hour'],q['price']):
            if a<=t<b: d[int(t)]=x                        # two files may share days: the later file wins
    for j,d in seen.items():
        for t,x in d.items(): S[di[t-a],j,hi[t-a]]+=x; C[di[t-a],j,hi[t-a]]+=1
    return np.where(C>0,S/np.maximum(C,1),np.nan),C>0
def report(first,last,where=None,sealed=False):
    """Per zone: first day with prices, days with gaps, oddities. Never a price."""
    P,R=table(first,last,where=where,sealed=sealed); R={}; days=[first+D.timedelta(i) for i in range(len(P))]; ok=np.isfinite(P)
    spring=np.array([(day0(d+D.timedelta(1))-day0(d))<24*H for d in days])
    for j,z in enumerate(ZONES):
        full=ok[:,j].sum(1)>=np.where(spring,23,24); have=np.where(ok[:,j].any(1))[0]; k=have[0] if len(have) else None; bad=[str(days[i]) for i in range(k,len(days)) if not full[i]] if k is not None else []; notes={}
        for f in os.listdir(where or DIR):
            if f.startswith(z+'_') and f.endswith('.json'):
                for a,b in json.load(open(f'{where or DIR}/{f}')).items():
                    if a not in ('hours','missing'): notes[a]=notes.get(a,0)+b
        R[z]=dict(first=str(days[k]) if k is not None else None,days=int(full.sum()),gaps=len(bad),last_gaps=bad[-3:],notes=notes)
        print(f"{z:6s} from {R[z]['first']}  complete days {R[z]['days']:5d}  with gaps {len(bad):4d} {bad[-3:] if bad else ''} {notes or ''}")
    return R
def probe():
    cl=Client(tries=2)
    try: h,n=get(cl,'DE',D.date(2025,6,3),D.date(2025,6,3))
    except EntsoeError as e: print('does not work yet:',hide(e)); return False
    print(f'works: key sent as {cl.mode}, {len(h)} of 24 hours for one day of June 2025, notes {n}'); return len(h)==24
if __name__=='__main__':
    try:
        if sys.argv[1]=='probe': sys.exit(not probe())
        a,b=(D.date.fromisoformat(x) for x in sys.argv[2:4])
        if sys.argv[1]=='load': load(a,b)
        report(a,b)
    except EntsoeError as e: sys.exit('stopped: '+hide(e))
