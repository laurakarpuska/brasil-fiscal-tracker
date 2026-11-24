#!/usr/bin/env python3
"""Weekly revenue surprise regression, expanding training, revised launch dates."""
import csv, pathlib, argparse, statistics as st, json, math
from collections import defaultdict
from evaluate_tax_pilot import classify
def shift(m,n):
 y,k=map(int,m.split("-"));i=y*12+k-1+n;return f"{i//12:04d}-{i%12+1:02d}"
def main():
 p=argparse.ArgumentParser();p.add_argument("--out",type=pathlib.Path,required=True);a=p.parse_args()
 root=pathlib.Path(__file__).resolve().parents[1]/"data"
 H={r["month"]:{k:float(v) for k,v in r.items() if k!="month"} for r in csv.DictReader((root/"source_acquisition/2026-11-24/revenue_rtn_14_rubrics.csv").open())}
 cuts=[7,14,21,28];C=defaultdict(float);observed=set()
 for r in csv.DictReader((root/"revenue_inventory/2026-11-24/daily.csv").open()):
  k=classify(r);m=r["date"][:7];d=int(r["date"][8:])
  if k:
   observed.add((m,k))
   for w in cuts:
    if d<=w:C[m,k,w]+=int(r["signed_cents"])/1e8
 keys=[k for k in H["2026-01"] if k.startswith("r_")]
 months=[m for m in sorted(H) if m.startswith("2026")]
 def baseline(m,k):
  recent=[x for x in sorted(H) if x<=shift(m,-2)][-3:]
  return H[shift(m,-12)][k]+st.median(H[x][k]-H[shift(x,-12)][k] for x in recent)
 def features(m,k,w):
  prior=[x for x in months if x<=shift(m,-2) and (x,k) in observed and baseline(x,k)>0]
  b=baseline(m,k)
  if len(prior)<3 or (m,k) not in observed or b<=0:return None
  share=st.median(C[x,k,w]/baseline(x,k) for x in prior)
  return C[m,k,w]/b-share
 rows=[]
 for m in months+["2026-11"]:
  for w in cuts:
   if m=="2026-11" and w>19:continue
   for k in keys:
    b=baseline(m,k);x=features(m,k,w);pairs=[]
    for t in months:
     if t>shift(m,-2):continue
     z=features(t,k,w);bt=baseline(t,k)
     if z is not None and bt>0:pairs.append((z,(H[t][k]-bt)/bt))
    # Fixed ridge penalty on normalized surprise, shrink toward no update.
    beta=sum(z*y for z,y in pairs)/(sum(z*z for z,y in pairs)+0.1) if len(pairs)>=3 and x is not None else 0
    pred=b*(1+beta*x) if x is not None else b
    rows.append(dict(month=m,cut_day=w,rubric=k,baseline=b,forecast=pred,actual=H[m][k] if m in H else None,beta=beta,train_n=len(pairs),status="ridge_pilot" if len(pairs)>=3 and x is not None else "seasonal_only"))
 a.out.mkdir(parents=True,exist_ok=False)
 def write(name,rs):
  with (a.out/name).open("x") as f:
   wr=csv.DictWriter(f,fieldnames=list(rs[0]));wr.writeheader();wr.writerows(rs)
 write("rubrics.csv",rows)
 agg=[]
 for m in months+["2026-11"]:
  for w in cuts:
   rr=[r for r in rows if r["month"]==m and r["cut_day"]==w]
   if rr:agg.append(dict(month=m,cut_day=w,baseline=sum(r["baseline"] for r in rr),forecast=sum(r["forecast"] for r in rr),actual=sum(r["actual"] for r in rr) if m in H else None,active_rubrics=sum(r["status"]=="ridge_pilot" for r in rr)))
 write("weekly_revenue.csv",agg)
 metrics=[]
 for w in cuts:
  rr=[r for r in agg if r["cut_day"]==w and r["actual"] is not None and r["active_rubrics"]>0]
  metrics.append(dict(cut_day=w,n=len(rr),mae=st.mean(abs(r["forecast"]-r["actual"]) for r in rr) if rr else None,benchmark_mae=st.mean(abs(r["baseline"]-r["actual"]) for r in rr) if rr else None))
 (a.out/"metrics.json").write_text(json.dumps(metrics,indent=2))
if __name__=="__main__":main()
