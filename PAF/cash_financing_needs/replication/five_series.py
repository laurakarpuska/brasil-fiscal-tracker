import argparse
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def main():
 p=argparse.ArgumentParser();p.add_argument('--inputs',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 h=pd.read_csv(a.inputs/'history.csv',index_col=0,parse_dates=True);d=pd.read_csv(a.inputs/'monthly_metrics.csv',index_col=0,parse_dates=True);m=pd.read_csv(a.inputs/'maturity_backtest.csv',index_col=0,parse_dates=True)
 assert h.index.equals(pd.date_range(h.index.min(),h.index.max(),freq='MS'))
 d['issuance_based']=100*h.issuance.rolling(12).sum()/d.gdp_bn
 m.index=m.index+pd.DateOffset(months=12)
 d['opening_maturity_bn']=m.maturity12;d['maturity_based']=100*d.opening_maturity_bn/d.gdp_bn+d.primary+d.carry
 d['issuance_residual_amortization']=d.issuance_based-d.primary-d.carry
 np.testing.assert_allclose(d.hybrid-d.cash_proxy,d.carry)
 cols=['cash_proxy','carry','hybrid','issuance_based','maturity_based'];assert d[cols].notna().all().all()
 d.to_csv(a.out/'five_series.csv');d[d.index.month==12].to_csv(a.out/'annual.csv')
 labels=['Cash GFN proxy','Debt carrying cost','Hybrid GFN proxy','Issuance-based proxy','Maturity-based proxy'];colors=['#ff7f0e','#2ca02c','#1f77b4','#777777','#9467bd']
 fig,ax=plt.subplots(figsize=(12,6))
 for c,l,color in zip(cols,labels,colors): ax.plot(d.index,d[c],label=l,color=color,lw=1.7,ls='--' if c in ['issuance_based','maturity_based'] else '-')
 ax.set(title='Brazil: Five financing and carrying-cost measures',ylabel='% of GDP, rolling 12 months');ax.legend(ncol=2,frameon=False);ax.grid(axis='y',alpha=.25);ax.spines[['top','right']].set_visible(False);fig.text(.1,.015,'Sources: STN and BCB. Maturity proxy uses opening-date 12-month maturity profile; realized interest and primary balance.',fontsize=9);fig.tight_layout(rect=[0,.045,1,1]);fig.savefig(a.out/'five_series.png',dpi=200)
if __name__=='__main__':main()
