#!/usr/bin/env python3
"""Validate the OSU 2025 Appendix C programme-level methodology bridge."""
from __future__ import annotations
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import TwoSlopeNorm

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "fiscal_impulse/data"
RESULTS = ROOT / "fiscal_impulse/results"
FIGURES = ROOT / "fiscal_impulse/figures"


def read_rows(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    bridge = read_rows(DATA / "osu_credit_methodology_bridge_programs.csv")
    aggregate = {int(r["year"]): r for r in read_rows(DATA / "osu_credit_methodology_bridge.csv")}
    by_year = {}
    for r in bridge:
        year = int(r["year"])
        by_year.setdefault(year, []).append(r)
    checks = []
    output = []
    years = sorted(by_year)
    programs = list(dict.fromkeys(r["program"] for r in bridge))
    changes = np.zeros((len(programs), len(years)))
    for yi, year in enumerate(years):
        rows = by_year[year]
        old = sum(float(r["old_method_brl_mn"]) for r in rows)
        new = sum(float(r["new_method_simulation_brl_mn"]) for r in rows)
        ref = aggregate[year]
        old_ref = float(ref["published_credit_subsidies_brl_mn"])
        new_ref = float(ref["new_method_comparable_credit_subsidies_brl_mn"])
        old_error, new_error = old-old_ref, new-new_ref
        if abs(old_error) > 0.0011 or abs(new_error) > 0.0011:
            raise AssertionError(f"{year}: component sums differ from official aggregate bridge")
        checks.append({"year":year,"old_total_brl_mn":old,"old_official_total_brl_mn":old_ref,"old_error_brl_mn":old_error,"new_total_brl_mn":new,"new_official_total_brl_mn":new_ref,"new_error_brl_mn":new_error})
        for r in rows:
            p=programs.index(r["program"])
            d=float(r["method_change_brl_mn"])
            changes[p,yi]=d
            output.append({
                "year":year,"program":r["program"],
                "old_method_brl_mn":float(r["old_method_brl_mn"]),
                "new_method_simulation_brl_mn":float(r["new_method_simulation_brl_mn"]),
                "method_change_brl_mn":d,
                "source_table":r["source_table"],
            })
    RESULTS.mkdir(parents=True,exist_ok=True)
    FIGURES.mkdir(parents=True,exist_ok=True)
    with (RESULTS/"osu_credit_methodology_change_by_program.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(output[0]))
        w.writeheader()
        for r in output:
            w.writerow({k:(f"{v:.3f}" if isinstance(v,float) else v) for k,v in r.items()})
    max_component_error = max(max(abs(c["old_error_brl_mn"]), abs(c["new_error_brl_mn"])) for c in checks)
    summary={
        "years":years,
        "programs":programs,
        "all_component_totals_match_official_bridge_within_0_0011_brl_mn":True,
        "maximum_component_total_discrepancy_brl_mn":max_component_error,
        "checks":checks,
        "official_aggregate_method_change_brl_mn":{str(c["year"]):round(c["new_official_total_brl_mn"]-c["old_official_total_brl_mn"],3) for c in checks},
        "interpretation":"Method-only simulated change for 2020-24, not a change in policy or credit quantity."
    }
    (RESULTS/"osu_credit_methodology_bridge_audit.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"svg.fonttype":"none"})
    fig,ax=plt.subplots(figsize=(11.4,5.8))
    vmax=max(10.0,float(np.max(np.abs(changes))))
    im=ax.imshow(changes/1000,cmap="RdBu_r",norm=TwoSlopeNorm(vmin=-vmax/1000,vcenter=0,vmax=vmax/1000),aspect="auto")
    ax.set_xticks(range(len(years)),years)
    ax.set_yticks(range(len(programs)),programs)
    ax.set_xlabel("Year of benefit estimate")
    ax.set_title("OSU 2025: simulated credit-benefit change under revised method",loc="left",fontweight="bold",pad=14)
    ax.set_xticks(np.arange(-.5,len(years),1),minor=True)
    ax.set_yticks(np.arange(-.5,len(programs),1),minor=True)
    ax.grid(which="minor",color="white",linewidth=1.3)
    ax.tick_params(which="minor",bottom=False,left=False)
    for i in range(len(programs)):
        for j in range(len(years)):
            val=changes[i,j]/1000
            text=f"{val:+.2f}" if abs(val)>=0.005 else "0.00"
            color="white" if abs(val)>vmax/2000 else "#222222"
            ax.text(j,i,text,ha="center",va="center",color=color,fontsize=8)
    cbar=fig.colorbar(im,ax=ax,pad=0.02)
    cbar.set_label("New-method simulation minus published method (R$bn)")
    fig.subplots_adjust(left=.23,right=.90,top=.86,bottom=.18)
    fig.text(.23,.09,"Negative values lower the simulated subsidy estimate; positive values raise it. Other credit benefits are unchanged by construction.",fontsize=7.5)
    fig.text(.23,.055,"These are methodology re-estimates for 2020–24, not realized changes in credit supply or demand. Source: OSU 2025, Appendix C, Table 5.",fontsize=7.5)
    for ext in ("svg","png"):
        fig.savefig(FIGURES/f"osu_credit_methodology_bridge.{ext}",dpi=300,bbox_inches="tight")
    plt.close(fig)
    print(f"Validated {len(years)} years x {len(programs)} rows; maximum total discrepancy = {max_component_error:.4g} R$mn")


if __name__ == "__main__":
    main()

