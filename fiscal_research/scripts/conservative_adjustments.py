"""Partial oil-price and guarantee diagnostics. No unidentified quasi-fiscal addition."""
import hashlib
import json
import math
from pathlib import Path

import pandas as pd

import build as base
import extended_impulse as extended

DATA = base.HERE / "data/conservative_adjustments"
OUT = base.HERE / "results/conservative_adjustments"


def verify_sources():
    m = json.loads((DATA / "manifest.json").read_text())
    for year, entry in m["anp"].items():
        path = DATA / f"anp_royalties_uniao_{year}.csv"
        if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
            raise ValueError(f"ANP hash mismatch: {year}")
    for file, key in [("eia_brent_annual.xls", "eia"), ("rmgh_2025_12.pdf", "guarantees")]:
        if hashlib.sha256((DATA / file).read_bytes()).hexdigest() != m[key]["sha256"]:
            raise ValueError(f"Source hash mismatch: {file}")


def inputs():
    verify_sources()
    price = pd.read_excel(DATA / "eia_brent_annual.xls", sheet_name="Data 1", header=None)
    price = {int(d.year): float(p) for d, p in price.iloc[3:, :2].itertuples(index=False, name=None)}
    oil = {}
    for file in sorted(DATA.glob("anp_royalties_uniao_*.csv")):
        year = int(file.stem[-4:])
        frame = pd.read_csv(file, sep=";", decimal=",").dropna(how="all")
        dates = pd.to_datetime(frame.caixa, unit="D", origin="1899-12-30")
        if len(frame) != 12 or set(dates.dt.month) != set(range(1, 13)) or not (dates.dt.year == year).all():
            raise ValueError(f"Incomplete ANP cash calendar {year}")
        # Only unambiguous federal destinations. Shared funds and education/health excluded.
        oil[year] = float(frame[["comando da marinha", "mct", "fundo social"]].sum().sum()) / 1e6
    return price, oil


def calculate():
    prices, oil = inputs()
    hist = {r["year"]: r for r in base.historical()}
    ext = {r["year"]: r for r in extended.calculate()}
    rows = []
    for year in range(2010, 2026):
        if year not in hist or year-1 not in hist or year not in oil or year-1 not in oil:
            continue
        def terms(y, horizon, elasticity):
            h = hist[y]
            g = h["hp_output_gap_log_pct"]/100
            o = 100*oil[y]/(h["gdp_brl_bn"]*1000)
            ref = sum(prices[t] for t in range(y-horizon, y))/horizon
            oil_c = o*(1-(ref/prices[y])**elasticity)
            other_c = (h["rtn_net_revenue_pct"]-o)*(1-math.exp(-g))
            return o, ref, oil_c, other_c, oil_c+other_c
        for horizon in (3, 5, 10):
            for elasticity in (0., .5, 1.):
                p, c = terms(year-1, horizon, elasticity), terms(year, horizon, elasticity)
                old = hist[year]["cyc_revenue_pp"]-hist[year-1]["cyc_revenue_pp"]
                new = c[4]-p[4]
                extra = new-old
                e = ext[year]
                rows.append(dict(year=year, reference_years=horizon, price_elasticity=elasticity,
                    brent_usd=prices[year], brent_reference_usd=c[1],
                    federal_royalties_brl_mn=oil[year], oil_cycle_balance_pp=c[2],
                    oil_cycle_impulse_correction_pp=c[2]-p[2],
                    activity_only_impulse_correction_pp=old, joint_cycle_correction_pp=new,
                    increment_vs_activity_only_pp=extra, observed_impulse_pp=e["observed_pp"],
                    joint_adjusted_impulse_pp=e["observed_pp"]+new,
                    nonrec_correction_pp=e["nonrec_correction_pp"],
                    partial_structural_impulse_pp=None if e["nonrec_correction_pp"] is None else
                        e["observed_pp"]+new+e["nonrec_correction_pp"],
                    credit_scenario_addon_pp=e["credit_addon_089_pp"],
                    subsidy_scenario_addon_pp=e["subsidy_residual_scenario_addon_pp"],
                    partial_extended_scenario_pp=None if e["nonrec_correction_pp"] is None or
                        e["credit_addon_089_pp"] is None or e["subsidy_residual_scenario_addon_pp"] is None
                        else e["observed_pp"]+new+e["nonrec_correction_pp"]+
                             e["credit_addon_089_pp"]+e["subsidy_residual_scenario_addon_pp"]))
    return rows


def guarantees():
    # RMGH December 2025, tables 2 and 4, R$ million, same publication vintage.
    # Recoveries may relate to prior years and are not a measure of expected losses.
    values = [(2023, 12291.41, 7.58), (2024, 11454.57, 32.88), (2025, 11081.56, 247.47)]
    hist = {r["year"]:r for r in base.historical()}
    rows = []
    previous = None
    for year, paid, recovered in values:
        gdp = hist[year]["gdp_brl_bn"]*1000
        net = 100*(paid-recovered)/gdp
        rows.append(dict(year=year, paid_brl_mn=paid, recovered_brl_mn=recovered,
            net_cash_brl_mn=paid-recovered, net_cash_pct_gdp=net,
            change_net_cash_pp=None if previous is None else net-previous,
            additive_impulse_pp=None))
        previous = net
    return rows


def plot(rows, guarantees_rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["svg.hashsalt"] = "conservative-adjustments"
    fig, axes = plt.subplots(2, 1, figsize=(10, 7), layout="constrained")
    for horizon in (3, 5, 10):
        rs = [r for r in rows if r["reference_years"] == horizon and r["price_elasticity"] == 1.]
        axes[0].plot([r["year"] for r in rs], [r["increment_vs_activity_only_pp"] for r in rs],
                     marker="o", label=f"Referência {horizon} anos")
    axes[0].axhline(0, color="gray", lw=.8)
    axes[0].set(title="Petróleo | acréscimo ao ajuste pelo ciclo", ylabel="p.p. do PIB")
    axes[0].legend(frameon=False)
    axes[1].bar([r["year"] for r in guarantees_rows], [r["net_cash_pct_gdp"] for r in guarantees_rows],
                color="#006b75", width=.5)
    axes[1].set(title="Garantias da União | pagamentos menos recuperações", ylabel="% do PIB",
                xticks=[r["year"] for r in guarantees_rows])
    for ax in axes:
        ax.grid(axis="y", alpha=.2)
        ax.set_axisbelow(True)
    fig.supxlabel("Petróleo cobre apenas royalties federais selecionados. Garantias são fluxo de caixa e ficam fora da soma.", fontsize=9)
    fig.savefig(OUT/"diagnostics.png", dpi=140)
    fig.savefig(OUT/"diagnostics.svg", metadata={"Date":None})
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows, guarantees_rows = calculate(), guarantees()
    base.write(OUT/"oil_sensitivity.csv", rows)
    base.write(OUT/"guarantees.csv", guarantees_rows)
    plot(rows, guarantees_rows)


if __name__ == "__main__":
    main()
