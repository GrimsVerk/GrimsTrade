"""ECMWF open data, 00Z HRES of D-1 (public at 07:34 UTC on 109 of 110 days checked on 2026-12-22; once at 11:18). Same grid as gfs.py.
ec/DATE.npz: a[var,step,lat,lon] float16, var = T2m, wind speed 10m, wind speed 100m (nan before late 2024), SSRD 3h mean W/m2 (nan before late 2024)."""
import sys,os,json,datetime as D,numpy as np,requests,eccodes as ec
from concurrent.futures import ThreadPoolExecutor
from scipy.interpolate import RegularGridInterpolator as RG
B='https://ecmwf-forecasts.s3.eu-central-1.amazonaws.com/'; S=[24,27,30,33,36,39,42,45,48]; LA=np.arange(71,34.4,-.5); LO=np.arange(-11,31.1,.5); gg=np.stack(np.meshgrid(LA,LO,indexing='ij'),-1)
from urllib3.util.retry import Retry
s=requests.Session(); s.mount('https://',requests.adapters.HTTPAdapter(pool_maxsize=64,max_retries=Retry(total=9,backoff_factor=.4,backoff_jitter=.5,status_forcelist=[429,500,502,503,504],raise_on_status=False))); V=['2t','10u','10v','100u','100v','ssrd']
def one(d,st):
    for p in ('ifs/0p25','0p25','0p4-beta'):
        u=f'{B}{d:%Y%m%d}/00z/{p}/oper/{d:%Y%m%d}000000-{st}h-oper-fc'; r=s.get(u+'.index',timeout=60)
        if r.ok: break
        assert r.status_code==404,r.status_code
    else: return None
    L=[json.loads(l) for l in r.text.splitlines()]; out=np.full((6,len(LA),len(LO)),np.nan)
    for q in L:
        if q.get('levtype')=='sfc' and q['param'] in V:
            o,n=q['_offset'],q['_length']; g=s.get(u+'.grib2',headers={'Range':f'bytes={o}-{o+n-1}'},timeout=60); assert g.status_code==206,g.status_code; g=g.content; m=ec.codes_new_from_message(g)
            nj,ni=ec.codes_get(m,'Nj'),ec.codes_get(m,'Ni'); l0=ec.codes_get(m,'longitudeOfFirstGridPointInDegrees'); v=ec.codes_get_values(m).reshape(nj,ni); ec.codes_release(m)
            la=np.linspace(90,-90,nj); lo=l0+np.arange(ni)*360/ni; lo=np.where(lo>=180,lo-360,lo); k=np.argsort(lo); lo=lo[k]; v=v[:,k]; a=(la<=72)&(la>=33); b=(lo>=-13)&(lo<=33)
            out[V.index(q['param'])]=RG((la[a][::-1],lo[b]),v[np.ix_(a,b)][::-1])(gg)
    return out
def ready(d):   # is the last step we need there yet?
    return s.head(f'{B}{d:%Y%m%d}/00z/ifs/0p25/oper/{d:%Y%m%d}000000-{S[-1]}h-oper-fc.index',timeout=30).ok
def day(d):
    f=f'ec/{d:%Y%m%d}.npz'
    if os.path.exists(f): return
    try:
        a=[one(d,x) for x in S]
        if any(x is None for x in a): return print('missing',d,flush=True)
        a=np.stack(a,1); r=np.full(a[5].shape,np.nan); r[1:]=np.diff(a[5],axis=0)/10800
        o=np.stack([a[0]-273.15,np.hypot(a[1],a[2]),np.hypot(a[3],a[4]),r]); np.savez_compressed(f[:-4]+'.tmp.npz',a=o.astype('f2')); os.replace(f[:-4]+'.tmp.npz',f)
    except Exception as e: print('fail',d,repr(e)[:150],flush=True)
if __name__=='__main__':
    a,b=[D.date.fromisoformat(x) for x in sys.argv[1:3]]; ds=[a+D.timedelta(i) for i in range((b-a).days+1)]
    with ThreadPoolExecutor(int(os.environ.get('TH',5))) as ex: list(ex.map(day,ds))
    print('done',a,b)
