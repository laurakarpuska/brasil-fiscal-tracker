#!/usr/bin/env python3
"""Reconstructed forecast experiment, not historical publication vintages."""
import csv,json,statistics as st,math,argparse,hashlib
from pathlib import Path
from collections import defaultdict
from datetime import date,timedelta
from evaluate_tax_pilot import classify
KEYS=("r_csll","r_iof","r_ipi","r_irpf","r_irpj","r_irrf","r_pis_cofins","r_rgps","r_trade")
def shift(m,n):
 y,k=map(int,m.split("-")); i=y*12+k-1+n
 return f"{i//12:04d}-{i%12+1:02d}"
def end(m): return date.fromisoformat(shift(m,1)+"-01")-timedelta(days=1)
def cut(m,w): return min(date.fromisoformat(m+"-01")+timedelta(days=w-1),end(m))
def total(D,m,k,w): return sum(D.get((m,k,d),0) for d in range(1,w+1))
def baseline(H,m,k):
 recent=[t for t in sorted(H) if t<=shift(m,-2) and shift(t,-12) in H][-3:]
 return H[shift(m,-12)][k]+st.median(H[t][k]-H[shift(t,-12)][k] for t in recent)
def predict(H,D,months,m,w,k,training):
 # H contains only labels through m-2; D contains only dates through origin.
 b=baseline(H,m,k)
 prior=[t for t in months if t<=shift(m,-2) and t in H and H[t][k]>0 and total(D,t,k,31)>0]
 if len(prior)<12 or b<=0: return None
 ratios=[total(D,t,k,31)/H[t][k] for t in prior]
 ratio=st.median(ratios)
 if ratio<=0:return None
 # Align by remaining weekdays (holidays not yet available).
 def remaining(t,d):
  c=cut(t,d);return sum((c+timedelta(days=i)).weekday()<5 for i in range(1,(end(t)-c).days+1))
 rem=remaining(m,w)
 def aligned(t):
  return min(range(0,end(t).day+1),key=lambda d:abs(remaining(t,d)-rem))
 def share(t,align):
  return total(D,t,k,aligned(t) if align else w)/total(D,t,k,31)
 def pooled(align):
  all_s=st.median(share(t,align) for t in prior)
  same=[t for t in prior if t[5:]==m[5:]]
  return (4*all_s+len(same)*st.median(share(t,align) for t in same))/(4+len(same)) if same else all_s
 obs=total(D,m,k,w)/ratio
 s=pooled(False); sa=pooled(True)
 news=obs-b*sa
 # Additive remainder, with regularized correction learned only on prior forecast errors.
 pairs=[(r["news"]/r["M0"],(H[r["month"]][k]-r["M0"])/r["M0"]) for r in training if r["rubric"]==k and r["week"]==w and r["month"] in H and r["M0"]>0]
 beta=sum(x*y for x,y in pairs)/(sum(x*x for x,y in pairs)+0.1) if len(pairs)>=6 else 0
 return dict(month=m,rubric=k,week=w,M0=b,M1=obs+b*(1-s),M2=obs+b*(1-sa),M3=b+beta*news,news=news,beta=beta,observed=obs,train_n=len(prior))
def origin(H,D,months,m,w,training):
 h={t:v for t,v in H.items() if t<=shift(m,-2)}
 d={key:v for key,v in D.items() if key[0]<m or (key[0]==m and key[2]<=cut(m,w).day)}
 available=[t for t in months if t<m]
 past=[r for r in training if r["month"]<=shift(m,-2)]
 return [predict(h,d,available,m,w,k,past) for k in KEYS]
def main():
 p=argparse.ArgumentParser();p.add_argument("--daily",type=Path,nargs="+",required=True);p.add_argument("--rtn",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
 H={r["month"]:{k:float(r[k]) for k in KEYS} for r in csv.DictReader(a.rtn.open())}
 D=defaultdict(float);months=set()
 for f in a.daily:
  local=set()
  for r in csv.DictReader(f.open()):
   m=r["date"][:7]
   if m>"2026-09":continue
   local.add(m);k=classify(r)
   if k in KEYS:D[m,k,int(r["date"][8:])]+=int(r["signed_cents"])/1e8
  if local&months:raise ValueError("overlapping months")
  months|=local
 months=sorted(months); forecasts=[]; checks=0
 for m in months:
  if m<"2024-03" or m not in H:continue
  for w in (7,14,21,28):
   r=origin(H,D,months,m,w,forecasts)
   if any(x is None for x in r):continue
   # Adversarial future perturbation, including target labels and post-cut postings.
   h2={t:({k:v*100+12345 for k,v in vals.items()} if t>shift(m,-2) else vals) for t,vals in H.items()}
   d2={key:(v*100+12345 if key[0]>m or (key[0]==m and key[2]>cut(m,w).day) else v) for key,v in D.items()}
   d2[shift(m,1),KEYS[0],1]=1e12
   assert r==origin(h2,d2,months+[shift(m,1)],m,w,forecasts)
   checks+=1;forecasts.extend(r)
 a.out.mkdir(parents=True,exist_ok=False)
 # Freeze predictions before attaching evaluation labels.
 with (a.out/"forecasts.csv").open("x") as f:
  wr=csv.DictWriter(f,fieldnames=list(forecasts[0]));wr.writeheader();wr.writerows(forecasts)
 groups=defaultdict(list)
 for r in forecasts:groups[r["month"],r["week"]].append(r)
 rows=[]
 for (m,w),rr in sorted(groups.items()):
  if len(rr)!=len(KEYS):raise ValueError("rubric mismatch")
  rows.append(dict(month=m,week=w,actual=sum(H[m][k] for k in KEYS),**{k:sum(r[k] for r in rr) for k in ("M0","M1","M2","M3")}))
 with (a.out/"monthly.csv").open("x") as f:
  wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
 metrics=[]
 for w in (7,14,21,28):
  for k in ("M0","M1","M2","M3"):
   e=[r[k]-r["actual"] for r in rows if r["week"]==w]
   if e:metrics.append(dict(week=w,model=k,n=len(e),mae=st.mean(map(abs,e)),rmse=math.sqrt(st.mean(x*x for x in e)),bias=st.mean(e)))
 (a.out/"audit.json").write_text(json.dumps(dict(status="reconstructed_revised_data_not_realtime",invariance_checks=checks,metrics=metrics,inputs={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in [*a.daily,a.rtn]}),indent=2))
if __name__=="__main__":main()
