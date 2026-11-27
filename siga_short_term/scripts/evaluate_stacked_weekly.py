#!/usr/bin/env python3
import csv, json, math, statistics as st, sys
from pathlib import Path
from datetime import date, timedelta
from collections import defaultdict
root=Path(sys.argv[1])
rows=list(csv.DictReader((root/"rubrics.csv").open()))
def shift(m,n):
 y,k=map(int,m.split("-")); i=y*12+k-1+n
 return f"{i//12:04d}-{i%12+1:02d}"
def weekdays(start,end):
 return sum((start+timedelta(days=i)).weekday()<5 for i in range((end-start).days+1))
out=[]
for r in rows:
 if not r["actual"] or int(r["cut_day"]) not in (7,14,21,28): continue
 m,k,w=r["month"],r["rubric"],r["cut_day"]
 b=float(r["baseline"]); actual=float(r["actual"]); obs=float(r["observed_cgu"]); ratio=float(r["coverage_ratio"])
 start=date.fromisoformat(m+"-01"); end=date.fromisoformat(shift(m,1)+"-01")-timedelta(days=1)
 frac=weekdays(start,date.fromisoformat(r["cut"]))/weekdays(start,end)
 if ratio<=0 or frac<=0: continue
 x=float(r["surprise_cgu"])/(b*ratio)
 train=[]
 for t in rows:
  if t["rubric"]!=k or t["cut_day"]!=w or t["month"]>shift(m,-2) or not t["actual"]: continue
  tb=float(t["baseline"]); tr=float(t["coverage_ratio"])
  if tb>0 and tr>0: train.append((float(t["surprise_cgu"])/(tb*tr),(float(t["actual"])-tb)/tb))
 beta=sum(z*y for z,y in train)/(sum(z*z for z,y in train)+0.1) if len(train)>=6 else 0
 out.append(dict(month=m,rubric=k,cut_day=w,actual=actual,M0=b,M1=obs/(ratio*frac),M2=float(r["forecast"]),M3=b*(1+beta*x),beta=beta,news_train_n=len(train)))
# Balanced panel across all four cuts, aggregate only mapped rubrics, never label total revenue.
groups=defaultdict(list)
for r in out: groups[r["month"],r["rubric"]].append(r)
eligible={k for k,v in groups.items() if len(v)==4 and all(x["news_train_n"]>=6 for x in v)}
out=[r for r in out if (r["month"],r["rubric"]) in eligible]
if not out: raise ValueError("No balanced evaluation sample")
with (root/"comparison.csv").open("x") as f:
 wr=csv.DictWriter(f,fieldnames=list(out[0]));wr.writeheader();wr.writerows(out)
agg=defaultdict(list)
for r in out: agg[r["month"],r["cut_day"]].append(r)
# Require identical rubric coverage across months as well as cuts.
common=set.intersection(*[{r["rubric"] for r in rr} for rr in agg.values()])
if not common: raise ValueError("No common rubric coverage")
monthly=[]
for (m,w),rr in sorted(agg.items()):
 rr=[r for r in rr if r["rubric"] in common]
 monthly.append(dict(month=m,cut_day=w,**{k:sum(r[k] for r in rr) for k in ("actual","M0","M1","M2","M3")}))
with (root/"monthly_comparison.csv").open("x") as f:
 wr=csv.DictWriter(f,fieldnames=list(monthly[0]));wr.writeheader();wr.writerows(monthly)
metrics=[]
for w in ("7","14","21","28"):
 rr=[r for r in monthly if r["cut_day"]==w]
 for k in ("M0","M1","M2","M3"):
  e=[r[k]-r["actual"] for r in rr]
  metrics.append(dict(cut_day=w,model=k,n=len(e),mae=st.mean(map(abs,e)),rmse=math.sqrt(st.mean(x*x for x in e)),bias=st.mean(e)))
(root/"comparison_metrics.json").write_text(json.dumps(dict(status="reconstructed_not_realtime",units="BRL million",common_rubrics=sorted(common),metrics=metrics),indent=2))
print((root/"comparison_metrics.json").read_text())
