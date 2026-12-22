"""GFS 00Z of the day BEFORE delivery (public by 04:07 UTC on all of 110 days checked on 2026-12-22). Europe box, 0.5 deg.
gfs.py START END : one npz per run date in wx/: arr[var,step,lat,lon] float16, var=T2m,U100,V100,DSWRF(3h mean)."""
import sys,os,datetime as D,numpy as np,requests,eccodes as ec
from concurrent.futures import ThreadPoolExecutor
B='https://noaa-gfs-bdp-pds.s3.amazonaws.com/'; S=[24,27,30,33,36,39,42,45,48]; W=['TMP:2 m above','UGRD:100 m above','VGRD:100 m above','DSWRF:surface']
LA=np.arange(71,34.4,-.5); LO=np.arange(-11,31.1,.5); ii=((90-LA)*2).astype(int); jj=((LO%360)*2).astype(int)
s=requests.Session(); s.mount('https://',requests.adapters.HTTPAdapter(pool_maxsize=64,max_retries=4))
def one(d,st):
    for p in ('00/atmos/','00/'):
        u=f'{B}gfs.{d:%Y%m%d}/{p}gfs.t00z.pgrb2.0p50.f{st:03d}'; r=s.get(u+'.idx',timeout=60)
        if r.ok: break
    else: return None
    L=[l.split(':') for l in r.text.splitlines()]; out=np.full((4,len(ii),len(jj)),np.nan)
    for k,w in enumerate(W):
        h=[i for i,l in enumerate(L) if ':'.join(l[3:5]).startswith(w)]
        if not h: continue
        i=h[0]; nx=[int(l[1]) for l in L if int(l[1])>int(L[i][1])]; e=min(nx)-1 if nx else ''
        g=s.get(u,headers={'Range':f'bytes={L[i][1]}-{e}'},timeout=60).content
        m=ec.codes_new_from_message(g); v=ec.codes_get_values(m).reshape(361,720); ec.codes_release(m); out[k]=v[np.ix_(ii,jj)]
    return out
def ready(d):   # is the last step we need there yet?
    return any(s.head(f'{B}gfs.{d:%Y%m%d}/{p}gfs.t00z.pgrb2.0p50.f{S[-1]:03d}.idx',timeout=30).ok for p in ('00/atmos/','00/'))
def day(d):
    f=f'wx/{d:%Y%m%d}.npz'
    if os.path.exists(f): return
    try:
        a=[one(d,x) for x in S]
        if any(x is None for x in a): return print('missing',d,flush=True)
        a=np.stack(a,1); r=a[3].copy()   # DSWRF: averages restart every 6h -> 3h means
        for q,st in enumerate(S): 
            if st%6==0: r[q]=np.clip(2*a[3][q]-a[3][q-1],0,None) if st>24 else np.nan
        a[3]=r; a[0]-=273.15; np.savez_compressed(f[:-4]+'.tmp.npz',a=a.astype('f2')); os.replace(f[:-4]+'.tmp.npz',f)
    except Exception as e: print('fail',d,repr(e)[:150],flush=True)
if __name__=='__main__':
    a,b=[D.date.fromisoformat(x) for x in sys.argv[1:3]]; ds=[a+D.timedelta(i) for i in range((b-a).days+1)]
    with ThreadPoolExecutor(10) as ex: list(ex.map(day,ds))
    print('done',a,b)
