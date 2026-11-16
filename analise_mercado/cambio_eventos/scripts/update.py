"""Download FRED observations, validate, and regenerate the figure."""
from pathlib import Path
from urllib.request import urlopen
from io import BytesIO
import pandas as pd
import subprocess, sys, json
from datetime import datetime, timezone
p=Path(__file__).resolve().parents[1]
url='https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXBZUS,DEXMXUS,DEXSFUS'
raw=urlopen(url,timeout=60).read()
d=pd.read_csv(BytesIO(raw),parse_dates=['observation_date'])
cols=['DEXBZUS','DEXMXUS','DEXSFUS']
assert all(c in d for c in cols)
v=d[cols].apply(pd.to_numeric,errors='coerce')
assert (v.dropna()>0).all().all()
last=d.loc[v.notna().all(axis=1),'observation_date'].max()
old=p/'data/raw/fred_fx.csv'
if old.exists():
 prev=pd.read_csv(old,parse_dates=['observation_date'])
 prevlast=prev.loc[prev[cols].apply(pd.to_numeric,errors='coerce').notna().all(axis=1),'observation_date'].max()
 if last<prevlast: raise ValueError('Download would shorten existing coverage')
old.write_bytes(raw)
(p/'data/raw/update_status.json').write_text(json.dumps({'retrieved_utc':datetime.now(timezone.utc).isoformat(),'latest_common_observation':str(last.date()),'url':url},indent=2))
subprocess.run([sys.executable,str(p/'scripts/plot.py')],check=True)
print('Latest common observation:',last.date())
