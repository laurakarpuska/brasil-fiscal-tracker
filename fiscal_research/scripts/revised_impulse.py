"""Reconcile fiscal impulse to RTN composition and a separately estimated cycle."""
import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path

import build as base

HERE = base.HERE
DATA = HERE / "data/impulse_components"
OUT = HERE / "results/revised_impulse"
REV = {
    "rfb": "rfb_administered_revenue_brl_mn",
    "tax_incentives": "tax_incentives_signed_brl_mn",
    "rgps_collection": "rgps_net_collection_brl_mn",
    "non_rfb": "non_rfb_revenue_brl_mn",
    "transfers": "revenue_sharing_brl_mn",
}
EXP = {
    "rgps_benefits": "rgps_benefits_brl_mn",
    "personnel": "personnel_brl_mn",
    "other_mandatory": "other_mandatory_expenditure_brl_mn",
    "executive_programmable": "executive_expenditure_subject_to_programming_brl_mn",
}


def component_months():
    manifest = json.loads((DATA / "manifest.json").read_text())
    for filename, digest in manifest["files"].items():
        if hashlib.sha256((DATA / filename).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Component snapshot hash mismatch: {filename}")
    def index(path):
        rows = base.read(path)
        result = {r["month"]: r for r in rows}
        if len(result) != len(rows):
            raise ValueError("Duplicate month")
        return result
    components = index(DATA / "rtn_components_monthly.csv")
    transfers = index(DATA / "rtn_transfers_monthly.csv")
    headline = index(base.MONTHLY)
    if not (components.keys() == transfers.keys() == headline.keys()):
        raise ValueError("Component and headline calendars differ")
    rows = {}
    for month, h in headline.items():
        raw = components[month] | transfers[month]
        if any(raw[k] == "" for k in (*REV.values(), *EXP.values())):
            raise ValueError(f"Missing published component: {month}")
        r = {f"rev_{k}": float(raw[v]) * (-1 if k == "transfers" else 1)
             for k, v in REV.items()}
        r.update({f"exp_{k}": float(raw[v]) for k, v in EXP.items()})
        revenue = float(h["net_revenue_brl_mn"])
        spending = float(h["primary_expenditure_brl_mn"])
        if abs(sum(r[f"rev_{k}"] for k in REV) - revenue) > 0.01:
            raise ValueError(f"Revenue components fail reconciliation: {month}")
        if abs(sum(r[f"exp_{k}"] for k in EXP) - spending) > 0.01:
            raise ValueError(f"Spending components fail reconciliation: {month}")
        rows[month] = r | {"bcb": float(h["bcb_primary_brl_mn"]),
                           "rtn": revenue-spending,
                           "gdp_12m": float(h["gdp_12m_brl_mn"])}
    return rows


def window(months, keys):
    if not keys:
        raise ValueError("Empty period")
    fields = [*(f"rev_{k}" for k in REV), *(f"exp_{k}" for k in EXP), "bcb", "rtn"]
    gdp = months[keys[-1]]["gdp_12m"]
    if gdp <= 0:
        raise ValueError("Nonpositive GDP")
    values = {k: 100 * sum(months[m][k] for m in keys) / gdp for k in fields}
    values["wedge"] = values["bcb"] - values["rtn"]
    return values


def decompose(previous, current, cyc_previous=None, cyc_current=None):
    # Positive values indicate expansion. The BCB minus RTN wedge enters with a minus sign.
    out = {f"exp_{k}": current[f"exp_{k}"]-previous[f"exp_{k}"] for k in EXP}
    out.update({f"rev_{k}": previous[f"rev_{k}"]-current[f"rev_{k}"] for k in REV})
    out["reconciliation"] = previous["wedge"]-current["wedge"]
    out["raw_impulse"] = previous["bcb"]-current["bcb"]
    if abs(sum(out[k] for k in out if k != "raw_impulse")-out["raw_impulse"]) > 1e-7:
        raise ValueError("Impulse decomposition does not close")
    if (cyc_previous is None) != (cyc_current is None):
        raise ValueError("Both cyclical estimates are required")
    out["cycle_adjustment"] = None if cyc_previous is None else cyc_current-cyc_previous
    out["adjusted_impulse"] = None if cyc_previous is None else out["raw_impulse"]+out["cycle_adjustment"]
    return out


def annual():
    months = component_months()
    hist = base.historical()
    result = []
    for p, r in zip(hist, hist[1:]):
        if r["year"] != p["year"]+1:
            raise ValueError("Annual gap")
        def year_window(year):
            return window(months, [f"{year}-{m:02d}" for m in range(1, 13)])
        row = decompose(year_window(p["year"]), year_window(r["year"]),
                        p["cyc_revenue_pp"], r["cyc_revenue_pp"])
        if abs(row["adjusted_impulse"]-r["capb_impulse_pp"]) > 1e-7:
            raise ValueError("Adjusted impulse differs from baseline")
        result.append({"year": r["year"], **row})
    return result


def rolling():
    months = component_months()
    keys = sorted(months)
    serial = [int(k[:4])*12+int(k[5:])-1 for k in keys]
    if serial != list(range(serial[0], serial[-1]+1)):
        raise ValueError("Monthly calendar gap")
    result = []
    for i in range(23, len(keys)):
        if keys[i] < "2023-01":
            continue
        p = window(months, keys[i-23:i-11])
        r = window(months, keys[i-11:i+1])
        result.append({"month": keys[i], **decompose(p, r)})
    return result


def credit_scenarios():
    """Separate illustrative change in credit intensity, using the same GDP vintage."""
    months = component_months()
    flows = defaultdict(dict)
    for row in base.read(base.FI / "data/bcb_sgs_20694_concessions.csv"):
        year, month = map(int, row["date"][:7].split("-"))
        if month in flows[year]:
            raise ValueError("Duplicate credit month")
        flows[year][month] = float(row["value_brl_mn"])
    shares = {}
    for year, values in sorted(flows.items()):
        if set(values) != set(range(1, 13)) or f"{year}-12" not in months:
            continue
        shares[year] = 100 * sum(values.values()) / months[f"{year}-12"]["gdp_12m"]
    rows = []
    for year, share in shares.items():
        if year-1 not in shares:
            continue
        change = share - shares[year-1]
        for additionality in (0, 0.25, 0.5, 1):
            for coefficient in (0, 0.5, 1):
                rows.append(dict(year=year, credit_flow_pct_gdp=share,
                    change_flow_share_pp=change, assumed_additionality=additionality,
                    assumed_demand_coefficient=coefficient,
                    illustrative_demand_change_pp=change*additionality*coefficient))
    return rows


def charts(rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"svg.hashsalt": "revised-fiscal-impulse", "font.size": 10})
    years = [r["year"] for r in rows]
    fig, ax = plt.subplots(figsize=(11, 4.8), layout="constrained")
    ax.axhline(0, color="#667085", lw=0.8)
    ax.plot(years, [r["raw_impulse"] for r in rows], color="#8593a4", label="BCB observado", lw=1.7)
    ax.plot(years, [r["adjusted_impulse"] for r in rows], color="#006b75", label="Ajustado pelo ciclo (proxy)", lw=2.2)
    ax.set(title="Impulso fiscal do governo central", ylabel="p.p. do PIB | positivo = expansionista")
    ax.grid(axis="y", alpha=.2)
    ax.legend(loc="upper left", frameon=False)
    fig.savefig(OUT / "historical_impulse.svg", metadata={"Date": None})
    plt.close(fig)
    legacy = {int(r["year"]): r for r in base.read(base.FI / "results/bfdi_annual.csv")}
    overlap = [r for r in rows if r["year"] in legacy and legacy[r["year"]]["bfdi_broad_support_impulse_pp"]]
    fig, ax = plt.subplots(figsize=(11, 4.8), layout="constrained")
    x = [r["year"] for r in overlap]
    ax.plot(x, [float(legacy[y]["bfdi_broad_support_impulse_pp"]) for y in x],
            color="#b46c32", label="BFDI anterior (vintage próprio)", lw=1.6)
    ax.plot(x, [r["adjusted_impulse"] for r in overlap], color="#006b75",
            label="Impulso ajustado pelo ciclo (proxy)", lw=2)
    ax.axhline(0, color="#667085", lw=.8)
    ax.set(title="Comparação de medidas com conceitos distintos", ylabel="p.p. do PIB")
    ax.legend(loc="upper left", frameon=False)
    ax.grid(axis="y", alpha=.2)
    fig.savefig(OUT / "legacy_comparison.svg", metadata={"Date": None})
    plt.close(fig)
    recent = [r for r in rows if r["year"] >= 2015]
    groups = [("Despesa", list(f"exp_{k}" for k in EXP), "#007a87"),
              ("Receita líquida", list(f"rev_{k}" for k in REV), "#df8b36"),
              ("Conciliação BCB–RTN", ["reconciliation"], "#8b7da8"),
              ("Ciclo", ["cycle_adjustment"], "#6d9b53")]
    fig, ax = plt.subplots(figsize=(11, 4.8), layout="constrained")
    x = [r["year"] for r in recent]
    pos = [0.] * len(x)
    neg = [0.] * len(x)
    for label, keys, color in groups:
        vals = [sum(r[k] for k in keys) for r in recent]
        bottom = [pos[i] if v >= 0 else neg[i] for i,v in enumerate(vals)]
        ax.bar(x, vals, bottom=bottom, color=color, label=label)
        for i,v in enumerate(vals):
            if v >= 0: pos[i] += v
            else: neg[i] += v
    ax.plot(x, [r["adjusted_impulse"] for r in recent], "k.-", label="Total ajustado", lw=1.1)
    ax.axhline(0, color="#667085", lw=.8)
    ax.set(title="Composição do impulso ajustado", ylabel="p.p. do PIB", xticks=x)
    ax.legend(ncol=3, frameon=False, loc="upper left")
    ax.grid(axis="y", alpha=.2)
    fig.savefig(OUT / "composition.svg", metadata={"Date": None})
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    a = annual()
    base.write(OUT / "annual.csv", a)
    base.write(OUT / "rolling_unadjusted.csv", rolling())
    charts(a)
    # Keep the pre-existing credit scenarios separate from fiscal accounting.
    base.write(OUT / "credit_scenarios.csv", credit_scenarios())
    print(f"Reconciled {len(a)} annual observations")


if __name__ == "__main__":
    main()
