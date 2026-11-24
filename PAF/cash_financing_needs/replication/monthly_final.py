import argparse,pathlib,urllib.request
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
p=argparse.ArgumentParser();p.add_argument('--raw',type=pathlib.Path,required=True);p.add_argument('--out',type=pathlib.Path,required=True);p.add_argument('--download',action='store_true');a=p.parse_args()
def sgs(n):
 f=a.raw/f'bcdata.sgs.{n}.csv'
 if a.download:
  a.raw.mkdir(parents=True,exist_ok=True);f.write_bytes(urllib.request.urlopen(f'https://api.bcb.gov.br/dados/serie/bcdata.sgs.{n}/dados?formato=csv',timeout=120).read())
 d=pd.read_csv(f,sep=';',decimal=',');return pd.Series(d.valor.to_numpy(),index=pd.to_datetime(d.data,dayfirst=True))
h=pd.read_csv(a.out/'history.csv',index_col=0,parse_dates=True);d=h[['interest','redemptions']].rolling(12,min_periods=12).sum().dropna();d['gdp_bn']=sgs(4382)/1000;d['primary']=sgs(5793)
assert not d.isna().any().any();assert (d.gdp_bn>0).all()
d['carry']=100*d.interest/d.gdp_bn;d['redemptions_pct']=100*d.redemptions/d.gdp_bn;d['cash_proxy']=d.primary+d.redemptions_pct;d['hybrid']=d.cash_proxy+d.carry;np.testing.assert_allclose(d.hybrid-d.cash_proxy,d.carry)
d.to_csv(a.out/'monthly_metrics.csv');f=pd.read_csv(a.out/'forecast.csv');r=d.loc['2025-12-01'];f.loc[f.year==2025,['gdp','primary','interest_pct','redemptions_pct','cash_proxy','hybrid','hybrid_adjusted_sensitivity']]=[r.gdp_bn,r.primary,r.carry,r.redemptions_pct,r.cash_proxy,r.hybrid,r.hybrid];f.to_csv(a.out/'annual_reconciled.csv',index=False)
ax=d[['hybrid','cash_proxy','carry']].rename(columns={'hybrid':'Hybrid GFN proxy','cash_proxy':'Cash GFN proxy','carry':'Debt carrying cost'}).plot(figsize=(11,5),linewidth=1.8);ax.set_title('Brazil: Financing needs versus debt carrying cost',loc='left');ax.set_ylabel('% of GDP, rolling 12 months');ax.set_xlabel('');ax.grid(axis='y',alpha=.25);ax.spines[['top','right']].set_visible(False);ax.figure.tight_layout();ax.figure.savefig(a.out/'monthly_metrics.png',dpi=200)
