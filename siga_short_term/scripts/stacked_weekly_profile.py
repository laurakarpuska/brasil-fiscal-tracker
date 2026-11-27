#!/usr/bin/env python3
"""Research pilot: revised CGU daily records, not real-time vintages.
Inputs use existing daily inventory and RTN rubric contracts; BRL million.
"""
import argparse, csv, json, statistics as st, hashlib
from collections import defaultdict
from pathlib import Path
from datetime import date, timedelta
from evaluate_tax_pilot import classify

def shift(m,n):
    y,k=map(int,m.split("-")); i=y*12+k-1+n
    return f"{i//12:04d}-{i%12+1:02d}"

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--daily",type=Path,nargs="+",required=True)
    p.add_argument("--rtn",type=Path,required=True)
    p.add_argument("--as-of",type=date.fromisoformat,required=True)
    p.add_argument("--coverage-through",type=date.fromisoformat,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    if a.coverage_through>a.as_of: raise ValueError("coverage after acquisition")
    H={r["month"]:{k:float(v) for k,v in r.items() if k.startswith("r_") and v} for r in csv.DictReader(a.rtn.open())}
    D=defaultdict(float); seen=set(); months_by_file=set()
    for f in a.daily:
        local=set()
        for r in csv.DictReader(f.open()):
            d=date.fromisoformat(r["date"])
            if d>a.coverage_through: continue
            m=d.isoformat()[:7]; local.add(m)
            k=classify(r)
            if k:
                seen.add((m,k)); D[m,k,d.day]+=int(r["signed_cents"])/1e8
        if local & months_by_file: raise ValueError("overlapping input months")
        months_by_file |= local
    def cum(m,k,w): return sum(D[m,k,d] for d in range(1,w+1))
    def baseline(m,k):
        recent=[t for t in sorted(H) if t<=shift(m,-2) and k in H[t] and k in H.get(shift(t,-12),{})][-3:]
        if not recent or k not in H.get(shift(m,-12),{}): return None
        return H[shift(m,-12)][k]+st.median(H[t][k]-H[shift(t,-12)][k] for t in recent)
    rows=[]
    for m in sorted(months_by_file):
        for k in sorted({k for t,k in seen if t==m}):
            b=baseline(m,k)
            if b is None or b<=0: continue
            prior=[t for t in sorted(months_by_file) if t<=shift(m,-2) and (t,k) in seen and k in H.get(t,{}) and H[t][k]>0 and cum(t,k,31)>0]
            same=[t for t in prior if t[5:]==m[5:]]
            for w in (7,14,21,28,31):
                end=date.fromisoformat(shift(m,1)+"-01")-timedelta(days=1)
                cut=min(date.fromisoformat(m+"-01")+timedelta(days=w-1),end)
                if cut>a.coverage_through or (w==31 and end.day<=28): continue
                if len(prior)<6: continue
                # Pool same calendar month with all-month fallback, shrink sparse seasonal cells.
                def profile(t): return cum(t,k,cut.day)/cum(t,k,31)
                pooled=st.median(map(profile,prior))
                weight=len(same)/(len(same)+4)
                share=(1-weight)*pooled+weight*st.median(map(profile,same)) if same else pooled
                # Estimate CGU-to-RTN coverage separately; never assume equality.
                ratio=st.median(cum(t,k,31)/H[t][k] for t in prior)
                obs=cum(m,k,cut.day)
                expected=b*ratio*share
                pred=obs/(ratio*share) if ratio>0 and share>=0.10 else b
                rows.append(dict(month=m,rubric=k,cut=cut.isoformat(),cut_day=w,baseline=b,observed_cgu=obs,expected_cgu=expected,surprise_cgu=obs-expected,profile_share=share,coverage_ratio=ratio,forecast=pred,actual=H.get(m,{}).get(k),train_n=len(prior),same_month_n=len(same)))
    if not rows: raise ValueError("no eligible forecasts")
    a.out.mkdir(parents=True,exist_ok=False)
    with (a.out/"rubrics.csv").open("x") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    metrics=[]
    for w in (7,14,21,28,31):
        rr=[r for r in rows if r["cut_day"]==w and r["actual"] is not None]
        if rr: metrics.append(dict(cut_day=w,n=len(rr),mae=st.mean(abs(r["forecast"]-r["actual"]) for r in rr),baseline_mae=st.mean(abs(r["baseline"]-r["actual"]) for r in rr)))
    (a.out/"manifest.json").write_text(json.dumps(dict(as_of=str(a.as_of),coverage_through=str(a.coverage_through),status="retrospective_revised_data_pilot",inputs={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in [*a.daily,a.rtn]},metrics=metrics),indent=2))
if __name__=="__main__": main()
