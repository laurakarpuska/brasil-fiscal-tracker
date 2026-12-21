"""Annual fiscal accounting and conditional cyclical adjustment. No causal multiplier."""
from __future__ import annotations

import csv
import json
import math
import os
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "fiscal_research"
FI = ROOT / "fiscal_impulse"
RTN = ROOT / "siga_short_term/data/rtn/2026-09/rtn_monthly.csv"
BRIDGE = FI / "results/spe_annual_bridge.csv"
GDP = FI / "data/ibge/ibge_gdp_volume_sa.csv"


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def hp_trend(log_output, penalty):
    """Two-sided HP trend minimizing squared gaps plus penalty times squared second differences."""
    n = len(log_output)
    if n < 4 or penalty <= 0:
        raise ValueError("At least four observations and positive penalty required")
    d = np.diff(np.eye(n), n=2, axis=0)
    return np.linalg.solve(np.eye(n) + penalty * d.T @ d, log_output)


MONTHLY = Path(os.environ.get("FISCAL_MONTHLY_FILE", HERE / "data/monthly_2026-10/official_monthly.csv"))


def annual_inputs():
    quarters = sorted(read(GDP), key=lambda r: r["quarter"])
    keys = [r["quarter"] for r in quarters]
    if len(set(keys)) != len(keys):
        raise ValueError("Duplicate GDP quarters")
    real = np.log([float(r["gdp_volume_sa_index_1995_100"]) for r in quarters])
    monthly = defaultdict(list)
    for r in read(MONTHLY):
        monthly[int(r["month"][:4])].append(r)
    published = {int(r["year"]): r for r in read(BRIDGE)}
    spe_legacy = {int(r["period"]): r for r in read(HERE / "data/spe_2024/annual.csv")}
    result = []
    for year, months in sorted(monthly.items()):
        ix = [i for i, q in enumerate(keys) if int(q[:4]) == year]
        if len(ix) != 4 or len(months) != 12:
            continue
        if [r["month"] for r in months] != [f"{year}-{m:02d}" for m in range(1,13)]:
            raise ValueError("Incomplete monthly calendar")
        gdp = float(months[-1]["gdp_12m_brl_mn"])
        if gdp <= 0:
            raise ValueError("Nonpositive nominal GDP")
        total = lambda key: sum(float(r[key]) for r in months)
        rev, exp, above = (total(k) for k in ("net_revenue_brl_mn", "primary_expenditure_brl_mn", "primary_above_brl_mn"))
        if abs(rev-exp-above) > 0.1:
            raise ValueError(f"RTN annual mismatch {year}")
        b = published.get(year, {})
        legacy = spe_legacy.get(year)
        if b.get("spe_net_nonrecurring_pp_actual_gdp"):
            nonrec = float(b["spe_net_nonrecurring_pp_actual_gdp"])
            structural = float(b["spe_structural_pct_potential_gdp"])
            vintage = "SPE 2025 bulletin"
        elif legacy:
            nonrec = float(legacy["union_observed_pct_actual_gdp"])-float(legacy["union_recurring_pct_actual_gdp"])
            structural = float(legacy["union_structural_pct_potential_gdp"])
            vintage = "SPE 2024 workbook"
        else:
            nonrec = structural = None
            vintage = ""
        result.append(dict(year=year, indices=ix, gdp=gdp, revenue=rev, expenditure=exp,
                           above=above, below=total("bcb_primary_brl_mn"),
                           spe_nonrec=nonrec, spe_struct=structural, spe_vintage=vintage))
    return real, result


def historical(penalty=1600.0, elasticity=1.0):
    real, inputs = annual_inputs()
    # Restrict trend estimation to complete years. Incomplete current year is excluded.
    end = max(max(r["indices"]) for r in inputs) + 1
    real = real[:end]
    trend = hp_trend(real, penalty)
    rows = []
    prev = None
    for r in inputs:
        ix = r["indices"]
        gap = math.log(float(np.exp(real[ix]).sum() / np.exp(trend[ix]).sum()))
        revenue = 100 * r["revenue"] / r["gdp"]
        spending = 100 * r["expenditure"] / r["gdp"]
        below = 100 * r["below"] / r["gdp"]
        # R* = R (Y*/Y)^epsilon. Spending is assumed acyclic in this specification.
        cyc_revenue = revenue * (1 - math.exp(-elasticity * gap))
        capb = below - cyc_revenue
        struct = None if r["spe_nonrec"] is None else capb - r["spe_nonrec"]
        row = dict(year=r["year"], gdp_brl_bn=r["gdp"]/1000,
                   rtn_net_revenue_pct=revenue, rtn_spending_pct=spending,
                   rtn_primary_pct=100*r["above"]/r["gdp"], bcb_primary_pct=below,
                   bcb_minus_rtn_pp=below-100*r["above"]/r["gdp"],
                   hp_output_gap_log_pct=100*gap, cyc_revenue_pp=cyc_revenue,
                   capb_proxy_pct_actual_gdp=capb, spe_nonrec_pp_actual_gdp=r["spe_nonrec"],
                   structural_proxy_pct_actual_gdp=struct,
                   spe_struct_pct_potential_gdp=r["spe_struct"], spe_vintage=r["spe_vintage"],
                   raw_impulse_pp=None, capb_impulse_pp=None, spending_contribution_pp=None,
                   revenue_contribution_pp=None, structural_proxy_impulse_pp=None)
        if prev is not None and prev["year"] == row["year"] - 1:
            row.update(raw_impulse_pp=prev["bcb_primary_pct"]-below,
                       capb_impulse_pp=prev["capb_proxy_pct_actual_gdp"]-capb,
                       spending_contribution_pp=spending-prev["rtn_spending_pct"],
                       revenue_contribution_pp=prev["rtn_net_revenue_pct"]-revenue)
            if struct is not None and prev["structural_proxy_pct_actual_gdp"] is not None and prev["spe_vintage"] == row["spe_vintage"]:
                row["structural_proxy_impulse_pp"] = prev["structural_proxy_pct_actual_gdp"]-struct
        rows.append(row)
        prev = row
    return rows


def bridge_2027():
    """Scenario differences in R$ bn. Approved revenue/spending split remains partly unidentified."""
    inputs = {r["scenario"]: r for r in read(HERE / "data/scenarios_2027.csv")}
    def val(name, col):
        return float(inputs[name][col]) if inputs[name][col] else None
    rows = []
    def add(start, end, revenue, spending_effect, other, total, note):
        if abs(sum(v for v in (revenue, spending_effect, other) if v is not None) - total) > 1e-7:
            raise ValueError("Bridge does not close")
        rows.append(dict(start=start, end=end, revenue_effect_brl_bn=revenue,
                         spending_effect_brl_bn=spending_effect, unallocated_effect_brl_bn=other,
                         change_primary_brl_bn=total, note=note))
    p = val("PLOA", "primary_brl_bn")
    approved = val("Congress", "primary_brl_bn")
    # Net revenue revision reported by Senate; remainder cannot be assigned to spending alone.
    net = budget_anchors()["net_revenue_revision_vs_ploa"]
    add("PLOA", "Congress", net, None, approved-p-net, approved-p,
        "Net revenue revision from Senate; residual includes spending/other changes; no detailed split verified")
    for scenario in ("IFI", "Internal"):
        target = val(scenario, "primary_brl_bn")
        rev = val(scenario, "net_revenue_brl_bn") - val("PLOA", "net_revenue_brl_bn")
        exp = val("PLOA", "spending_brl_bn") - val(scenario, "spending_brl_bn")
        add("PLOA", scenario, rev, exp, target-p-rev-exp, target-p,
            "Scenario totals; internal spending is residual in November vintage" if scenario == "Internal" else "IFI versus proposal; selected aggregate differences, not causal effects")
        add("Congress", scenario, None, None, target-approved, target-approved,
            "Difference unallocated pending approved detailed revenue and expenditure tables")
    return rows


def forecast_impulse():
    rows = []
    for r in read(HERE / "data/internal_baseline.csv"):
        y = float(r["gdp_brl_bn"])
        revenue = float(r["net_revenue_brl_bn"])
        expenditure = float(r["spending_brl_bn"])
        balance = float(r["primary_brl_bn"])
        if abs(revenue - expenditure - balance) > 1e-6:
            raise ValueError("Internal baseline does not close")
        row = dict(year=int(r["year"]), gdp_brl_bn=y, net_revenue_pct=100*revenue/y,
                   spending_pct=100*expenditure/y, primary_pct=100*balance/y,
                   raw_impulse_pp=None, expenditure_contribution_pp=None, revenue_contribution_pp=None)
        if rows:
            p = rows[-1]
            row.update(raw_impulse_pp=p["primary_pct"]-row["primary_pct"],
                       expenditure_contribution_pp=row["spending_pct"]-p["spending_pct"],
                       revenue_contribution_pp=p["net_revenue_pct"]-row["net_revenue_pct"])
        rows.append(row)
    return rows


def credit_sensitivity():
    """Illustrative demand exposure to changes in a narrow credit flow, separate from fiscal totals."""
    flow = defaultdict(dict)
    for r in read(FI / "data/bcb_sgs_20694_concessions.csv"):
        year, month = map(int, r["date"][:7].split("-"))
        if month in flow[year]:
            raise ValueError("Duplicate credit month")
        flow[year][month] = float(r["value_brl_mn"])
    nominal = {int(r["year"]): float(r["gdp_brl_mn"]) for r in read(BRIDGE)}
    rows = []
    for year in sorted(flow):
        if set(flow[year]) != set(range(1, 13)) or year not in nominal:
            continue
        if set(flow.get(year-1, {})) != set(range(1, 13)) or year-1 not in nominal:
            continue
        current = 100*sum(flow[year].values())/nominal[year]
        previous = 100*sum(flow[year-1].values())/nominal[year-1]
        for additionality in (0, 0.25, 0.5, 1):
            for multiplier in (0, 0.5, 1):
                rows.append(dict(year=year, credit_flow_pct_gdp=current,
                    change_flow_share_pp=current-previous,
                    assumed_additionality=additionality, assumed_demand_coefficient=multiplier,
                    illustrative_demand_change_pp=(current-previous)*additionality*multiplier,
                    status="assumption only; contracted BNDES investment credit, not disbursements"))
    return rows


def measures_inventory():
    """Preserve source text and leave unverified quantitative fields empty."""
    packages = {r["ID"]: r for r in read_semicolon(ROOT / "tracker/pacotes.csv")}
    events = defaultdict(list)
    for r in read_semicolon(ROOT / "tracker/historico.csv"):
        events[r["id_medida"]].append(r["data"])
    current_status = {
        "M044": ("LDO approved by Congress; sent for sanction as of 17 Dec", "https://www12.senado.leg.br/noticias/materias/2026/12/17/congresso-nacional-aprova-orcamento-2027"),
        **{k: ("PLP 299 converted into LC 239/2026; provision-level impact requires verification",
               "https://www12.senado.leg.br/orcamento/documentos/outros/ni_pec_ajuste_fiscal") for k in ("M050","M051","M052","M053")}
    }
    rows = []
    for r in read_semicolon(ROOT / "tracker/medidas.csv"):
        package = packages[r["id_pacote"]]
        dates = sorted(events[r["id_medida"]])
        rows.append(dict(measure_id=r["id_medida"], package_id=r["id_pacote"],
                         measure=r["medida"], package_date=package["Data"],
                         latest_recorded_event=dates[-1] if dates else "",
                         original_description=r["proposta_original"],
                         recorded_status=r["resultado_politico_ou_regra"],
                         announcement_date="", expected_implementation_date="",
                         legal_regulatory_status=current_status.get(r["id_medida"], ("unverified since tracker cutoff", ""))[0],
                         legal_status_source=current_status.get(r["id_medida"], ("", ""))[1],
                         original_impact_brl_bn="", revised_impact_brl_bn="",
                         realized_impact_brl_bn="", implementation_date="",
                         recurrence="unverified", structural_impact_brl_bn="", demand_impact="unverified",
                         estimate_method="", implementation_risks="unverified", source=f"tracker/medidas.csv#{r['id_medida']}",
                         accounting_treatment="unverified; do not aggregate"))
    return rows


def read_semicolon(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def budget_comparison():
    baseline = read(HERE / "data/internal_baseline.csv")
    prior = float(baseline[0]["primary_brl_bn"])/float(baseline[0]["gdp_brl_bn"])*100
    # Common denominator for comparison only, not the official budget's GDP vintage.
    y = float(baseline[1]["gdp_brl_bn"])
    return [dict(scenario=r["scenario"], primary_brl_bn=float(r["primary_brl_bn"]),
                 common_gdp_brl_bn=y, primary_pct_common_gdp=100*float(r["primary_brl_bn"])/y,
                 raw_impulse_vs_internal_2026_pp=prior-100*float(r["primary_brl_bn"])/y,
                 status=r["status"]) for r in read(HERE / "data/scenarios_2027.csv")]


def dashboard(hist):
    import html
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = HERE / "results"
    plt.rcParams["svg.hashsalt"] = "brazil-fiscal-research"
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot([r["year"] for r in hist], [r["bcb_primary_pct"] for r in hist],
            label="Primary balance (BCB)", color="#234c72")
    ax.plot([r["year"] for r in hist], [r["capb_proxy_pct_actual_gdp"] for r in hist],
            label="Cycle-adjusted proxy", color="#bf592b")
    ax.axhline(0, color="grey", linewidth=0.7)
    ax.set(ylabel="% of actual GDP", title="Central government primary balance")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / "primary_balance.svg", metadata={"Date": None})
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for vintage in ("SPE 2024 workbook", "SPE 2025 bulletin"):
        subset = [r for r in published_spe() if r["frequency"] == "annual" and r["vintage"] == vintage]
        ax.plot([int(r["period"]) for r in subset], [r["structural_pct_potential_gdp"] for r in subset],
                marker=".", label=vintage)
    ax.axhline(0, color="grey", linewidth=0.7)
    ax.set(ylabel="% of potential GDP", title="Published SPE structural primary balance")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / "spe_structural.svg", metadata={"Date": None})
    plt.close(fig)
    recent = [r for r in hist if r["year"] >= 2010 and r["raw_impulse_pp"] is not None]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    x = np.arange(len(recent))
    ax.bar(x-0.25, [r["raw_impulse_pp"] for r in recent], width=.25, label="BCB raw")
    ax.bar(x, [r["capb_impulse_pp"] for r in recent], width=.25, label="Cycle-adjusted proxy")
    ax.bar(x+0.25, [r["spending_contribution_pp"]+r["revenue_contribution_pp"] for r in recent],
           width=.25, label="RTN raw")
    ax.set_xticks(x, [str(r["year"]) for r in recent], rotation=45)
    ax.axhline(0, color="grey", linewidth=.7)
    ax.set(ylabel="pp of GDP, positive = expansion", title="Annual balance-change impulse")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / "impulse.svg", metadata={"Date": None})
    plt.close(fig)
    def table(rows, columns):
        header = "".join("<th>"+html.escape(label)+"</th>" for _,label in columns)
        body = ""
        for r in rows:
            cells = []
            for key,_ in columns:
                v = r[key]
                cells.append("<td>"+(f"{v:.2f}" if isinstance(v,float) else html.escape(str(v) if v is not None else "—"))+"</td>")
            body += "<tr>"+"".join(cells)+"</tr>"
        return "<table><thead><tr>"+header+"</tr></thead><tbody>"+body+"</tbody></table>"
    page = """<!doctype html><html lang="en"><meta charset="utf-8"><title>Brazil fiscal research</title>
<style>body{font:16px system-ui;max-width:980px;margin:2rem auto;padding:0 1rem;color:#203246}img{width:100%}table{border-collapse:collapse;width:100%}th,td{text-align:right;padding:.5rem;border-bottom:1px solid #ddd}th:first-child,td:first-child{text-align:left}p{line-height:1.5}</style>
<h1>Brazil fiscal research</h1><p>Annual accounting through 2025. Positive impulse indicates a widening deficit or narrowing surplus. The HP-based adjustment is a conditional proxy.</p>
<h2>Underlying position</h2><img src="primary_balance.svg" alt="Primary balance and cycle-adjusted proxy">
<h2>Published structural balance</h2><img src="spe_structural.svg" alt="SPE structural balance by vintage">
<h2>Fiscal impulse</h2><img src="impulse.svg" alt="Annual impulse benchmarks">
<h2>2027 scenarios</h2><p>Common GDP denominator uses the November internal vintage. Congress figures are the approved text as reported on 17 December, subject to sanction at that date.</p>"""
    page += table(budget_comparison(), [("scenario","Scenario"),("primary_brl_bn","Primary R$bn"),
                    ("primary_pct_common_gdp","% common GDP"),("raw_impulse_vs_internal_2026_pp","Raw impulse pp")])
    page += "<h2>Recent historical estimates</h2>"
    page += table(hist[-5:], [("year","Year"),("bcb_primary_pct","Primary %"),
                    ("capb_proxy_pct_actual_gdp","Cycle-adjusted %"),("raw_impulse_pp","Raw impulse"),
                    ("capb_impulse_pp","Adjusted impulse")])
    page += "<p>Credit sensitivity and structural proxies are separate from these impulse measures. See the methodology and CSV outputs for scope and assumptions.</p></html>"
    (out / "dashboard.html").write_text(page, encoding="utf-8")


def budget_anchors():
    return {r["item"]: float(r["brl_bn"]) for r in read(HERE / "data/budget_2027_anchors.csv")}


def budget_risks():
    """Mechanical revenue shortfalls against congressional budget, with exclusions fixed."""
    congress = next(r for r in read(HERE / "data/scenarios_2027.csv") if r["scenario"] == "Congress")
    primary = float(congress["primary_brl_bn"])
    anchors = budget_anchors()
    exclusions, target, tolerance = (anchors[k] for k in ("total_exclusions", "target_center", "tolerance"))
    return [dict(revenue_shortfall_brl_bn=shortfall, integral_primary_brl_bn=primary-shortfall,
                 assumed_exclusions_brl_bn=exclusions, target_primary_brl_bn=primary-shortfall+exclusions,
                 margin_vs_target_center_brl_bn=primary-shortfall+exclusions-target,
                 margin_vs_lower_band_brl_bn=primary-shortfall+exclusions-(target-tolerance),
                 status="illustrative; fixed spending and exclusions; no behavioral response")
            for shortfall in (0, 20, 40, 60, 80)]


def quarterly_rolling():
    """Quarter-end rolling-year changes, using matched 12-month windows."""
    data = {r["month"]: r for r in read(MONTHLY)}
    def window(year, quarter):
        end = year*12 + quarter*3 - 1
        return [f"{i//12:04d}-{i%12+1:02d}" for i in range(end-11, end+1)]
    def values(months):
        if any(m not in data for m in months):
            return None
        y = float(data[months[-1]]["gdp_12m_brl_mn"])
        r, g, b = (sum(float(data[m][key]) for m in months) for key in
                    ("net_revenue_brl_mn", "primary_expenditure_brl_mn", "bcb_primary_brl_mn"))
        if y <= 0:
            return None
        return 100*r/y, 100*g/y, 100*b/y
    rows = []
    for year in range(2010, max(int(m[:4]) for m in data)+1):
        for quarter in range(1, 5):
            now = values(window(year, quarter))
            before = values(window(year-1, quarter))
            if now is None or before is None:
                continue
            r, g, b = now
            pr, pg, pb = before
            rows.append(dict(quarter=f"{year}Q{quarter}", rtn_balance_12m_pct=r-g,
                bcb_balance_12m_pct=b, rtn_impulse_yoy_pp=(g-pg)+(pr-r),
                bcb_impulse_yoy_pp=pb-b, spending_contribution_pp=g-pg,
                revenue_contribution_pp=pr-r,
                status="rolling 12 months versus previous 12 months; not quarterly flow"))
    return rows


def forecast_cycle_scenarios():
    """Conditional CAPB impulse, with hypothetical gaps and no one-off adjustment."""
    r0, r1 = forecast_impulse()
    rows = []
    for gap0 in (-.01, 0, .01):
        for change in (-.01, 0, .01):
            for elasticity in (.8, 1, 1.2):
                cyc0 = r0["net_revenue_pct"]*(1-math.exp(-elasticity*gap0))
                cyc1 = r1["net_revenue_pct"]*(1-math.exp(-elasticity*(gap0+change)))
                rows.append(dict(gap_2026_log_pct=100*gap0, gap_change_2027_pp=100*change,
                    revenue_elasticity=elasticity, raw_impulse_pp=r1["raw_impulse_pp"],
                    conditional_capb_impulse_pp=r1["raw_impulse_pp"] + cyc1-cyc0,
                    status="illustrative gap assumptions; no spending cyclicality or one-offs"))
    return rows


def recent_monthly():
    data = {r["month"]: r for r in read(MONTHLY)}
    keys = sorted(data)
    def window(months):
        y = float(data[months[-1]]["gdp_12m_brl_mn"])
        return [100*sum(float(data[m][key]) for m in months)/y for key in
                ("net_revenue_brl_mn", "primary_expenditure_brl_mn", "bcb_primary_brl_mn")]
    rows = []
    for i in range(23, len(keys)):
        if keys[i] < "2023-01":
            continue
        r,g,b = window(keys[i-11:i+1])
        pr,pg,pb = window(keys[i-23:i-11])
        rows.append(dict(month=keys[i], rtn_balance_12m_pct=r-g, bcb_balance_12m_pct=b,
            rtn_impulse_yoy_pp=g-pg+pr-r, bcb_impulse_yoy_pp=pb-b,
            spending_contribution_pp=g-pg, revenue_contribution_pp=pr-r))
    return rows


def measure_estimates():
    """Extracted amounts retain their original type and horizon. No aggregate is implied."""
    inventory = {r["measure_id"] for r in measures_inventory()}
    rows = read(HERE / "data/measure_estimates.csv")
    for r in rows:
        if r["measure_id"] not in inventory:
            raise ValueError("Unknown measure ID")
        if float(r["magnitude_brl_bn"]) < 0:
            raise ValueError("Magnitude must be nonnegative; direction is encoded in impact_type")
    return rows


def published_spe():
    """Published union measures with separate vintages and within-vintage changes."""
    result = []
    for frequency in ("annual", "quarterly"):
        data = read(HERE / f"data/spe_2024/{frequency}.csv")
        lookup = {r["period"]: r for r in data}
        for r in data:
            period = r["period"]
            prior = str(int(period)-1) if frequency == "annual" else str(int(period[:4])-1)+period[4:]
            p = lookup.get(prior)
            observed = float(r["union_observed_pct_actual_gdp"])
            recurring = float(r["union_recurring_pct_actual_gdp"])
            structural = float(r["union_structural_pct_potential_gdp"])
            result.append(dict(vintage="SPE 2024 workbook", frequency=frequency, period=period,
                observed_pct_actual_gdp=observed, recurring_pct_actual_gdp=recurring,
                structural_pct_potential_gdp=structural, nonrec_pp_actual_gdp=observed-recurring,
                structural_change_yoy_pp_potential_gdp=structural-float(p["union_structural_pct_potential_gdp"]) if p else None))
    recent = read(FI / "data/spe/2026-11/spe_published_recent.csv")
    for i,r in enumerate(recent):
        structural = float(r["structural_pct_potential_gdp"])
        result.append(dict(vintage="SPE 2025 bulletin", frequency="annual", period=r["year"],
            observed_pct_actual_gdp=float(r["observed_pct_actual_gdp"]),
            recurring_pct_actual_gdp=float(r["recurring_pct_actual_gdp"]),
            structural_pct_potential_gdp=structural,
            nonrec_pp_actual_gdp=float(r["observed_pct_actual_gdp"])-float(r["recurring_pct_actual_gdp"]),
            structural_change_yoy_pp_potential_gdp=structural-float(recent[i-1]["structural_pct_potential_gdp"]) if i else None))
    return result


def main():
    hist = historical()
    write(HERE / "results/historical.csv", hist)
    write(HERE / "results/spe_published.csv", published_spe())
    sensitivity = []
    for penalty in (400, 1600, 6400):
        for elasticity in (0.8, 1.0, 1.2):
            for r in historical(penalty, elasticity):
                sensitivity.append(dict(penalty=penalty, revenue_elasticity=elasticity,
                                        year=r["year"], gap_log_pct=r["hp_output_gap_log_pct"],
                                        capb_pct=r["capb_proxy_pct_actual_gdp"],
                                        capb_impulse_pp=r["capb_impulse_pp"]))
    write(HERE / "results/cycle_sensitivity.csv", sensitivity)
    write(HERE / "results/bridge_2027.csv", bridge_2027())
    write(HERE / "results/internal_impulse.csv", forecast_impulse())
    write(HERE / "results/quarterly_rolling.csv", quarterly_rolling())
    write(HERE / "results/recent_monthly.csv", recent_monthly())
    write(HERE / "results/forecast_cycle_scenarios.csv", forecast_cycle_scenarios())
    write(HERE / "results/credit_sensitivity.csv", credit_sensitivity())
    write(HERE / "results/measures_inventory.csv", measures_inventory())
    write(HERE / "results/measure_estimates.csv", measure_estimates())
    write(HERE / "results/package_register.csv", read(HERE / "data/package_measures.csv"))
    write(HERE / "results/budget_comparison.csv", budget_comparison())
    write(HERE / "results/budget_risks.csv", budget_risks())
    dashboard(hist)
    checks = dict(years=len(hist), first=hist[0]["year"], last=hist[-1]["year"],
                  max_rtn_impulse_identity_error=max(abs(
                      (hist[i-1]["rtn_primary_pct"]-r["rtn_primary_pct"]) -
                      (r["spending_contribution_pp"]+r["revenue_contribution_pp"]))
                      for i,r in enumerate(hist) if i),
                  forecast_bridge_rows=len(bridge_2027()),
                  structural_years=[r["year"] for r in hist if r["structural_proxy_pct_actual_gdp"] is not None])
    (HERE / "results/validation.json").write_text(json.dumps(checks, indent=2)+"\n")


if __name__ == "__main__":
    main()
