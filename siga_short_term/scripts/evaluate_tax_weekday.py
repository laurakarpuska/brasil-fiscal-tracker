#!/usr/bin/env python3
"""Retrospective tax-level pilot. No claim of real-time vintages."""
import argparse,csv,json,pathlib,statistics as st,math,datetime as dt,calendar
from collections import defaultdict
def classify(row):
    if row["category"]!="Receitas Correntes": return None
    d=row["detail"]
    if row["species"]=="Impostos":
        for prefix,k in [("IRPJ-","r_irpj"),("IRPF-","r_irpf"),("IRRF-","r_irrf"),("IPI-","r_ipi"),("IOF-","r_iof"),("IMPOSTO SOBRE A IMPORTACAO-","r_trade")]:
            if d.startswith(prefix):return k
    if row["species"]=="Contribuições sociais":
        if d.startswith("CSLL-"):return "r_csll"
        if d.startswith(("COFINS ","CONT.PIS/PASEP-","CONTR.PIS/PASEP-","CONTRIB.PIS/PASEP-","CONTRIBUICAO PIS/PASEP-")):return "r_pis_cofins"
        if d.startswith(("CONT.PREV.EMPREG","CONT.PREVID.EMPREGADOR","CONT.PREVIDENCIARIA SEGURADO","CONTR.PREV.EMPREGADOR","CONTRIB.PREVIDENCIARIA DO SEGURADO","CONTRIBUICOES P/O RGPS-")):return "r_rgps"
    return None
def run(daily,ref,out,target,cut):
    out.mkdir(parents=True,exist_ok=False)
    hist={r["month"]:{k:float(v) for k,v in r.items() if k!="month"} for r in csv.DictReader(ref.open())}
    # Weekdays only: deliberately not a statutory holiday calendar.
    def remaining(m,d):
        y,mo=map(int,m.split("-"))
        return sum(dt.date(y,mo,i).weekday()<5 for i in range(d+1,calendar.monthrange(y,mo)[1]+1))
    target_remaining=remaining(target,cut)
    def aligned(m):
        y,mo=map(int,m.split("-"))
        return max([d for d in range(1,calendar.monthrange(y,mo)[1]+1) if remaining(m,d)>=target_remaining],default=0)
    totals=defaultdict(int); full=defaultdict(int); mapping={}; unmatched=0; signed=0
    for row in csv.DictReader(daily.open()):
        k=classify(row); key=tuple(row[x] for x in ("category","origin","species","detail"));mapping[key]=k
        v=int(row["signed_cents"]);signed+=v
        if k is None:unmatched+=v;continue
        m=row["date"][:7];full[m,k]+=v
        if int(row["date"][8:])<=(cut if m==target else aligned(m)):totals[m,k]+=v
    assert sum(full.values())+unmatched==signed
    keys=[k for k in hist[target[:4]+"-01"] if k.startswith("r_")]
    def shift(m,n):
        y,k=map(int,m.split("-"));i=y*12+k-1+n;return f"{i//12:04d}-{i%12+1:02d}"
    def baseline(m,k):
        recent=[x for x in sorted(hist) if x<shift(m,-1)][-3:]
        return hist[shift(m,-12)][k]+st.median(hist[x][k]-hist[shift(x,-12)][k] for x in recent)
    def predict(m,k):
        b=baseline(m,k);train=[x for x in sorted(hist) if x<shift(m,-1) and totals[x,k]>0 and hist[x][k]>0]
        ratios=[hist[x][k]/(totals[x,k]/1e8) for x in train]
        x=totals[m,k]/1e8
        return b,(x*st.median(ratios) if len(ratios)>=4 and x>0 else None),len(ratios),x
    results=[]
    for k in keys:
        errors=[]
        for m in sorted(hist):
            if not ("2026-01"<=m<target):continue
            b,p,n,x=predict(m,k)
            if p is not None:errors.append((abs(b-hist[m][k]),abs(p-hist[m][k])))
        b,p,n,x=predict(target,k)
        # Conservative gate; small retrospective sample cannot certify real-time performance.
        use=p is not None and len(errors)>=3 and sum(e[1] for e in errors)<.95*sum(e[0] for e in errors)
        results.append(dict(rubric=k,seasonal=b,partial_cgu=x,ratio_projection=p,training_months=n,evaluation_months=len(errors),mae_seasonal=st.mean(e[0] for e in errors) if errors else None,mae_ratio=st.mean(e[1] for e in errors) if errors else None,selected="ratio_experimental" if use else "seasonal",forecast=p if use else b))
    result=dict(status="weekday_aligned_retrospective_experimental_not_realtime",target=target,cut_day=cut,alignment="remaining_weekdays_excludes_no_holidays",target_remaining_weekdays=target_remaining,results=results,revenue=sum(x["forecast"] for x in results),seasonal=sum(x["seasonal"] for x in results),unmapped_signed_cents=unmatched,source_signed_cents=signed)
    (out/"summary.json").write_text(json.dumps(result,indent=2)+"\n")
    with (out/"mapping.csv").open("w",newline="") as f:
        w=csv.writer(f);w.writerow(["category","origin","species","detail","candidate_rubric"]);w.writerows([(*k,v or "unmapped") for k,v in sorted(mapping.items())])
    print(json.dumps(result))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("daily",type=pathlib.Path);p.add_argument("reference",type=pathlib.Path);p.add_argument("out",type=pathlib.Path);p.add_argument("--target",required=True);p.add_argument("--cut",type=int,required=True);a=p.parse_args();run(a.daily,a.reference,a.out,a.target,a.cut)
