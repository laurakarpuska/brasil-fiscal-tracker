"""Conditional structural estimates, budget revisions and PAF financing bridge."""
import argparse
import csv
import itertools
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data/closure_20261228.json"
OUTPUT = ROOT / "results/closure_20261228.json"


def close(a, b, tolerance=1e-8):
    if not math.isclose(a, b, abs_tol=tolerance, rel_tol=0):
        raise ValueError(f"Accounting mismatch: {a} != {b}")


def calculate():
    d = json.loads(INPUT.read_text(encoding="utf-8"))
    with (ROOT / "data/internal_baseline.csv").open(encoding="utf-8") as f:
        baseline = {int(r["year"]): {k: float(v) for k, v in r.items()}
                    for r in csv.DictReader(f)}
    h = d["history_2025"]
    b26, b27 = baseline[2026], baseline[2027]
    for b in (b26, b27):
        close(b["net_revenue_brl_bn"] - b["spending_brl_bn"], b["primary_brl_bn"])
    g26 = sum(d["gap_2026_quarters_pct"]) / 4
    q4 = d["gap_2026_quarters_pct"][-1]
    step = (d["gap_endpoint_2028q2_pct"] - q4) / 6
    g27 = sum(q4 + step * i for i in range(1, 5)) / 4
    raw26 = h["primary_pct"] - 100 * b26["primary_brl_bn"] / b26["gdp_brl_bn"]
    raw27 = 100 * (b26["primary_brl_bn"] / b26["gdp_brl_bn"]
                   - b27["primary_brl_bn"] / b27["gdp_brl_bn"])

    def structural(prices, elasticity, event, shift26, shift27, oil_elasticity):
        hist = d["brent_history"]
        price26, price27 = prices
        refs = [h["brent_reference"], sum(hist) / 5,
                sum(hist[1:] + [price26]) / 5]
        oils = [h["selected_royalties_bn"],
                h["selected_royalties_bn"] * price26 / h["brent"],
                h["selected_royalties_bn"] * price27 / h["brent"]]
        gdp = [h["gdp"], b26["gdp_brl_bn"], b27["gdp_brl_bn"]]
        revenues = [h["net_revenue_pct"], 100 * b26["net_revenue_brl_bn"] / gdp[1],
                    100 * b27["net_revenue_brl_bn"] / gdp[2]]
        gaps = [h["gap_log_pct"], g26 + shift26, g27 + shift26 + shift27]
        oil_prices = [h["brent"], price26, price27]
        oil_share = [100 * oil / y for oil, y in zip(oils, gdp)]
        activity = [(r - o) * (1 - math.exp(-elasticity * gap / 100))
                    for r, o, gap in zip(revenues, oil_share, gaps)]
        commodity = [o * (1 - (ref / price) ** oil_elasticity)
                     for o, ref, price in zip(oil_share, refs, oil_prices)]
        cycle = [a + c for a, c in zip(activity, commodity)]
        nonrec = [h["nonrec_pct"], h["nonrec_pct"] + 100 * event / gdp[1],
                  h["nonrec_pct"]]
        rows = []
        for i, raw in ((1, raw26), (2, raw27)):
            dc = activity[i] - activity[i-1]
            do = commodity[i] - commodity[i-1]
            dn = nonrec[i] - nonrec[i-1]
            rows.append({"year": 2025+i, "observed_impulse_pp": raw,
                         "activity_correction_pp": dc, "oil_correction_pp": do,
                         "nonrec_correction_pp": dn,
                         "cycle_only_impulse_pp": raw+dc,
                         "partial_structural_impulse_pp": raw+dc+do+dn})
        return rows

    central = structural(d["brent_scenarios"]["year_ahead_illustration"], 1, 12.8, 0, 0, 1)
    grid = []
    for (name, prices), e, event, shift26, shift27, oil_e in itertools.product(
            d["brent_scenarios"].items(), d["elasticities"], d["court_return_bn"],
            d["gap_shift_2026_pp"], d["gap_change_shift_2027_pp"], (0, 1)):
        grid.append({"oil_scenario": name, "revenue_elasticity": e,
                     "court_return_bn": event, "gap_shift_2026_pp": shift26,
                     "gap_change_shift_2027_pp": shift27, "oil_elasticity": oil_e,
                     "results": structural(prices, e, event, shift26, shift27, oil_e)})
    ranges = {}
    extrema = {}
    for i, year in enumerate((2026, 2027)):
        values = [r["results"][i]["partial_structural_impulse_pp"] for r in grid]
        ranges[str(year)] = [min(values), max(values)]
        extrema[str(year)] = [
            {k: v for k, v in grid[values.index(bound)].items() if k != "results"}
            for bound in ranges[str(year)]
        ]

    p, a, rev = d["ploa"], d["autografo"], d["revenue_revisions"]
    internal = b27["primary_brl_bn"]
    internal_rev = b27["net_revenue_brl_bn"]
    internal_spend = b27["spending_brl_bn"]
    revision = {"revenue": a["revenue"]-p["revenue"],
                "spending": p["spending"]-a["spending"],
                "adjustments": p["adjustments"]-a["adjustments"],
                "rounding": (a["primary"]-p["primary"]) -
                            ((a["revenue"]-p["revenue"]) + (p["spending"]-a["spending"])
                             + (p["adjustments"]-a["adjustments"]))}
    ploa_internal = {"revenue": p["revenue"]-internal_rev,
                     "spending": internal_spend-p["spending"],
                     "adjustments": -p["adjustments"]}
    ploa_internal["rounding"] = p["primary"]-internal-sum(ploa_internal.values())
    close(sum(revision.values()), a["primary"]-p["primary"])
    close(sum(ploa_internal.values()), p["primary"]-internal)
    close((a["primary"]-p["primary"])+(p["primary"]-internal), a["primary"]-internal)
    spending_changes = {k: a[k]-p[k] for k in ("rgps", "personnel", "other_mandatory", "discretionary")}
    spending_rounding = a["spending"]-p["spending"]-sum(spending_changes.values())
    close(rev["second_gross"]-rev["second_transfers"], rev["second_net"])
    paf = d["paf"]
    close(paf["debt_maturities"]+paf["guarantees"]+paf["other_expenses"]-paf["resources"], paf["net_need"])
    close(paf["domestic_market"]+paf["external"]+paf["bcb_charges"], paf["debt_maturities"])
    # The report cites PLOA flows. Its primary is a proxy, not an explicit PAF assumption.
    financing = [{"scenario": name, "primary": primary,
                  "net_need_if_paf_primary_equals_ploa": paf["net_need"]+p["primary"]-primary,
                  "extra_vs_autografo": a["primary"]-primary}
                 for name, primary in (("PLOA", p["primary"]), ("autografo", a["primary"]),
                                       ("internal_November", internal), ("IFI_October", -86.1))]
    return {"units": "R$bn and percentage points of GDP",
            "structural": {"gap_2026_pct": g26, "gap_2027_pct": g27,
                           "central_conditional": central, "scenario_range": ranges,
                           "grid_count": len(grid), "extreme_assumptions": extrema,
                           "unidentified": "Other nonrecurring items, commodity exposures and cash/perimeter changes"},
            "budget": {"autografo_minus_ploa": revision, "ploa_minus_internal": ploa_internal,
                       "spending_changes_autografo_minus_ploa": spending_changes,
                       "spending_rounding": spending_rounding,
                       "revenue_revisions_gross": rev["first_gross"]+rev["second_gross"],
                       "revenue_revisions_net": rev["first_net"]+rev["second_net"],
                       "net_revision_unreconciled": a["revenue"]-p["revenue"]-rev["first_net"]-rev["second_net"],
                       "total_primary_gap": a["primary"]-internal},
            "paf": {"official": paf, "explicit_primary": None,
                    "conditional_other_net_flows_if_ploa": paf["other_expenses"]-paf["resources"]+p["primary"],
                    "scenarios": financing}}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = json.dumps(calculate(), ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    if args.check:
        if OUTPUT.read_text(encoding="utf-8") != result:
            raise SystemExit("Archived output differs")
    else:
        OUTPUT.write_text(result, encoding="utf-8")


if __name__ == "__main__":
    main()
