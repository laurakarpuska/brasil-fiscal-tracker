"""Refresh the checked-in Excel template with Python, preserving its layout.

Usage: python refresh_wide.py payload.json benchmark_comparison.csv workbook.xlsx
Recalculate the result with the shared fiscal_refresh/recalculate.py before use.
"""
import argparse
import csv
import json
from datetime import datetime
from pathlib import Path
from copy import copy

from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from openpyxl.workbook.properties import CalcProperties


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def refresh(payload, benchmark, workbook):
    data = json.loads(Path(payload).read_text())
    cols, rows, prior = data["columns"], data["rows"], data["prior"]
    cutoff = data["cutoff"]
    house = data["house"]
    frozen = f"{data['prior_basis']} | {data['prior_vintage']}"
    label = datetime.strptime(cutoff, "%Y-%m").strftime("%b-%y")
    asof = data["asof"]
    bymonth = {r["month"]: i + 9 for i, r in enumerate(rows)}
    last = bymonth[cutoff]
    letters = {c["key"]: get_column_letter(i + 4) for i, c in enumerate(cols)}
    w = load_workbook(workbook)
    required = ["Dashboard","2026-27","Monthly","Rolling 12m","% of GDP",
                "Calendar year","Forecast variance","Benchmarks","Source data",
                "Prior forecast","Methodology"]
    if w.sheetnames != required or len(rows) != 372 or len(prior) != 24:
        raise ValueError("Workbook/schema/horizon changed; review template explicitly")
    header = [c["label"].replace("\n", " ") for c in cols]
    for n in required[1:-1]:
        if [w[n].cell(8,i+4).value for i in range(len(cols))] != header:
            raise ValueError("Rubric column mismatch in " + n)
    for r in rows:
        for c in cols:
            if c["kind"] != "memo" and r["values"].get(c["key"]) is None:
                raise ValueError(f"Missing {r['month']} {c['key']}")
    def period(s, rn, r, status=None):
        s.cell(rn,2).value = datetime.strptime(r["month"], "%Y-%m")
        s.cell(rn,3).value = status or r["status"]
    def values(s, rr):
        for rn, r in enumerate(rr,9):
            period(s,rn,r)
            for j,c in enumerate(cols,4):
                s.cell(rn,j).value = r["values"].get(c["key"])
    def status_styles(s, end, get_status):
        # Reuse the template's actual and forecast fills (not a restyle).
        actual = [copy(s.cell(9,j)._style) for j in range(2,len(cols)+4)]
        forecast = [copy(s.cell(end,j)._style) for j in range(2,len(cols)+4)]
        for rn in range(9,end+1):
            is_future=get_status(rn)
            for j in range(2,len(cols)+4):
                s.cell(rn,j)._style=(forecast if is_future else actual)[j-2]
    values(w["Source data"],rows)
    values(w["Prior forecast"],prior)
    for name in ["Monthly","Rolling 12m","% of GDP"]:
        for rn,r in enumerate(rows,9):
            status = "Mixed / forecast" if name != "Monthly" and r["month"]>cutoff else r["status"]
            period(w[name],rn,r,status)
        status_styles(w[name],380,lambda rn:rn>last)
    status_styles(w["Source data"],380,lambda rn:rn>last)
    focused=[r for r in rows if r["month"]>="2026-01"]
    for rn,r in enumerate(focused,9):
        period(w["2026-27"],rn,r)
    status_styles(w["2026-27"],32,lambda rn:focused[rn-9]["month"]>cutoff)
    for rn,r in enumerate([r for r in rows if r["month"].endswith("-12")],9):
        period(w["Calendar year"],rn,r,"Actual + forecast" if r["month"]>cutoff else "Actual")
    status_styles(w["Calendar year"],39,lambda rn: w["Calendar year"].cell(rn,2).value.strftime("%Y-%m")>cutoff)
    for rn,r in enumerate(prior,9):
        status=("Actual revision" if r["status"]=="Actual" else
                "Provisional → actual" if r["status"]=="Provisional" else "Actual vs forecast"
                ) if r["month"]<=cutoff else "Forecast revision"
        period(w["Forecast variance"],rn,r,status)
    status_styles(w["Forecast variance"],32,lambda rn:prior[rn-9]["month"]>cutoff)
    # Prior-vintage row shading describes the prior vintage, not the current cutoff.
    status_styles(w["Prior forecast"],32,lambda rn:prior[rn-9]["status"]!="Actual")
    benchmarks={(r["year"],r["block"],r["rubric"]):r for r in read_csv(benchmark)}
    summary={r["year"]:r for r in read_csv(Path(benchmark).with_name("summary.csv"))}
    def bval(y,c,which):
        k=c["key"]
        if which=="ifi" and k in ("primary","net","expense"):
            z=summary[str(y)].get({"primary":"IFI_reported_primary","net":"IFI_net","expense":"IFI_spend"}[k])
            if z not in ("",None):return float(z)*1000
        # RPF publishes the balance separately from its rounded aggregates.
        if which=="rpf" and k in house[str(y)]["treasury"]:
            return house[str(y)]["treasury"][k]*1000
        if not c["model"]:return None
        z=benchmarks.get((str(y),*c["model"]),{}).get(which)
        return None if z in ("",None) else float(z)*1000
    bs=w["Benchmarks"]
    for y in (2026,2027):
        rn=9+(y-2026)*5
        bs.cell(rn,3).value="Calibrated forecast" if f"{y}-12">cutoff else "RTN outturn"
        bs.cell(rn+3,3).value="Latest less IFI"
        bs.cell(rn+4,3).value="Latest less RPF"
        for j,c in enumerate(cols,4):
            bs.cell(rn+1,j).value=bval(y,c,"ifi")
            bs.cell(rn+2,j).value=bval(y,c,"rpf")
    # Update every date-sensitive pointer in the original dashboard.
    ds=w["Dashboard"]
    ds["B4"]=f"RTN release: {label} | Updated {asof} | R$ billion unless indicated"
    ds["C6"]=label;ds["D6"]="12m "+label
    keys=["primary","net","expense","gross","admin","rgps_rev","nonadmin","dividends","natural_resources",
          "transfers","pension","personnel","other_mand","flow","disc"]
    for rn,k in enumerate(keys,7):
        cl=letters[k]
        ds.cell(rn,3).value=f"=Monthly!{cl}{last}/1000"
        ds.cell(rn,4).value=f"='Rolling 12m'!{cl}{last}/1000"
    ds["D22"]=f"='% of GDP'!D{last}"
    ds.column_dimensions["E"].width=26
    for rn,title in enumerate(("Latest primary (R$ bn)","Frozen prior primary (R$ bn)","Revision (R$ bn)",
                               "IFI primary (R$ bn)","House anchor (% GDP)","House anchor (R$ bn)",
                               "Latest less anchor (R$ bn)","Prior house reference, pre-PEC","GDP at approval (R$ bn)"),26):
        ds[f"B{rn}"]=title
    for rn,title in enumerate(("Primary bridge (R$ bn)","Bottom-up","Recurring taxes","RGPS benefits","BPC",
                               "Tax reconciliation","Net adjustment","After adjustment","Check vs latest"),25):
        ds[f"E{rn}"]=title
    for cl in "BCD":
        ds[f"{cl}34"]._style=copy(ds[f"{cl}31"]._style)
    for cl,right,year in [("C","F","2026"),("D","G","2027")]:
        p=house[year]
        status=year+("E" if year+"-12">cutoff else "A")
        ds[f"{right}6"]=ds[f"{cl}25"]=ds[f"{right}25"]=status
        ds[f"{cl}30"]._style=copy(ds["D30"]._style)
        ds[f"{cl}30"]=p["anchor"]
        ds[f"{cl}34"]=p["gdp"]
        ds[f"{cl}31"]=f"={cl}30*{cl}34"
        ds[f"{cl}32"]=f"=ROUND({cl}26-{cl}31,6)"
        for rn,key in enumerate(("baseline","tax","pension","bpc","revision"),26):
            ds[f"{right}{rn}"]=p[key]
        ds[f"{right}31"]=f"=SUM({right}27:{right}30)"
        ds[f"{right}32"]=f"={right}26+{right}31"
        ds[f"{right}33"]=f"=ROUND({right}32-{cl}26,6)"
        for rn in range(26,34):
            ds[f"{right}{rn}"].number_format=ds["C26"].number_format
    ds["B35"]=f"Frozen prior | {frozen}"
    ds["B36"]="Adjustments apply only to forecast cash. Closed years show RTN outturns and the difference from the original call."
    for n in ["Monthly","Source data","2026-27"]:
        w[n]["B5"]=f"R$ million, nominal. RTN actual through {label}. Later months include the approved recurring adjustments."
    w["Prior forecast"]["B5"]=f"Frozen prior | {frozen}. Company-level dividend forecasts unavailable."
    w["Forecast variance"]["B5"]=f"R$ million. Latest less frozen prior | {frozen}. GDP held fixed. Higher expenditure or transfers lower the primary balance."
    w["Calendar year"]["B5"]="R$ million. December 12-month totals. Status reflects whether any fiscal month is projected."
    bs["B5"]="R$ million. The Treasury reports its primary balance separately. Rounded net revenue less spending can differ from the published balance."
    ms=w["Methodology"]
    ms["C7"]=f"Tesouro Nacional RTN historical table 1.2, through {label}; {data['rtn_name']}."
    ms["C8"]=f"Central government, above the line; R$ million. Jan-1997 to {label} actual. BCB below-line primary is not mixed in."
    ms["C9"]=f"BCB SGS 4382 rolling nominal GDP actual through {data['gdp_cutoff']}. Later GDP levels use the documented allocation proxy, even when fiscal cash is already actual."
    ms["C10"]="Dashboard GDP at approval anchors the forecast. Rolling GDP uses monthly allocation shares until replaced by observed SGS 4382."
    ms["B11"]="House forecast"
    ms["C11"]=f"Updated {asof}. Tax, RGPS and BPC adjustments apply only to projected cash. Tax reconciliation separately offsets RTN and model revisions in open years."
    ms["C12"]=f"{frozen}. GDP held fixed for fiscal revisions."
    ms["C13"]="IFI and RPF detail from the integrated release. Treasury totals from the December 2026 RPF scenario in inputs/assumptions.json. Primary reported separately."
    ms["C18"]="Shared fiscal_refresh/run.py; the workflow checks sources, refreshes both workbooks and validates before a single commit."
    ms["C19"]="Actual = RTN. Forecast = calibrated estimate. Mixed / forecast = rolling window with at least one forecast month."
    ms["B20"]="House anchors"
    ms["C20"]="Central government before exclusions. Dashboard rows 30–31 use policy.json (29 Dec 2026) and GDP at approval. Observed GDP replaces the proxy for reported ratios."
    for rn,k,text in [(25,"primary","primary"),(26,"net","net revenue"),(27,"expense","spending")]:
        cl=letters[k]
        ms.cell(rn,2).value=f"{label} {text}"
        ms.cell(rn,3).value=f"='Source data'!{cl}{last}"
        ms.cell(rn,4).value=f"=Monthly!{cl}{last}"
    w.calculation=CalcProperties(calcMode="autoNoTable",fullCalcOnLoad=True,forceFullCalc=True,iterate=True,iterateCount=100,iterateDelta=0.001)
    w.save(workbook)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for n in ("payload","benchmark","workbook"):p.add_argument(n,type=Path)
    a=p.parse_args();refresh(a.payload,a.benchmark,a.workbook)
