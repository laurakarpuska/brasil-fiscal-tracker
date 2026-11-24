#!/usr/bin/env python3
"""Reproduce retrospective closed-month tracker vs RTN, without future calibration."""
import csv,pathlib,statistics as st,json,math,argparse
def read(p):return {r["month"]:r for r in csv.DictReader(p.open())}
def main():
 p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=pathlib.Path);a=p.parse_args()
 root=pathlib.Path(__file__).resolve().parents[1]/"data"
 R=read(root/"rtn/2026-09/rtn_monthly.csv");P=read(root/"rtn/2026-09/rtn_value_paid_monthly.csv");E=read(root/"siga_direct/multiyear_2026-11-23/monthly.csv");V=read(root/"siga_direct/revenue_2026/monthly.csv")
 def rev(m):return float(V[m]["primary_net_brl_inferred"])/1e6
 def exp(m):return float(E[m]["primary_cash_brl"])/1e6
 def val(d,m,k):return float(d[m][k])
 def bridge(ms):
  return st.median(val(R,m,"gross_revenue_brl_mn")-rev(m) for m in ms)-st.median(val(P,m,"primary_expenditure_paid_brl_mn")+val(P,m,"revenue_sharing_paid_brl_mn")-exp(m) for m in ms)-st.median(val(P,m,"revenue_sharing_effective_minus_paid_brl_mn")+val(P,m,"primary_expenditure_effective_minus_paid_brl_mn") for m in ms)
 rows=[];errors=[]
 for m in sorted(set(E)&set(V)):
  if m>"2026-10":continue
  train=sorted(x for x in set(E)&set(V)&set(R)&set(P) if x<m)
  actual=val(R,m,"primary_balance_above_line_brl_mn")/1000 if m in R else None
  raw=(rev(m)-exp(m))/1000
  pred=raw+bridge(train)/1000 if len(train)>=3 else None
  error=pred-actual if pred is not None and actual is not None else None
  if error is not None:errors.append(error)
  rows.append(dict(month=m,actual=actual,tracker=pred,raw=raw,error=error,train_n=len(train),status="revised_retrospective" if actual is not None else "unreleased_nowcast"))
 a.out.mkdir(parents=True,exist_ok=False)
 with (a.out/"tracker.csv").open("x") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 (a.out/"metrics.json").write_text(json.dumps(dict(n=len(errors),mae=st.mean(map(abs,errors)),rmse=math.sqrt(st.mean(e*e for e in errors)),unit="BRL bn",status="revised_not_real_time"),indent=2))
 import matplotlib
 matplotlib.use("Agg")
 import matplotlib.pyplot as plt
 fig,ax=plt.subplots(figsize=(10,5))
 x=list(range(len(rows)))
 for key,label,style in [("actual","Actual (RTN)","-"),("tracker","SIGA tracker","--")]:
  ax.plot(x,[r[key] if r[key] is not None else float("nan") for r in rows],style,marker="o",label=label)
 ax.axhline(0,linewidth=.7);ax.set_xticks(x,[r["month"] for r in rows],rotation=45);ax.set_ylabel("BRL billion");ax.set_title("Brazil: Central government primary balance");ax.legend();fig.text(.1,.01,"Source: SIGA Brasil, STN. Retrospective revised execution; not real-time vintages.",fontsize=9);fig.tight_layout(rect=(0,.05,1,1));fig.savefig(a.out/"tracker.png",dpi=180)
if __name__=="__main__":main()
