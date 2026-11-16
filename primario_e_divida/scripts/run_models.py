#!/usr/bin/env python3
"""Reproduce the three November 9, 2026 debt exercises from archived inputs.

No web downloads, workbook writes or PLP 299 scoring. Rates/ratios are fractions.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
INPUTS = ROOT / "data" / "inputs"


def write_csv(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(fields)
        writer.writerows(rows)


def deterministic(factor, primary, other, d0):
    debt, opening, stabilizing = [], [], []
    prev = d0
    for a, s, flow in zip(factor, primary, other):
        opening.append(prev)
        stabilizing.append((a - 1) * prev + flow)
        prev = a * prev - s + flow
        debt.append(prev)
    return np.array(debt), np.array(opening), np.array(stabilizing)


def constant_primary(factors, other, initial, target):
    """Constant surplus replacing the original primary path to hit terminal target."""
    shape = factors.shape[:-1]
    growth = np.ones(shape)
    annuity = np.zeros(shape)
    flows = np.zeros(shape)
    for t in range(factors.shape[-1]):
        growth = factors[..., t] * growth
        annuity = factors[..., t] * annuity + 1
        flows = factors[..., t] * flows + other[t]
    return (growth * initial + flows - target) / annuity


def chart_fan(path, years, d0, quantiles, curve, scenario, short=False):
    count = min(4, len(years)) if short else len(years)
    x = np.r_[years[0] - 1, years[:count]]
    q = np.column_stack([np.repeat(d0, 3), quantiles[:, :count]]) * 100
    c = np.r_[d0, curve[:count]] * 100
    fig, ax = plt.subplots(figsize=(9.4, 5.4))
    ax.fill_between(x, q[0], q[2], color="#c9dceb", label="10th–90th percentiles")
    ax.plot(x, q[1], color="#173e60", linewidth=2.7, label="Simulation median")
    ax.plot(x, c, color="#b35b38", linewidth=1.6, linestyle="--", label="Curve-based deterministic path")
    ax.scatter([x[0]], [100*d0], color="#173e60", s=20, zorder=5)
    ax.annotate(f"{q[1,-1]:.1f}", (x[-1], q[1,-1]), xytext=(7, 0), textcoords="offset points", color="#173e60", va="center", fontweight="bold")
    ax.set_xlim(x[0], x[-1]+.25)
    ax.set_xticks(x)
    ax.set_ylabel("Gross general-government debt (% of GDP)")
    ax.set_title("Debt under unchanged fiscal assumptions", loc="left", fontsize=15, fontweight="bold", pad=28)
    ax.text(0,1.025,"Reduced stochastic exercise inspired by Blanchard",transform=ax.transAxes,fontsize=10.5,color="#555555")
    ax.legend(loc="upper left",frameon=False,fontsize=9)
    ax.grid(axis="y",color="#dddddd",linewidth=.6)
    ax.set_axisbelow(True)
    for spine in ["top","right"]: ax.spines[spine].set_visible(False)
    fig.text(.10,.075,"Source: November 9, 2026 workbook. 2,000 archived simulations; no PLP 299 gains.",fontsize=9,color="#555555")
    fig.text(.10,.04,scenario+" Financing conditions do not respond to fiscal policy.",fontsize=9,color="#555555")
    fig.subplots_adjust(left=.10,right=.94,top=.83,bottom=.20)
    fig.savefig(path,dpi=180,facecolor="white")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--without-extra-pressure",action="store_true",help="Remove the separate R$40bn 2027 adverse scenario.")
    parser.add_argument("--primary-csv",type=Path,help="CSV with year,primary_surplus_ratio; replaces the final primary path for supplied years.")
    parser.add_argument("--output-dir",type=Path,help="Write results/ and figures/ below this directory; defaults to repository data/results and figures.")
    args = parser.parse_args()
    results = args.output_dir / "results" if args.output_dir else ROOT / "data" / "results"
    figures = args.output_dir / "figures" if args.output_dir else ROOT / "figures"
    results.mkdir(parents=True,exist_ok=True)
    figures.mkdir(parents=True,exist_ok=True)
    meta = json.loads((INPUTS / "metadata.json").read_text())
    assumptions = np.genfromtxt(INPUTS / "assumptions.csv",delimiter=",",names=True)
    shocks = np.loadtxt(INPUTS / "shocks.csv",delimiter=",",skiprows=1)
    years = assumptions["year"].astype(int)
    d0 = meta["initial_debt_ratio"]
    other = assumptions["other_debt_flows_ratio"]
    pressure = np.zeros(len(years)) if args.without_extra_pressure else assumptions["extra_pressure_brl_bn"]
    primary = assumptions["primary_public_sector_ratio"] + (assumptions["additional_revenue_brl_bn"] - pressure) / assumptions["nominal_gdp_brl_bn"]
    override = {}
    if args.primary_csv:
        with args.primary_csv.open(newline="",encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                year = int(row["year"])
                if year in override or year not in years:
                    raise ValueError(f"Duplicate or unknown primary override year: {year}")
                override[year] = float(row["primary_surplus_ratio"])
        for t, year in enumerate(years):
            if int(year) in override: primary[t] = override[int(year)]
    if shocks.shape != (meta["stochastic_paths"],len(years)):
        raise ValueError("Archived shocks do not match the requested years/path count.")
    if not all(np.all(np.isfinite(a)) for a in [primary,other,shocks]):
        raise ValueError("Nonfinite model inputs.")
    growth = assumptions["nominal_gdp_growth"]
    a_simple = (1+assumptions["constant_nominal_cost"])/(1+growth)
    a_curve = (1+assumptions["curve_nominal_cost"])/(1+growth)
    simple,opening_simple,stabilizing_simple = deterministic(a_simple,primary,other,d0)
    curve,opening_curve,stabilizing_curve = deterministic(a_curve,primary,other,d0)
    factors = a_curve[None,:] * np.exp(shocks)
    paths = np.zeros_like(factors)
    prev = np.full(shocks.shape[0],d0)
    for t in range(len(years)):
        prev = factors[:,t] * prev - primary[t] + other[t]
        paths[:,t] = prev
    quantiles = np.quantile(paths,[.1,.5,.9],axis=0)
    required = constant_primary(factors,other,d0,d0)

    fields = ["year","primary_surplus_ratio","constant_nominal_cost","curve_nominal_cost","nominal_gdp_growth","simple_debt_ratio","curve_debt_ratio","stochastic_p10","stochastic_median","stochastic_p90","simple_stabilizing_primary_ratio","curve_stabilizing_primary_ratio","simple_additional_primary_gap","curve_additional_primary_gap"]
    values = np.column_stack([years,primary,assumptions["constant_nominal_cost"],assumptions["curve_nominal_cost"],growth,simple,curve,quantiles.T,stabilizing_simple,stabilizing_curve,stabilizing_simple-primary,stabilizing_curve-primary])
    write_csv(results/"annual_results.csv",fields,[[int(row[0]),*row[1:]] for row in values])
    write_csv(results/"stochastic_paths.csv",["path_id",*years],[ [j+1,*row] for j,row in enumerate(paths)])
    write_csv(results/"pathwise_constant_primary.csv",["path_id","target_year","target_debt_ratio","constant_primary_surplus_ratio"],[[j+1,int(years[-1]),d0,s] for j,s in enumerate(required)])
    target_rows=[]
    for end in sorted(set([min(3,len(years)-1),len(years)-1])):
        for target in [d0,.80,.70]:
            for model, factor in [("constant_cost",a_simple),("curve_maturities",a_curve)]:
                value=float(constant_primary(factor[:end+1],other[:end+1],d0,target))
                target_rows.append([model,int(years[end]),target,"deterministic",value])
            stoch=constant_primary(factors[:,:end+1],other[:end+1],d0,target)
            for q in [.5,.8]:target_rows.append(["stochastic",int(years[end]),target,f"p{int(q*100)}",float(np.quantile(stoch,q))])
    write_csv(results/"constant_primary_targets.csv",["model","target_year","target_debt_ratio","statistic","constant_primary_surplus_ratio"],target_rows)

    checks={"finite_results":bool(np.isfinite(paths).all()),"path_count":len(paths),"horizon_years":len(years),"debt_identity_max_abs_error":float(np.max(np.abs(paths - factors*np.column_stack([np.full(len(paths),d0),paths[:,:-1]]) + primary - other)))}
    # Independently substitute the required constant surplus into all 2,000 paths.
    target_debt=np.full(len(paths),d0)
    for t in range(len(years)):target_debt=factors[:,t]*target_debt-required+other[t]
    checks["constant_primary_terminal_target_max_abs_error"]=float(np.max(np.abs(target_debt-d0)))
    default = not args.without_extra_pressure and not args.primary_csv
    if default:
        reference=np.load(INPUTS/"reference_results.npz")
        for name, result in [("simple",simple),("curve",curve),("stochastic_paths",paths),("quantiles",quantiles),("required_constant_primary",required)]:
            error=float(np.max(np.abs(reference[name]-result)))
            checks[f"workbook_{name}_max_abs_error"]=error
            if error>1e-10:raise AssertionError(f"Workbook replication failed: {name}: {error}")
        checks["workbook_replication"]="passed"
    else:checks["workbook_replication"]="not applicable: scenario differs from original"
    if checks["debt_identity_max_abs_error"]>1e-12 or checks["constant_primary_terminal_target_max_abs_error"]>1e-10:
        raise AssertionError("Debt identity/target check failed.")
    summary={"snapshot_date":meta["snapshot_date"],"scenario":"original" if default else "alternative","initial_debt_ratio":d0,"extra_pressure_on":not args.without_extra_pressure,"primary_overrides":override,"plp299_gains_included":False,"original_workbook_sha256":meta["original_workbook_sha256"],"input_sha256":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(INPUTS.iterdir()) if p.is_file()},"terminal_year":int(years[-1]),"terminal_debt_simple":float(simple[-1]),"terminal_debt_curve":float(curve[-1]),"terminal_debt_stochastic_p10_p50_p90":quantiles[:,-1].tolist(),"constant_primary_to_initial_debt_p50_p80":np.quantile(required,[.5,.8]).tolist(),"validation":checks}
    (results/"run_summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    scenario="R$40bn adverse 2027 scenario included." if not args.without_extra_pressure else "Separate R$40bn adverse 2027 scenario excluded."
    if override:scenario="User-specified primary-balance overrides applied."
    chart_fan(figures/"blanchard_reduced_2030.png",years,d0,quantiles,curve,scenario,short=True)
    chart_fan(figures/"blanchard_reduced_2036.png",years,d0,quantiles,curve,scenario,short=False)
    fig,ax=plt.subplots(figsize=(8,4.5))
    labels=["Assumed primary balance","Stabilizing: constant cost","Stabilizing: curve and maturities"]
    bars=np.array([primary[0],stabilizing_simple[0],stabilizing_curve[0]])*100
    ax.barh(labels,bars,color=["#b35b38","#477494","#173e60"],height=.55)
    ax.axvline(0,color="#777777",linewidth=.8)
    for y,value in enumerate(bars):
        ax.text(value+.1 if value>=0 else value/2,y,f"{value:.2f}%",ha="left" if value>=0 else "center",va="center",fontsize=10,color="black" if value>=0 else "white")
    ax.set_xlim(min(-1.8,float(min(bars)-.7)),float(max(bars)+1))
    ax.invert_yaxis();ax.set_xlabel("Primary surplus (% of GDP)")
    ax.set_title(f"{years[0]} primary balance and debt stabilization",loc="left",fontweight="bold",fontsize=13,pad=15)
    ax.grid(axis="x",color="#dddddd",linewidth=.6);ax.set_axisbelow(True)
    for sp in ["top","right","left"]:ax.spines[sp].set_visible(False)
    ax.tick_params(axis="y",length=0)
    fig.text(.04,.055,"Conditional on the archived interest and nominal-growth assumptions; no endogenous repricing.",fontsize=8.5,color="#555555")
    fig.subplots_adjust(left=.35,right=.94,top=.82,bottom=.23)
    fig.savefig(figures/"primary_gap_2027.png",dpi=180,facecolor="white");plt.close(fig)
    print(json.dumps({"results":str(results),"figures":str(figures),"validation":checks,"summary_2030":{ "simple":float(simple[min(3,len(years)-1)]),"curve":float(curve[min(3,len(years)-1)]),"stochastic_quantiles":quantiles[:,min(3,len(years)-1)].tolist()}},indent=2))


if __name__=="__main__": main()
