"""Cut Ember's file at the seal. Writes only delivery days up to SEAL to data/dev.parquet, prints only dates and counts."""
import pandas as pd, zipfile
SEAL='2025-12-20'   # last delivery day builders may see; the 365 days after it are the sealed year
z=zipfile.ZipFile('data/ember.zip'); d=pd.read_csv(z.open('all_countries.csv'))
print(list(d.columns)); tcol=[c for c in d.columns if 'Local' in c or 'local' in c][0]; ucol=[c for c in d.columns if 'UTC' in c][0]; p=[c for c in d.columns if 'Price' in c][0]
d['loc']=pd.to_datetime(d[tcol]); d['utc']=pd.to_datetime(d[ucol])
g=d.groupby('Country'); print(pd.DataFrame(dict(first=g['utc'].min(),last=g['utc'].max(),lastloc=g['loc'].max(),n=g.size(),nan=g[p].apply(lambda s:s.isna().sum()))).to_string())
x=d[d['utc']+pd.Timedelta(hours=1)<pd.Timestamp(SEAL)+pd.Timedelta(days=1)]
o=x[['Country','ISO3 Code','utc','loc',p]].rename(columns={'ISO3 Code':'iso',p:'price','Country':'country'}); 
try: o.to_parquet('data/dev.parquet')
except Exception as e: print(e); o.to_pickle('data/dev.pkl')
print(o.utc.max(),len(o))
