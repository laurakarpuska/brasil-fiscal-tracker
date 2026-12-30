"""Independent checks on saved, recalculated output. Any failure blocks commit."""
import math
from datetime import datetime
from pathlib import Path
from openpyxl import load_workbook


def numeric(x):return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)

def close(actual,expected,tol=0.05,where=""):
    if expected is None:
        if actual not in (None,""):raise ValueError(f"{where}: expected blank, got {actual}")
    elif not numeric(actual) or not numeric(expected) or abs(actual-expected)>tol:
        raise ValueError(f"{where}: {actual!r} != {expected!r} (tolerance {tol})")


def no_errors(w):
    for s in w:
        for row in s.iter_rows():
            for c in row:
                if c.data_type=="e":raise ValueError(f"Excel error {s.title}!{c.coordinate}: {c.value}")


def validate_forecast(path,data):
    w=load_workbook(path,data_only=True)
    no_errors(w)
    cols,rows,prior=data["columns"],data["rows"],data["prior"]
    monthly=w["Monthly"];rolling=w["Rolling 12m"];ratios=w["% of GDP"]
    source=w["Source data"];calendar=w["Calendar year"];variance=w["Forecast variance"]
    index={r["month"]:i+9 for i,r in enumerate(rows)}
    for i,r in enumerate(rows):
        rn=i+9
        if monthly.cell(rn,2).value.strftime("%Y-%m")!=r["month"] or monthly.cell(rn,3).value!=r["status"]:
            raise ValueError(f"Forecast month/status mismatch at {rn}")
        for j,c in enumerate(cols,4):
            k=c["key"];kind=c["kind"];expected=r["values"].get(k)
            close(source.cell(rn,j).value,expected,where=f"Source {r['month']} {k}")
            close(monthly.cell(rn,j).value,expected,where=f"Monthly {r['month']} {k}")
            if kind=="gdp":total=expected
            elif i<11:total=None
            else:
                sequence=[z["values"].get(k) for z in rows[i-11:i+1]]
                total=sum(sequence) if all(v is not None for v in sequence) else None
            # Source rounded modeled subtotals can accumulate a few thousandths.
            close(rolling.cell(rn,j).value,total,.10,f"Rolling {r['month']} {k}")
            ratio=total if kind=="gdp" else total/r["values"]["gdp"] if total is not None and i>=11 else None
            close(ratios.cell(rn,j).value,ratio,1e-8 if kind!="gdp" else .05,f"GDP share {r['month']} {k}")
            if r["month"].endswith("-12"):
                close(calendar.cell(9+int(r["month"][:4])-1997,j).value,total,.10,f"Annual {r['month']} {k}")
        close(monthly.cell(rn,4).value,monthly.cell(rn,6).value-monthly.cell(rn,7).value,.01,f"Cash balance {r['month']}")
    for i,p in enumerate(prior):
        rn=i+9;cur=rows[index[p["month"]]-9]
        for j,c in enumerate(cols,4):
            old=p["values"].get(c["key"]);new=cur["values"].get(c["key"])
            close(w["Prior forecast"].cell(rn,j).value,old,where=f"Prior {p['month']} {c['key']}")
            close(variance.cell(rn,j).value,new-old if new is not None and old is not None else None,
                  .05,f"Variance {p['month']} {c['key']}")
    last=index[data["cutoff"]]
    close(w["Dashboard"]["C7"].value,monthly.cell(last,4).value/1000,1e-7,"Dashboard latest primary")
    for r in range(25,30):
        if w["Methodology"].cell(r,6).value!="PASS":raise ValueError(f"Forecast reconciliation check {r} failed")
    ds=w["Dashboard"]
    close(ds["D33"].value,-.006,1e-12,"Pre-PEC reference")
    frozen=f"{data['prior_basis']} | {data['prior_vintage']}"
    if any(frozen not in (cell.value or "") for cell in
           [ds["B35"],variance["B5"],w["Prior forecast"]["B5"],w["Methodology"]["C12"]]):
        raise ValueError("Missing or incorrect comparison vintage")
    for year,cl,right,anchor,gdp,stn in (("2026","C","F",-.004,13667.1,-77),
                                         ("2027","D","G",-.005,14533.4,8)):
        p=data["house"][year]
        latest=sum(r["values"]["primary"] for r in rows if r["month"].startswith(year))/1000
        previous=sum(r["values"]["primary"] for r in prior if r["month"].startswith(year))/1000
        for rn,value in [(26,latest),(27,previous),(28,latest-previous),(30,anchor),
                         (31,anchor*gdp),(32,latest-anchor*gdp),(34,gdp)]:
            close(ds[f"{cl}{rn}"].value,value,1e-12 if rn==30 else .0001,f"{year} dashboard {rn}")
        close(variance.cell(34+int(year)-2026,4).value,(latest-previous)*1000,.10,f"{year} annual revision")
        for rn,value in enumerate((p["baseline"],p["tax"],p["pension"],p["bpc"],p["revision"],
                                   latest-p["baseline"],latest,0),26):
            close(ds[f"{right}{rn}"].value,value,.0001,f"{year} primary bridge {rn}")
        if year+"-12">data["cutoff"]:
            close(latest,anchor*gdp,.0001,f"{year} open-year house forecast")
        else:
            close(ds[f"{right}31"].value,0,1e-9,f"{year} closed year adjustment")
        close(w["Benchmarks"].cell(11+5*(int(year)-2026),4).value,stn*1000,.01,f"{year} reported RPF primary")
    w.close()
    return {"monthly_rows":len(rows),"rubrics":len(cols),"rolling_and_gdp":"PASS","vintage":"PASS","house_reference":"PASS"}


def structural_manual_snapshot(path):
    w=load_workbook(path,data_only=False)
    manual=("J","K","L","M","AB","AC","AD","AE","AF","AG","AH","AI","AL","AM","AO","BS","BT","BU",
            "CB","CC","CE","CL","CM","CN","CP","CQ")
    s=w["Monthly"]
    out={f"{col}{r}":s[f"{col}{r}"].value for col in manual for r in range(9,s.max_row+1)}
    for name in ("Methodology","Annual Comparison","Calibration","Allocation","Bottom up",
                 "By category","Annual categories","Scenario rollup","Monthly projection","Forecast 12m","Audit"):
        if name not in w.sheetnames:
            raise ValueError(f"Missing protected worksheet {name}")
        for row in w[name].iter_rows():
            for c in row:
                if c.value is not None:out[f"{name}!{c.coordinate}"]=c.value
    out["chart_count"]=len(w["Dashboard"]._charts)
    out["tabs"]=tuple(w.sheetnames)
    w.close();return out


def validate_manual(path,prior_manual):
    refreshed=structural_manual_snapshot(path)
    if refreshed.keys()!=prior_manual.keys():raise ValueError("Structural manual input locations changed")
    for k,v in prior_manual.items():
        x=refreshed[k]
        if numeric(v) and numeric(x):
            if not math.isclose(x,v,rel_tol=1e-13,abs_tol=1e-10):
                raise ValueError(f"Structural manual number changed: {k}")
        elif x!=v:raise ValueError(f"Structural manual input/layout changed: {k}")


def validate_structural(path,official,prior_manual):
    validate_manual(path,prior_manual)
    w=load_workbook(path,data_only=True)
    no_errors(w)
    s=w["Monthly"];g=w["% of GDP"];imp=w["Fiscal Impulse"];dash=w["Dashboard"]
    cutoff=max(official)
    index={s.cell(r,2).value.strftime("%Y-%m"):r for r in range(9,s.max_row+1)
           if isinstance(s.cell(r,2).value,datetime)}
    for m,row in official.items():
        r=index.get(m)
        if r is None:continue
        for c,x in row.items():
            if x is not None:close(s[f"{c}{r}"].value,x,.0001,f"Structural RTN {m} {c}")
    end=index[cutoff]
    for r in range(index["2016-01"],end+1):
        for c in ("BL","BM","CT","BN"):
            x=s[f"{c}{r}"].value
            if numeric(x):close(x,0,.10,f"Structural bridge {c}{r}")
    for r in range(9,imp.max_row+1):
        if numeric(imp[f"H{r}"].value):
            close(imp[f"H{r}"].value,sum(imp.cell(r,c).value for c in range(3,8)),1e-7,f"Structural impulse {r}")
        if numeric(imp[f"K{r}"].value):
            close(imp[f"K{r}"].value,sum(imp.cell(r,c).value for c in (3,4,5,9,10)),1e-7,f"Demand impulse {r}")
            if numeric(imp[f"X{r}"].value):close(imp[f"X{r}"].value,0,1e-7,f"Demand direct check {r}")
    coverage={}
    for col,address,key,outcol in [(3,"N5","observed","C"),(8,"N6","structural","H"),(11,"N7","demand","K")]:
        latest=max((r for r in range(9,g.max_row+1) if numeric(g.cell(r,col).value)),default=0)
        close(dash[address].value,latest,0,f"Structural dashboard {key}")
        if not latest:raise ValueError("No validated structural history")
        coverage[key]=g.cell(latest,2).value.strftime("%Y-%m")
    for row in (33,52):
        for col in range(4,9):
            close(w["Annual Comparison"].cell(row,col).value,0,1e-7,"Annual decomposition")
    # Missing non-recurring classifications are not automatically zero-filled.
    review=[]
    for m,r in index.items():
        if "2026-11"<=m<=cutoff:
            missing=[c for c in ("AB","AC","AD","AE","AF","AG","AH","CL","CM","CN") if not numeric(s[f"{c}{r}"].value)]
            if missing:review.append({"month":m,"review_columns":missing})
    w.close()
    return {"rtn_actual_through":cutoff,"complete_windows":coverage,"review_required":review,
            "source_identities":"PASS","impulse_identities":"PASS","annual_decomposition":"PASS","manual_preserved":"PASS"}
