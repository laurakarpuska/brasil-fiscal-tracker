#!/usr/bin/env python3
"""Compare October primary previews and conditional sensitivities; do not refit models."""
import argparse
import csv
import hashlib
import io
import json
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path

D = Decimal
ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "data/reference/october_primary_previews_2026-11-23"
FILES = {
    "siga_revenue": ROOT / "data/siga_direct/revenue_2026/monthly.csv",
    "siga_expense": ROOT / "data/siga_direct/multiyear_2026-11-23/monthly.csv",
    "rtn": ROOT / "data/rtn/2026-09/rtn_monthly.csv",
    "rtn_paid": ROOT / "data/rtn/2026-09/rtn_value_paid_monthly.csv",
    "rtn_reconciliation": ROOT / "data/rtn/2026-09/reconciliation_monthly.csv",
    "bcb": ROOT / "data/bcb/bcb_monthly.csv",
    "primary_forecasts": ROOT / "data/regression_siga_direct/2026-11-23/forecasts.csv",
    "nominal_debt_forecasts": ROOT / "data/forecast_nominal_debt/2026-11-23/forecasts.csv",
    "debt_bridges": ROOT / "data/forecast_nominal_debt/2026-11-23/debt_bridge_components.csv",
    "external_previews": REFERENCE / "parsed_previews.json",
    "external_manifest": REFERENCE / "manifest.json",
}


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def number(value):
    if value in (None, ""):
        raise ValueError("A missing value is not zero")
    result = D(value)
    if not result.is_finite():
        raise ValueError("Non-finite monetary value")
    return result


def calendar_months(target, start_offset, end_offset):
    parsed = date.fromisoformat(target + "-01")
    month = parsed.year * 12 + parsed.month - 1
    return [f"{k // 12:04d}-{k % 12 + 1:02d}" for k in range(month + start_offset, month + end_offset + 1)]


def by_month(rows):
    result = {r["month"]: r for r in rows}
    if len(result) != len(rows):
        raise ValueError("Duplicate calendar month")
    return result


def exactly_one(rows, **criteria):
    matches = [r for r in rows if all(r.get(k) == v for k, v in criteria.items())]
    if len(matches) != 1:
        raise ValueError(f"Expected one record for {criteria}, found {len(matches)}")
    return matches[0]


def load_inputs():
    inputs, provenance = {}, {}
    for name, path in FILES.items():
        raw = path.read_bytes()
        provenance[name] = {"file": str(path.resolve()), "sha256": sha256(raw), "bytes": len(raw)}
        inputs[name] = json.loads(raw) if path.suffix == ".json" else list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    manifest = inputs["external_manifest"]
    if manifest["status"] != "complete":
        raise ValueError("External reference bundle must be complete")
    for record in manifest["sources"] + manifest["outputs"]:
        raw = (REFERENCE / record["file"]).read_bytes()
        if sha256(raw) != record["sha256"] or len(raw) != record["bytes"]:
            raise ValueError(f"External source/output hash mismatch: {record['file']}")
    parsed = inputs["external_previews"]
    if parsed["status"] != "external_previews_not_official_outcomes" or parsed["unit"] != "BRL_billion":
        raise ValueError("External inputs must retain their forecast status and billion-BRL unit")
    return inputs, provenance


def spread_comparison(inputs, target):
    data = {name: by_month(inputs[name]) for name in ("siga_revenue", "siga_expense", "rtn", "rtn_paid", "rtn_reconciliation")}
    optional = ("rtn_gross_revenue_brl_million", "rtn_effective_expenditure_plus_sharing_brl_million",
                "rtn_paid_expenditure_plus_sharing_brl_million", "rtn_primary_above_line_brl_million",
                "rtn_primary_below_line_brl_million", "siga_revenue_minus_rtn_gross_brl_million_inferred",
                "siga_expense_minus_rtn_paid_plus_sharing_brl_million_inferred",
                "rtn_effective_minus_paid_expenditure_plus_sharing_brl_million",
                "spread_minus_rtn_above_line_brl_million_inferred", "spread_minus_rtn_below_line_brl_million_inferred")
    result = []
    for month in sorted(data["siga_revenue"]):
        if month[:4] != target[:4] or month > target:
            continue
        revenue = data["siga_revenue"][month]
        expense = data["siga_expense"][month]
        r = number(revenue["primary_net_brl_inferred"]) / D(1_000_000)
        e = number(expense["primary_cash_brl"]) / D(1_000_000)
        record = {"month": month, "siga_primary_revenue_brl_million_inferred": r,
                  "siga_primary_expense_broad_brl_million_inferred": e,
                  "siga_raw_spread_brl_million_inferred": r-e,
                  "siga_unit": "BRL_inferred", "revenue_closing_status": revenue["closing_status"],
                  "expense_coverage": expense["coverage"], "official_rtn_available": month in data["rtn"],
                  **{key: None for key in optional}}
        if month in data["rtn"]:
            rtn, paid, recon = (data[name][month] for name in ("rtn", "rtn_paid", "rtn_reconciliation"))
            gross = number(rtn["gross_revenue_brl_mn"])
            effective = number(rtn["primary_expenditure_brl_mn"]) + number(rtn["revenue_sharing_brl_mn"])
            paid_total = number(paid["primary_expenditure_paid_brl_mn"]) + number(paid["revenue_sharing_paid_brl_mn"])
            above = number(rtn["primary_balance_above_line_brl_mn"])
            below = number(recon["primary_balance_below_line_brl_mn"])
            record.update(dict(zip(optional, (gross, effective, paid_total, above, below, r-gross, e-paid_total,
                                              effective-paid_total, r-e-above, r-e-below))))
        result.append(record)
    exactly_one(result, month=target)
    return result


def bridge_inputs(inputs, target):
    bcb, rtn = by_month(inputs["bcb"]), by_month(inputs["rtn"])
    prior11, prior12 = calendar_months(target, -11, -1), calendar_months(target, -12, -1)
    previous = prior11[-1]
    gdp = number(bcb[target]["gdp_12m_brl_million"])
    prior_gdp = number(bcb[previous]["gdp_12m_brl_million"])
    y_previous = number(bcb[previous]["gc_primary_balance_12m_pct_gdp"])
    r11 = sum(number(rtn[m]["primary_balance_above_line_brl_mn"]) for m in prior11)
    r12 = sum(number(rtn[m]["primary_balance_above_line_brl_mn"]) for m in prior12)
    b11 = sum(number(bcb[m]["gc_primary_balance_brl_million"]) for m in prior11)
    s_previous = D(100)*r12/prior_gdp
    frozen = exactly_one(inputs["primary_forecasts"], month=target, target="primary", model="persistence")
    if number(frozen["predicted_balance_12m_pct_gdp"]) != y_previous:
        raise ValueError("Frozen primary benchmark differs from BCB lagged ratio")
    return {"previous_month": previous, "prior11_months": prior11, "prior12_months": prior12,
            "gdp_current_brl_million": gdp, "gdp_previous_brl_million": prior_gdp,
            "rtn_prior11_primary_brl_million": r11, "rtn_prior12_primary_brl_million": r12,
            "bcb_prior11_primary_brl_million": b11, "bcb_prior_primary12m_pct_gdp": y_previous,
            "rtn_prior_primary12m_pct_gdp": s_previous, "previous_bcb_minus_rtn_gap_pp": y_previous-s_previous,
            "bcb_primary_benchmark_monthly_brl_million": y_previous*gdp/D(100)-b11,
            "published_bcb_ratio_rounding_unit_pp": D("0.01"),
            "monthly_equivalent_half_rounding_unit_brl_million": gdp*D("0.005")/D(100)}


def rtn_bridge(monthly_rtn_forecast, base):
    """Existing gap-persistence benchmark; external input is a monthly forecast."""
    gdp = base["gdp_current_brl_million"]
    rolling = base["rtn_prior11_primary_brl_million"] + monthly_rtn_forecast
    s_current = D(100)*rolling/gdp
    y_current = s_current + base["previous_bcb_minus_rtn_gap_pp"]
    monthly = y_current*gdp/D(100)-base["bcb_prior11_primary_brl_million"]
    increment = monthly-base["bcb_primary_benchmark_monthly_brl_million"]
    return {"rtn_monthly_primary_forecast_brl_million": monthly_rtn_forecast,
            "rtn_primary12m_nominal_current_brl_million": rolling, "rtn_primary12m_pct_gdp": s_current,
            "bcb_primary12m_pct_gdp_scenario": y_current, "bcb_monthly_primary_brl_million_scenario": monthly,
            "bcb_primary_improvement_vs_persistence_brl_million": increment,
            "bcb_primary_improvement_vs_persistence_pp": D(100)*increment/gdp}


def scenario_records(inputs, target, base):
    parsed, manifest = inputs["external_previews"], inputs["external_manifest"]
    if parsed["reference_month"] != target or manifest["reference_month"] != target:
        raise ValueError("External preview month differs from the requested target")
    sources = {r["id"]: r for r in manifest["sources"]}
    columns = ("source_urls", "publication_date_html", "publication_date_pdf", "publication_month", "source_data_extraction_date")
    scenarios = [{"scenario": "rtn_50_sensitivity", "input_status": "illustrative_scenario_not_external_forecast",
                  "source_id": "user_sensitivity", "source_reported_precision_brl_million": None,
                  **{k: None for k in columns}, **rtn_bridge(D(50_000), base)}]
    for preview_id in ("ipea_october_2026", "conof_october_2026"):
        preview = exactly_one(parsed["previews"], id=preview_id)
        if preview["scope"] != "Governo Central" or "above-the-line" not in preview["accounting_concept"].lower():
            raise ValueError("External primary preview must retain Government Central above-line scope")
        record = {"scenario": preview_id, "input_status": "external_preliminary_forecast_not_observation",
                  "source_id": preview_id, "source_reported_precision_brl_million": D(100),
                  **{k: preview.get(k) for k in columns},
                  **rtn_bridge(number(preview["monthly_primary_surplus_brl_billion"])*D(1000), base)}
        record["source_urls"] = " | ".join(sources[k]["url"] for k in preview["source_ids"])
        scenarios.append(record)
    return [{"month": target, "input_concept": "RTN_style_above_line_monthly_primary",
             "mapping": "BCB_RTN_rolling12m_ratio_gap_persistence", **r} for r in scenarios]


def sensitivities(inputs, target, scenarios, base):
    direct = {"scenario": "direct_bcb_primary_50_sensitivity", "input_status": "illustrative_scenario_not_external_forecast",
              "input_concept": "BCB_below_line_monthly_primary", "mapping": "direct_BCB_primary_assumption",
              "bcb_monthly_primary_brl_million_scenario": D(50_000),
              "bcb_primary_improvement_vs_persistence_brl_million": D(50_000)-base["bcb_primary_benchmark_monthly_brl_million"]}
    result = []
    for scenario in [*scenarios, direct]:
        increment = scenario["bcb_primary_improvement_vs_persistence_brl_million"]
        pp = D(100)*increment/base["gdp_current_brl_million"]
        for scope in ("gc", "spc"):
            nominal = exactly_one(inputs["nominal_debt_forecasts"], month=target, scope=scope, target="nominal", model="ar1_siga")
            bridges = {model: exactly_one(inputs["debt_bridges"], phase="forecast", month=target, scope=scope, model=model)
                       for model in ("bridge_zero", "bridge_fx")}
            n = number(nominal["predicted_pct_gdp"])
            n_month = number(bridges["bridge_zero"]["predicted_nominal_balance_monthly_brl_million"])
            for row in bridges.values():
                if number(row["gdp_brl_million"]) != base["gdp_current_brl_million"] or number(row["predicted_nominal_balance_12m_pct_gdp"]) != n:
                    raise ValueError("Frozen bridge denominator or nominal forecast differs from its source")
            record = {"month": target, "scenario": scenario["scenario"], "input_status": scenario["input_status"],
                      "input_concept": scenario["input_concept"], "mapping": scenario["mapping"], "scope": scope,
                      "gc_primary_monthly_scenario_brl_million": scenario["bcb_monthly_primary_brl_million_scenario"],
                      "gc_primary_monthly_benchmark_brl_million": base["bcb_primary_benchmark_monthly_brl_million"],
                      "primary_increment_brl_million": increment, "nominal_improvement_debt_reduction_pp": pp,
                      "nominal_balance12m_pct_gdp_baseline": n, "nominal_balance12m_pct_gdp_scenario": n+pp,
                      "nominal_balance_monthly_brl_million_baseline": n_month,
                      "nominal_balance_monthly_brl_million_scenario": n_month+increment}
            for model, row in bridges.items():
                ratio, stock = number(row["predicted_debt_pct_gdp"]), number(row["predicted_stock_brl_million"])
                record.update({f"{model}_debt_pct_gdp_baseline": ratio, f"{model}_debt_pct_gdp_scenario": ratio-pp,
                               f"{model}_debt_stock_brl_million_baseline": stock, f"{model}_debt_stock_brl_million_scenario": stock-increment,
                               f"{model}_adjustment_brl_million_held_fixed": number(row["predicted_adjustment_brl_million"])})
            result.append(record)
    return result


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def run(args):
    destination = Path(args.out)
    if destination.exists():
        raise ValueError("Output directory must be new; frozen results are not overwritten")
    inputs, provenance = load_inputs()
    if args.as_of != inputs["external_previews"]["as_of_date"] or args.as_of != inputs["external_manifest"]["as_of_date"]:
        raise ValueError("Cutoff must match the preserved external reference bundle")
    for name in ("primary_forecasts", "nominal_debt_forecasts"):
        if any(row["as_of"] != args.as_of for row in inputs[name]):
            raise ValueError("Frozen forecast cutoff differs from the requested cutoff")
    spread = spread_comparison(inputs, args.month)
    base = bridge_inputs(inputs, args.month)
    scenarios = scenario_records(inputs, args.month, base)
    sensitivity = sensitivities(inputs, args.month, scenarios, base)
    historical = [r for r in spread if r["official_rtn_available"]]
    metrics = {}
    for key in ("siga_revenue_minus_rtn_gross_brl_million_inferred", "siga_expense_minus_rtn_paid_plus_sharing_brl_million_inferred",
                "spread_minus_rtn_above_line_brl_million_inferred", "spread_minus_rtn_below_line_brl_million_inferred"):
        values = [r[key] for r in historical]
        metrics[key] = {"n": len(values), "minimum": min(values), "maximum": max(values), "mean": sum(values)/D(len(values))}
    summary = {
        "analysis": "External October primary previews, descriptive Siga comparison and mechanical nominal/debt sensitivity",
        "reference_month": args.month, "as_of": args.as_of, "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "external_forecasts_and_conditional_scenarios_not_observations", "new_regression_estimated": False,
        "mean_spread_correction_applied": False, "frozen_forecasts_modified": False,
        "main_external_scenario": "ipea_october_2026", "source_precision_brl_billion": "0.1",
        "bridge_model": "Existing RTN bridge_gap_persistence benchmark; previous gap is held in percentage points",
        "bridge_equation": "y_BCB,t=y_BCB,t-1+S_RTN,t-S_RTN,t-1; S_RTN=100*sum12(nominal-current monthly primary)/GDP4382",
        "bridge_inputs": base, "rtn_bridge_scenarios": scenarios,
        "siga_spread_historical_metrics_descriptive_only": metrics,
        "siga_october_raw_spread": exactly_one(spread, month=args.month),
        "sensitivity_identity": "delta nominal monthly=delta primary; delta nominal12m_pct=100*delta primary/GDP; delta debt stock=-delta primary; delta debt_pct=-100*delta primary/GDP",
        "assumptions": [
            "The primary baseline is the frozen BCB persistence benchmark; nominal AR1+Siga was estimated independently. The sensitivity combines them under fixed implied interest, not a jointly estimated fiscal model.",
            "Nominal interest, GDP and each bridge stock-flow adjustment remain fixed. GC primary improvement passes one-for-one to consolidated primary while regional and enterprise balances remain unchanged.",
            "Direct debt AR1 forecasts remain unchanged; only explicit accounting bridges receive the mechanical primary shock.",
            "RTN inputs 50, 51.9 and 52 billion are above-line scenarios; the separate direct_BCB_primary_50_sensitivity assumes 50 billion below the line and is a different input concept.",
        ],
        "limitations": [
            "External Ipea/Conof amounts are preliminary forecasts, not observed BCB outcomes. Their administrative data overlap; proximity is not independent validation.",
            "Only the external October monthly number enters the bridge. Earlier flows use the frozen nominal-current RTN series. External accumulated real-price amounts are not used.",
            "Siga revenue resembles RTN revenue before sharing; broad EOF expenditure already includes transfers. No second subtraction of transfers is made. Remaining scope/payment/classification differences are not harmonized.",
            "Nine observed 2026 months provide a descriptive check only. No regression or mean-gap correction is estimated from that comparison.",
            "Siga currency scale remains inferred and monthly closing was not captured. November partial is excluded.",
            "The external monthly source is rounded to 0.1 billion and official BCB ratios to 0.01 percentage point. Detailed machine precision is arithmetic precision, not forecast accuracy.",
            "Bridge history and frozen models use revised data, not historical publication vintages. This scenario is not newly backtested or independently validated as a forecasting model.",
            "Ipea webpage date 17 November and PDF date 18 November are both preserved. Conof extraction is 10 November; its exact publication day and Ipea Siafi extraction date were not established.",
        ],
        "sources": provenance, "external_reference_sources": inputs["external_manifest"]["sources"],
        "implementation_sha256": sha256(Path(__file__).read_bytes()),
    }
    for name, path in FILES.items():
        if sha256(path.read_bytes()) != provenance[name]["sha256"]:
            raise ValueError(f"Input changed while processing: {name}")
    destination.mkdir(parents=True, exist_ok=False)
    outputs = (("siga_rtn_spread_comparison.csv", spread), ("rtn_bcb_primary_bridge.csv", scenarios),
               ("nominal_debt_sensitivity.csv", sensitivity))
    for name, rows in outputs:
        write_csv(destination/name, rows)
    summary["outputs"] = [{"file": name, "rows": len(rows), "sha256": sha256((destination/name).read_bytes())} for name, rows in outputs]
    (destination/"summary.json").write_text(json.dumps(summary, default=str, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--month", default="2026-10")
    parser.add_argument("--as-of", default="2026-11-23")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    try:
        result = run(args)
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(1, f"Error: {exc}\n")
    print(json.dumps({"reference_month": result["reference_month"], "main_external_scenario": result["main_external_scenario"], "outputs": result["outputs"]}))


if __name__ == "__main__":
    main()
