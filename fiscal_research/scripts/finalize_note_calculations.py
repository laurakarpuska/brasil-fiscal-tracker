"""Reproduce the five-question note's numerical checks using archived vintages."""
import argparse
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESEARCH = ROOT / "fiscal_research"
DEBT = ROOT / "primario_e_divida"
INPUT = RESEARCH / "data/note_2027_audit_inputs.json"
OUTPUT = RESEARCH / "results/note_2027_audit.json"


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def require_close(a, b, tolerance=1e-7):
    if not math.isclose(a, b, rel_tol=0, abs_tol=tolerance):
        raise ValueError(f"Accounting check failed: {a} versus {b}")


def calculate():
    inputs = json.loads(INPUT.read_text(encoding="utf-8"))
    baseline = read_csv(RESEARCH / "data/internal_baseline.csv")
    b26, b27 = [{k: float(v) for k, v in r.items()} for r in baseline]
    for b in (b26, b27):
        require_close(b["net_revenue_brl_bn"] - b["spending_brl_bn"], b["primary_brl_bn"])
    y26, y27 = b26["gdp_brl_bn"], b27["gdp_brl_bn"]
    s26, s27 = b26["primary_brl_bn"] / y26, b27["primary_brl_bn"] / y27
    raw27 = 100 * (s26 - s27)
    revenue = 100 * (b26["net_revenue_brl_bn"] / y26 - b27["net_revenue_brl_bn"] / y27)
    spending = 100 * (b27["spending_brl_bn"] / y27 - b26["spending_brl_bn"] / y26)
    require_close(raw27, revenue + spending)

    # Q1. Matched 12-month windows, with BCB nominal GDP for each endpoint.
    monthly = {r["month"]: r for r in read_csv(RESEARCH / "data/monthly_2026-10/official_monthly.csv")}
    def window(end_year):
        months = [f"{end_year-1}-{m:02d}" for m in (11, 12)]
        months += [f"{end_year}-{m:02d}" for m in range(1, 11)]
        gdp = float(monthly[months[-1]]["gdp_12m_brl_mn"])
        return sum(float(monthly[m]["bcb_primary_brl_mn"]) for m in months) / gdp
    observed26 = 100 * (window(2025) - window(2026))
    event = [{"returned_brl_bn": v, "conditional_impulse_pp": observed26 + 100 * v * 1000 /
              float(monthly["2026-10"]["gdp_12m_brl_mn"])} for v in (12.8, 13.6)]

    # Q2. The structural proxy and credit responses have different coverage.
    oil = next(r for r in read_csv(RESEARCH / "results/conservative_adjustments/oil_sensitivity.csv")
               if r["year"] == "2025" and r["reference_years"] == "5" and r["price_elasticity"] == "1.0")
    extended = next(r for r in read_csv(RESEARCH / "results/extended_impulse/annual_bridge.csv")
                    if r["year"] == "2025")
    structural = float(oil["partial_structural_impulse_pp"])
    credit_high = float(oil["credit_scenario_addon_pp"])
    credit_low = float(extended["bndes_flow_change_pp"]) * 0.46
    subsidy = float(oil["subsidy_scenario_addon_pp"])
    cycle_grid = []
    for gap in inputs["cycle_gap_2026_log"]:
        for change in inputs["cycle_gap_change"]:
            for elasticity in inputs["revenue_elasticities"]:
                c26 = 100 * b26["net_revenue_brl_bn"] / y26 * (1 - math.exp(-elasticity * gap))
                c27 = 100 * b27["net_revenue_brl_bn"] / y27 * (1 - math.exp(-elasticity * (gap + change)))
                cycle_grid.append({"gap_2026_log": gap, "gap_change": change, "elasticity": elasticity,
                                   "conditional_capb_impulse_pp": raw27 + c27 - c26})

    # Q3. Reuse the archived debt model; no new debt forecast is estimated.
    debt_row = read_csv(DEBT / "data/results/annual_results.csv")[0]
    assumptions = read_csv(DEBT / "data/inputs/assumptions.csv")[0]
    d0 = inputs["debt_opening_ratio"]
    g = float(assumptions["nominal_gdp_growth"])
    f = inputs["debt_other_flows"]
    debt_grid = []
    for model, key in (("constant_cost", "constant_nominal_cost"), ("curve", "curve_nominal_cost")):
        rate = float(assumptions[key])
        central_star = ((1 + rate) / (1 + g) - 1) * d0 + f
        archived = float(debt_row["simple_stabilizing_primary_ratio" if model == "constant_cost"
                                  else "curve_stabilizing_primary_ratio"])
        require_close(central_star, archived)
        for di in inputs["sensitivity_cost_shift"]:
            for dg in inputs["sensitivity_growth_shift"]:
                star = ((1 + rate + di) / (1 + g + dg) - 1) * d0 + f
                debt_grid.append({"model": model, "nominal_cost": rate + di,
                                  "nominal_growth": g + dg, "stabilizing_primary_pct": 100 * star})
    targets = read_csv(DEBT / "data/results/constant_primary_targets.csv")
    targets_2030 = [{"model": r["model"], "primary_pct": 100 * float(r["constant_primary_surplus_ratio"])}
                    for r in targets if r["target_year"] == "2030"
                    and abs(float(r["target_debt_ratio"]) - d0) < 1e-8
                    and r["statistic"] in ("deterministic", "p50")]

    # Q4. Use the autografo's integral balance, retaining the older vintage.
    a = inputs["autografo"]
    old = inputs["previous_congress"]
    require_close(a["primary"] + a["exclusions"], a["compliance_primary"])
    require_close(old["primary"] + old["exclusions"], old["compliance_primary"])
    scenarios = {r["scenario"]: float(r["primary_brl_bn"])
                 for r in read_csv(RESEARCH / "data/scenarios_2027.csv")}
    scenarios["Congress_previous"] = scenarios.pop("Congress")
    scenarios["Autografo"] = a["primary"]
    budget = [{"scenario": k, "primary_brl_bn": v, "primary_pct_common_gdp": 100 * v / y27,
               "raw_impulse_pp": 100 * (s26 - v / y27),
               "gap_to_autografo_brl_bn": v - a["primary"]} for k, v in scenarios.items()]
    risks = [{"revenue_shortfall_brl_bn": v, "integral_primary_brl_bn": a["primary"] - v,
              "compliance_primary_brl_bn": a["compliance_primary"] - v,
              "margin_to_center_brl_bn": a["compliance_primary"] - v - a["target"],
              "margin_to_lower_band_brl_bn": a["compliance_primary"] - v - (a["target"] - a["tolerance"])}
             for v in inputs["shortfalls_brl_bn"]]
    # Aggregate arithmetic only. The internal spending figure is a residual,
    # so these differences are not identified policy measures.
    bridge_revenue = a["net_revenue"] - b27["net_revenue_brl_bn"]
    bridge_spending = b27["spending_brl_bn"] - a["net_spending"]
    bridge_adjustments = -a["other_adjustments"]
    require_close(bridge_revenue + bridge_spending + bridge_adjustments,
                  a["primary"] - b27["primary_brl_bn"])
    # Q5. PAF's primary anchor is unknown. Only relative changes are identified.
    paf = inputs["paf_2027"]
    financing = [{"scenario": k, "primary_brl_bn": v,
                  "extra_need_vs_autografo_brl_bn": a["primary"] - v,
                  "illustrative_need_if_paf_uses_autografo_brl_bn":
                      paf["net_financing_rounded"] + a["primary"] - v}
                 for k, v in scenarios.items() if k != "Congress_previous"]
    return {
        "units": "BRL bn, percent of GDP, or percentage points as named",
        "q1": {"observed_2026_oct_rolling_pp": observed26, "court_return_sensitivity": event},
        "q2": {"observed_2025_pp": float(extended["observed_pp"]),
               "cycle_adjusted_2025_pp": float(extended["activity_adjusted_pp"]),
               "partial_structural_2025_pp": structural, "credit_addons_pp": [credit_low, credit_high],
               "partial_structural_plus_credit_pp": [structural + credit_low, structural + credit_high],
               "residual_subsidy_scenario_pp": subsidy,
               "conditional_2027_cycle_grid": cycle_grid,
               "structural_2026_2027": None},
        "q3": {"opening_debt_pct": 100 * d0, "stabilization_grid": debt_grid,
               "constant_primary_to_2030_opening_ratio": targets_2030},
        "q4": {"internal_raw_impulse_pp": raw27, "internal_revenue_contribution_pp": revenue,
               "internal_spending_contribution_pp": spending, "scenarios": budget,
               "provisional_aggregate_bridge_autografo_minus_internal": {
                   "net_revenue_difference_brl_bn": bridge_revenue,
                   "spending_difference_brl_bn": bridge_spending,
                   "autografo_other_adjustments_brl_bn": bridge_adjustments,
                   "status": "Arithmetic comparison only; internal spending is residual and cash/accrual mapping is unverified."},
               "revenue_shortfalls_fixed_spending_exclusions": risks,
               "autografo_minus_internal_brl_bn": a["primary"] - b27["primary_brl_bn"]},
        "q5": {"official_net_financing_rounded_brl_bn": paf["net_financing_rounded"],
               "official_primary_anchor": None, "conditional_financing": financing,
               "actual_market_issuance_forecast": None}
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Check archived output without writing")
    args = parser.parse_args()
    result = json.dumps(calculate(), ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text(encoding="utf-8") != result:
            raise SystemExit("Archived output differs. Rebuild and review the changes.")
    else:
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_text(result, encoding="utf-8")


if __name__ == "__main__":
    main()
