"""Reproduce email tables/chart from frozen raw inputs. Run after run.py.
Python 3.10+, pandas and matplotlib. The maturity shares are frozen processed
inputs from the September 2026 audit, not an automated maturity ingestion.
"""
import argparse
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from run import workbook, read_sheet
p=argparse.ArgumentParser()
p.add_argument("--inputs",type=Path,default=Path(__file__).parent/"inputs")
p.add_argument("--out",type=Path,default=Path(__file__).parent/"outputs")
a=p.parse_args()
with workbook(a.inputs/"Anexo RMD_Setembro_26.zip") as z:
    raw=read_sheet(z,"2.9",7,[14,39,40,41])
d=pd.read_csv(a.out/"orange_monthly.csv").set_index("month").sort_index()
v=pd.DataFrame.from_dict(raw,orient="index").rename(columns={14:"stock",39:"accrual",40:"domestic",41:"external"})
d=d.join(v)
assert ((d.accrual-d.domestic-d.external).abs()<.002).all()
d["cash_gfn"]=d.adjusted_service_bn.rolling(12).sum()/d.gdp_bn*100+d.primary_12m_pct
d["accrued"]=d.accrual.rolling(12).sum()/d.gdp_bn*100
shares=pd.read_csv(a.inputs/"opening_maturity_shares.csv").set_index("month")["share"]
d["deferred_scenario"]=d.accrued*(1-shares)
d["cash_plus_scenario"]=d.cash_gfn+d.deferred_scenario
keys=["cash_gfn","accrued","cash_plus_scenario","deferred_scenario"]
d[keys].to_csv(a.out/"historical_three_series.csv")
t=d.loc[["2025-12","2026-09"],keys].copy()
gdp=13667.1; primary=.4; q4=125.391550; accrual=1072.4399046300346
cash=(d.loc["2026-01":"2026-09","adjusted_service_bn"].sum()+q4)/gdp*100+primary
carry=accrual/gdp*100; deferred=carry*(1-.1745805657)
t.loc["2026E"]=[cash,carry,cash+deferred,deferred]
expected=[[11.92,6.91,17.59,5.67],[13.54,7.78,19.87,6.33],[12.94,7.85,19.42,6.48]]
assert (abs(t.values-expected)<.011).all(),t
t.to_csv(a.out/"presentation_table.csv")
b=pd.DataFrame(index=["2025","2026E"])
b["primary_deficit"]=[.43,.4]
b["cash_gfn"]=[t.iloc[0,0],cash]
b["debt_service"]=b.cash_gfn-b.primary_deficit
b["interest_payments_proxy"]=[257.554096/12738.5656*100,b.debt_service.iloc[1]*381.2/1571.8]
b["amortization_residual"]=b.debt_service-b.interest_payments_proxy
b["accrued_memo"]=[t.iloc[0,1],carry]
b.to_csv(a.out/"latam_breakdown.csv")
fig,ax=plt.subplots(figsize=(12,6))
x=pd.to_datetime(d.index+"-01")
for k,c,ls,label in [("cash_gfn","#E57D22","-","Cash GFN"),("accrued","#25813B","-","Accrued carrying cost"),("cash_plus_scenario","#B88643","--","Cash GFN + deferred interest (illustrative)")]:
    ax.plot(x,d[k],color=c,ls=ls,label=label,lw=2)
ax.set_title("Brazil | Financing needs and debt carrying cost")
ax.set_ylabel("% of GDP, rolling 12 months");ax.legend();ax.grid(alpha=.2)
fig.text(.1,.01,"STN / BCB. Dashed line: maturity-share sensitivity; accrued cost includes FX valuation.",fontsize=9)
fig.tight_layout(rect=[0,.04,1,1]);fig.savefig(a.out/"brazil_gfn_three_series.png",dpi=220)
print(t.round(2));print(b.round(2))
