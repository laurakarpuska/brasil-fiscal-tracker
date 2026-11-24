"""Build consistent historical metrics from STN monthly history and BCB SGS.
Input history.csv from audited STN extractor. Run with --download or provide
official SGS JSON files in --raw. No interpolation or silent missing values.
"""
import argparse,json,pathlib,urllib.request
import pandas as pd
import numpy as np
def main():
 p=argparse.ArgumentParser();p.add_argument('--raw',type=pathlib.Path,required=True);p.add_argument('--out',type=pathlib.Path,required=True);p.add_argument('--download',action='store_true');a=p.parse_args()
 a.raw.mkdir(parents=True,exist_ok=True)
 def sgs(code):
  f=a.raw/f'sgs_{code}.json'
  if a.download:
   url=f'https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados?formato=json'
   f.write_bytes(urllib.request.urlopen(url,timeout=120).read())
  d=pd.DataFrame(json.loads(f.read_text()));d.index=pd.to_datetime(d.data,dayfirst=True);return pd.to_numeric(d.valor).sort_index()
 h=pd.read_csv(a.out/'history.csv',index_col=0,parse_dates=True)
 d=h[['interest','redemptions']].rolling(12,min_periods=12).sum().dropna()
 d['gdp_bn']=sgs(4382)/1000
 # SGS 5793: primary borrowing requirement, positive deficit; verify metadata before use.
 d['primary']=sgs(5793)
 if d.isna().any().any() or (d.gdp_bn<=0).any(): raise ValueError('Missing or invalid official series')
 d['carry']=100*d.interest/d.gdp_bn;d['redemptions_pct']=100*d.redemptions/d.gdp_bn
 d['cash_proxy']=d.primary+d.redemptions_pct;d['hybrid']=d.cash_proxy+d.carry
 np.testing.assert_allclose(d.hybrid-d.cash_proxy,d.carry)
 d.to_csv(a.out/'monthly_metrics.csv')
 import matplotlib.pyplot as plt
 ax=d[['hybrid','cash_proxy','carry']].rename(columns={'hybrid':'Hybrid GFN proxy','cash_proxy':'Cash GFN proxy','carry':'Debt carrying cost'}).plot(figsize=(11,5))
 ax.set_ylabel('% of GDP, rolling 12 months');ax.set_xlabel('');ax.figure.tight_layout();ax.figure.savefig(a.out/'monthly_metrics.png',dpi=200)
if __name__=='__main__':main()
