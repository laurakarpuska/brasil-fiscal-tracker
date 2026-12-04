#!/usr/bin/env python3
"""Build descriptive BCB directed-credit monitors; these are not fiscal impulses."""
from __future__ import annotations

import csv
import calendar
import math
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "fiscal_impulse/data"
RESULTS = ROOT / "fiscal_impulse/results"
FIGURES = ROOT / "fiscal_impulse/figures"


def read_monthly(path: Path) -> pd.Series:
    frame = pd.read_csv(path, parse_dates=["date"])
    if frame["date"].duplicated().any() or frame["value_brl_mn"].isna().any():
        raise ValueError(f"Duplicate or missing observations: {path}")
    frame["period"] = frame["date"].dt.to_period("M")
    frame = frame.set_index("period").sort_index()
    expected = pd.period_range(frame.index.min(), frame.index.max(), freq="M")
    if not frame.index.equals(expected):
        raise ValueError(f"Non-contiguous monthly observations: {path}")
    vals = frame["value_brl_mn"].astype(float)
    if not vals.map(math.isfinite).all() or (vals <= 0).any():
        raise ValueError(f"Invalid values: {path}")
    return vals


def build() -> pd.DataFrame:
    flow = read_monthly(DATA / "bcb_sgs_20694_concessions.csv")
    stock = read_monthly(DATA / "bcb_sgs_20604_stock.csv")
    gdp_frame = pd.read_csv(DATA / "osu_subsidies_annual.csv")
    gdp = gdp_frame.set_index("year")["gdp_brl_mn"].astype(float)
    years = range(min(flow.index.year.min(), stock.index.year.min()), max(flow.index.year.max(), stock.index.year.max()) + 1)
    rows = []
    for year in years:
        f = flow[flow.index.year == year]
        s = stock[stock.index.year == year]
        last_stock = s.iloc[-1] if len(s) else float("nan")
        stock_period = s.index[-1] if len(s) else None
        full_flow = len(f) == 12 and f.index[0].month == 1 and f.index[-1].month == 12
        prev_months = [p - 12 for p in f.index]
        flow_growth = float("nan")
        if len(f) and all(p in flow.index for p in prev_months):
            lag = flow.loc[prev_months]
            flow_growth = 100 * (f.sum() / lag.sum() - 1) if lag.sum() else float("nan")
        stock_growth = float("nan")
        if stock_period is not None and stock_period - 12 in stock.index:
            stock_growth = 100 * (last_stock / stock.loc[stock_period - 12] - 1)
        g = float(gdp.loc[year]) if year in gdp.index else float("nan")
        rows.append({
            "year": year,
            "flow_first_month": f.index[0].month if len(f) else "",
            "flow_last_month": f.index[-1].month if len(f) else "",
            "flow_observation_months": len(f),
            "flow_period_status": "full_calendar_year" if full_flow else ("partial_year" if len(f) else "no_observation"),
            "bcb_20694_new_concessions_brl_mn": float(f.sum()) if len(f) else float("nan"),
            "bcb_20694_new_concessions_pct_gdp": 100 * float(f.sum()) / g if full_flow and math.isfinite(g) else float("nan"),
            "bcb_20694_matching_period_yoy_nominal_pct": flow_growth,
            "bcb_20604_stock_last_month": stock_period.month if stock_period is not None else "",
            "bcb_20604_stock_brl_mn": float(last_stock) if len(s) else float("nan"),
            "bcb_20604_stock_pct_gdp": 100 * float(last_stock) / g if stock_period is not None and stock_period.month == 12 and math.isfinite(g) else float("nan"),
            "bcb_20604_stock_yoy_nominal_pct": stock_growth,
            "gdp_denominator_brl_mn": g if full_flow or (stock_period is not None and stock_period.month == 12) else float("nan"),
        })
    return pd.DataFrame(rows)


def main() -> None:
    out = build()
    RESULTS.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    out.to_csv(RESULTS / "parafiscal_credit_monitor_annual.csv", index=False, float_format="%.8f")
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "svg.fonttype": "none"})
    fig, axes = plt.subplots(2, 1, figsize=(10.5, 7.2))
    fig.subplots_adjust(top=0.88, bottom=0.22, hspace=0.36, left=0.10, right=0.97)
    fig.suptitle("Brazil: BNDES-directed corporate credit", fontweight="bold", x=0.10, ha="left")
    f = out[out["bcb_20694_new_concessions_pct_gdp"].notna()]
    a = axes[0]
    a.bar(f["year"], f["bcb_20694_new_concessions_pct_gdp"], color="#2B6F9C", width=0.68, alpha=0.86)
    a.set_title("A. New investment-credit concessions", loc="left", fontweight="bold")
    a.set_ylabel("% of annual GDP")
    a.set_xticks(f["year"])
    a.tick_params(axis="x", rotation=45)
    a.grid(axis="y", color="#dedede", linewidth=0.6)
    a.set_axisbelow(True)
    last_f = out[out["bcb_20694_new_concessions_brl_mn"].notna()].iloc[-1]
    obs = out[out["bcb_20694_new_concessions_brl_mn"].notna()]
    fy, fm = int(last_f.year), int(last_f.flow_last_month)
    if fy - 1 in obs.year.values:
        prev = obs.loc[obs.year == fy - 1].iloc[0]
        msg_growth = f" ({last_f.bcb_20694_matching_period_yoy_nominal_pct:+.1f}% y/y nominal)"
    else:
        msg_growth = ""
    a.text(0.99, 0.96, f"Latest partial period: {fy} Jan–{calendar.month_abbr[fm]}, R$ {last_f.bcb_20694_new_concessions_brl_mn/1000:,.1f}bn{msg_growth}", transform=a.transAxes, ha="right", va="top", fontsize=8, bbox={"boxstyle":"round,pad=0.3","facecolor":"white","edgecolor":"#ccc"})
    s = out[out["bcb_20604_stock_pct_gdp"].notna()]
    a = axes[1]
    a.plot(s["year"], s["bcb_20604_stock_pct_gdp"], color="#7A5AA6", marker="o", markersize=3.2, linewidth=1.7)
    a.set_title("B. Outstanding BNDES-resource corporate credit", loc="left", fontweight="bold")
    a.set_ylabel("% of annual GDP")
    a.set_xlabel("Calendar year (December stock)")
    a.set_xticks(s["year"])
    a.tick_params(axis="x", rotation=45)
    a.grid(axis="y", color="#dedede", linewidth=0.6)
    a.set_axisbelow(True)
    last_s = out[out["bcb_20604_stock_brl_mn"].notna()].iloc[-1]
    a.text(0.99, 0.96, f"Latest stock: {int(last_s.year)}-{int(last_s.bcb_20604_stock_last_month):02d}, R$ {last_s.bcb_20604_stock_brl_mn/1000:,.1f}bn ({last_s.bcb_20604_stock_yoy_nominal_pct:+.1f}% y/y nominal)", transform=a.transAxes, ha="right", va="top", fontsize=8, bbox={"boxstyle":"round,pad=0.3","facecolor":"white","edgecolor":"#ccc"})
    fig.text(0.10, 0.095, "Notes: BCB SGS 20694 records new contracted operations; SGS 20604 records an end-of-month outstanding stock. Neither is a fiscal outlay, a net-additional-credit estimate, or an identified output impulse.", fontsize=7.3)
    fig.text(0.10, 0.061, "Full-year GDP shares use the OSU annual GDP series. Partial 2026 figures are nominal and are not annualized. Sources: BCB/Dstat; MPO, OSU 2025.", fontsize=7.3)
    for ext in ("svg", "png"):
        fig.savefig(FIGURES / f"parafiscal_credit_monitor.{ext}", dpi=300, bbox_inches="tight")
    print(f"Built {len(out)} annual/partial-year rows: 2026 concessions={last_f.bcb_20694_new_concessions_brl_mn:,.0f} R$mn, stock={last_s.bcb_20604_stock_brl_mn:,.0f} R$mn")


if __name__ == "__main__":
    main()

