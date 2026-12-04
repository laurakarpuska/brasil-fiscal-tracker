#!/usr/bin/env python3
"""Build the fiscal impulse benchmark, provisional BFDI, validation and figures.

Run from the repository root:
    python fiscal_impulse/scripts/build_tracker.py
"""
from __future__ import annotations

import csv
import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "fiscal_impulse" / "data"
RESULTS = ROOT / "fiscal_impulse" / "results"
FIGURES = ROOT / "fiscal_impulse" / "figures"
RTN_FILE = ROOT / "siga_short_term/data/rtn/2026-09/rtn_monthly.csv"
BCB_FILE = ROOT / "siga_short_term/data/bcb/bcb_monthly.csv"
HEADLINE_FILE = RESULTS / "headline_monthly.csv"
BRIDGE_FILE = RESULTS / "spe_annual_bridge.csv"
OSU_FILE = DATA / "osu_subsidies_annual.csv"
OSU_CREDIT_BRIDGE_FILE = DATA / "osu_credit_methodology_bridge.csv"
BCB_LEGACY_FILE = DATA / "bcb_legacy_impulse_table_2011.csv"
SPE_IEG_ANNUAL_FILE = DATA / "spe_ieg_annual.csv"
SPE_IEG_ROLLING_FILE = DATA / "spe_ieg_rolling4q.csv"
IBGE_FILE = DATA / "ibge/ibge_gdp_volume_sa.csv"
PAF_FILE = ROOT / "PAF/data/results/primario_cenarios.csv"
SURVEY_FILE = ROOT / "siga_short_term/data/annual_forecasts/2026-11-30/bcb_survey.md"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.titlesize": 10,
    "axes.labelsize": 9,
    "figure.titlesize": 14,
    "svg.fonttype": "none",
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def read_csv(path: Path, delimiter=",") -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=delimiter))


def num(value):
    return None if value is None or value == "" else float(value)


def write_rows(path: Path, rows: list[dict], fields: list[str] | None = None):
    """CSV writer with deterministic numeric formatting and true missing values."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if fields is None:
        fields = list(rows[0]) if rows else []
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            cooked = {}
            for key in fields:
                value = row.get(key)
                if value is None:
                    cooked[key] = ""
                elif isinstance(value, (float, np.floating)):
                    cooked[key] = "" if not math.isfinite(float(value)) else f"{float(value):.8f}"
                elif isinstance(value, (int, np.integer)):
                    cooked[key] = str(int(value))
                else:
                    cooked[key] = value
            writer.writerow(cooked)


def month_index(month: str) -> int:
    year, month_number = map(int, month.split("-"))
    return 12 * year + month_number


def reproduce_headline() -> dict:
    """Independently reproduce the repository's monthly RTN headline benchmark."""
    rtn = read_csv(RTN_FILE)
    bcb = {row["month"]: row for row in read_csv(BCB_FILE)}
    saved = {row["month"]: row for row in read_csv(HEADLINE_FILE)}
    assert len({row["month"] for row in rtn}) == len(rtn)
    assert len(bcb) == len(read_csv(BCB_FILE))
    max_error = 0.0
    identity_error = 0.0
    values = {}
    generated = []
    for i, row in enumerate(rtn):
        if i:
            assert month_index(row["month"]) - month_index(rtn[i - 1]["month"]) == 1
        gross = float(row["gross_revenue_brl_mn"])
        shared = float(row["revenue_sharing_brl_mn"])
        net_revenue = float(row["net_revenue_brl_mn"])
        spending = float(row["primary_expenditure_brl_mn"])
        balance = float(row["primary_balance_above_line_brl_mn"])
        identity_error = max(identity_error, abs(gross - shared - net_revenue), abs(net_revenue - spending - balance))
        if i < 11:
            continue
        window = rtn[i - 11:i + 1]
        gdp = float(bcb[row["month"]]["gdp_12m_brl_million"])
        rev_share = 100 * sum(float(x["net_revenue_brl_mn"]) for x in window) / gdp
        exp_share = 100 * sum(float(x["primary_expenditure_brl_mn"]) for x in window) / gdp
        pb_share = 100 * sum(float(x["primary_balance_above_line_brl_mn"]) for x in window) / gdp
        assert abs(rev_share - exp_share - pb_share) < 1e-8
        m = month_index(row["month"])
        previous = values.get(m - 12)
        rev_contrib = previous["rev"] - rev_share if previous else None
        exp_contrib = exp_share - previous["exp"] if previous else None
        impulse = previous["pb"] - pb_share if previous else None
        if previous:
            assert abs(rev_contrib + exp_contrib - impulse) < 1e-8
        current = {
            "month": row["month"],
            "net_revenue_12m_pct_gdp": rev_share,
            "primary_expenditure_12m_pct_gdp": exp_share,
            "primary_balance_12m_pct_gdp": pb_share,
            "revenue_contribution_yoy_pp": rev_contrib,
            "expenditure_contribution_yoy_pp": exp_contrib,
            "headline_impulse_yoy_pp": impulse,
        }
        values[m] = {"rev": rev_share, "exp": exp_share, "pb": pb_share}
        original = saved[row["month"]]
        for key, value in current.items():
            if key == "month" or value is None:
                continue
            error = abs(value - float(original[key]))
            max_error = max(max_error, error)
        generated.append(current)
    if set(saved) != {row["month"] for row in generated}:
        raise AssertionError("Reproduced monthly coverage differs from committed output")
    if max_error > 5e-8:
        raise AssertionError(f"Headline reproduction exceeds tolerance: {max_error}")
    return {
        "observations": len(generated),
        "first_month": generated[0]["month"],
        "last_month": generated[-1]["month"],
        "max_abs_error_pp_or_ratio": max_error,
        "max_accounting_identity_error_brl_mn": identity_error,
        "tolerance": 5e-8,
        "status": "PASS",
    }


def build_annual_bfdi() -> list[dict]:
    """Build a transparent accounting proxy with a method-consistent OSU credit series."""
    osu = {int(row["year"]): row for row in read_csv(OSU_FILE)}
    credit_bridge = {int(row["year"]): row for row in read_csv(OSU_CREDIT_BRIDGE_FILE)}
    bridge = {int(row["year"]): row for row in read_csv(BRIDGE_FILE)}
    years = sorted(set(osu) & set(bridge))
    rows = []
    previous = None
    for year in years:
        source, balance_row = osu[year], bridge[year]
        gdp = float(source["gdp_brl_mn"])
        if gdp <= 0:
            raise AssertionError(f"Nonpositive OSU GDP: {year}")
        balance = float(balance_row["bcb_below_brl_mn"])
        balance_pct = 100 * balance / gdp
        published_credit_brl_mn = float(source["credit_subsidies_brl_mn"])
        published_credit_pct = 100 * published_credit_brl_mn / gdp
        if year in credit_bridge:
            comparable_credit_brl_mn = float(credit_bridge[year]["new_method_comparable_credit_subsidies_brl_mn"])
            credit_method = "new OSU method; 2020-24 values are official retroactive simulations" if year < 2025 else "new OSU method; 2025 published value"
        else:
            comparable_credit_brl_mn = published_credit_brl_mn
            credit_method = "published historical OSU method"
        comparable_credit_pct = 100 * comparable_credit_brl_mn / gdp
        financial_pct = float(source["financial_subsidies_pct_gdp"])
        tax_pct = float(source["tax_expenditures_pct_gdp"])

        # 2020 is not comparable with 2019: Appendix C begins the new-method
        # backcast in 2020. Subsequent changes use one common OSU method.
        same_method_comparison = previous is not None and year != 2020
        budgetary_impulse = None if previous is None else previous["balance_pct"] - balance_pct
        credit_change_comparable = (
            comparable_credit_pct - previous["credit_pct_comparable"]
            if same_method_comparison else None
        )
        bfdi_comparable = (
            budgetary_impulse + credit_change_comparable
            if same_method_comparison else None
        )
        credit_change_published = (
            published_credit_pct - previous["credit_pct_published"]
            if previous is not None else None
        )
        bfdi_published = (
            budgetary_impulse + credit_change_published
            if previous is not None else None
        )
        if year == 2020:
            method_note = "BFDI omitted: no method-consistent OSU credit comparison is available between 2019 and the 2020 backcast."
        elif 2021 <= year <= 2024:
            method_note = "OSU credit component uses the official hypothetical new-method simulation for 2020-24."
        elif year == 2025:
            method_note = "OSU credit component uses 2025 published new-method value and 2024 hypothetical new-method comparator."
        else:
            method_note = "OSU credit component uses published historical method."

        rows.append({
            "year": year,
            "gdp_brl_mn_osu_vintage": gdp,
            "bcb_central_primary_balance_brl_mn": balance,
            "bcb_central_primary_balance_pct_osu_gdp": balance_pct,
            "budgetary_impulse_pp_actual_gdp": budgetary_impulse,
            "credit_subsidy_published_brl_mn": published_credit_brl_mn,
            "credit_subsidy_published_pct_gdp": published_credit_pct,
            "credit_subsidy_comparable_brl_mn": comparable_credit_brl_mn,
            "credit_subsidy_comparable_pct_gdp": comparable_credit_pct,
            "credit_series_method": credit_method,
            "parafiscal_credit_support_change_pp_gdp": credit_change_comparable,
            "bfdi_broad_support_impulse_pp": bfdi_comparable,
            "parafiscal_credit_support_change_pp_gdp_published": credit_change_published,
            "bfdi_broad_support_impulse_pp_published": bfdi_published,
            "financial_subsidies_pct_gdp_excluded_overlap": financial_pct,
            "tax_expenditures_pct_gdp_excluded_overlap": tax_pct,
            "osu_total_support_footprint_pct_gdp": float(source["support_footprint_pct_gdp"]),
            "method_note": method_note,
            "scope_note": "Central-government BCB primary balance plus OSU implicit credit-subsidy equivalent; accounting proxy, not new credit flow or causal output multiplier",
        })
        previous = {
            "balance_pct": balance_pct,
            "credit_pct_comparable": comparable_credit_pct,
            "credit_pct_published": published_credit_pct,
        }
    if len(rows) != 23 or rows[0]["year"] != 2003 or rows[-1]["year"] != 2025:
        raise AssertionError("Unexpected overlapping annual coverage for BFDI")
    if rows[17]["year"] != 2020 or rows[17]["bfdi_broad_support_impulse_pp"] is not None:
        raise AssertionError("The 2019-2020 OSU method break must not be interpreted as an impulse")
    return rows


def build_bfdi_sensitivity(annual: list[dict], credit_weights=(0.0, 0.5, 1.0, 1.5)) -> list[dict]:
    """Show accounting-index sensitivity to the uncalibrated credit weight."""
    rows = []
    for observation in annual:
        budgetary = observation["budgetary_impulse_pp_actual_gdp"]
        credit = observation["parafiscal_credit_support_change_pp_gdp"]
        if budgetary is None or credit is None:
            continue
        for weight in credit_weights:
            rows.append({
                "year": observation["year"],
                "credit_weight_lambda": weight,
                "budgetary_impulse_pp": budgetary,
                "credit_support_change_pp": credit,
                "broad_support_index_pp": budgetary + weight * credit,
                "interpretation": "Accounting-weight sensitivity; not a confidence interval or causal multiplier",
            })
    return rows


def build_projection_scenarios() -> list[dict]:
    """Integrate projections while preserving source scenario and perimeter."""
    bridge = {int(row["year"]): row for row in read_csv(BRIDGE_FILE)}
    actual_2025 = float(bridge[2025]["bcb_below_calc_pct_actual_gdp"])
    text = SURVEY_FILE.read_text(encoding="utf-8-sig")
    match = re.search(r"Primary balance, central government\s*\|\s*([-0-9.]+)%\s*\|\s*([-0-9.]+)%", text)
    if not match:
        raise AssertionError("Could not parse the draft central-government baseline")
    internal = {2026: float(match.group(1)), 2027: float(match.group(2))}
    paf = read_csv(PAF_FILE, delimiter=";")
    paf_by_id = {row["id"]: row for row in paf}
    sources = [
        {"scenario_id": "BCB_actual_2025", "scenario": "BCB actual", "year": 2025, "balance": actual_2025,
         "source": "BCB below-the-line central-government result, calculated on BCB rolling GDP",
         "status": "actual", "perimeter": "central government", "comparison_group": "actual_anchor"},
        {"scenario_id": "internal_2026", "scenario": "Internal Year Ahead baseline", "year": 2026, "balance": internal[2026],
         "source": "siga_short_term/data/annual_forecasts/2026-11-30/bcb_survey.md",
         "status": "internal draft; not submitted", "perimeter": "central government", "comparison_group": "internal"},
        {"scenario_id": "internal_2027", "scenario": "Internal Year Ahead baseline", "year": 2027, "balance": internal[2027],
         "source": "siga_short_term/data/annual_forecasts/2026-11-30/bcb_survey.md",
         "status": "internal draft; not submitted", "perimeter": "central government", "comparison_group": "internal"},
    ]
    paf_specs = [
        ("IFI_2026", "IFI October 2026", "projection"),
        ("IFI_2027", "IFI October 2026", "projection"),
        ("RARDP_2026_pre", "RARDP 2026 before contingency", "projection"),
        ("RARDP_2026_apos", "RARDP 2026 after contingency", "conditional calculation"),
        ("PLOA_2027", "PLOA 2027", "budget proposal"),
    ]
    for source_id, label, status in paf_specs:
        record = paf_by_id[source_id]
        sources.append({
            "scenario_id": source_id,
            "scenario": label,
            "year": int(record["ano"]),
            "balance": float(record["primario_pct_pib"]),
            "source": f"PAF/data/results/primario_cenarios.csv ({record['source_id']})",
            "status": status,
            "perimeter": "central government; primary result integral",
            "comparison_group": "IFI" if source_id.startswith("IFI") else ("RARDP" if source_id.startswith("RARDP") else "PLOA"),
        })
    by_id = {r["scenario_id"]: r for r in sources}
    comparison = {
        "internal_2026": ("BCB_actual_2025", "actual-to-internal forecast"),
        "internal_2027": ("internal_2026", "within internal baseline"),
        "IFI_2026": ("BCB_actual_2025", "actual-to-IFI forecast"),
        "IFI_2027": ("IFI_2026", "within IFI forecast path"),
        "RARDP_2026_pre": ("BCB_actual_2025", "actual-to-RARDP forecast"),
        "RARDP_2026_apos": ("BCB_actual_2025", "actual-to-conditional RARDP calculation"),
        # PLOA 2027 has no matched 2026 PLOA projection in the source file.
    }
    out = []
    for row in sources:
        reference_id = None
        impulse = None
        comparison_type = "no matched prior-year observation in same scenario"
        if row["scenario_id"] in comparison:
            reference_id, comparison_type = comparison[row["scenario_id"]]
            impulse = by_id[reference_id]["balance"] - row["balance"]
        out.append({
            "scenario_id": row["scenario_id"],
            "scenario": row["scenario"],
            "year": row["year"],
            "primary_balance_pct_gdp": row["balance"],
            "reference_scenario_id": reference_id,
            "reference_year": None if reference_id is None else by_id[reference_id]["year"],
            "reference_balance_pct_gdp": None if reference_id is None else by_id[reference_id]["balance"],
            "raw_balance_change_impulse_pp": impulse,
            "comparison_type": comparison_type,
            "status": row["status"],
            "perimeter": row["perimeter"],
            "source": row["source"],
            "interpretation": "Positive = deficit widens or surplus narrows; unadjusted balance-change proxy, not a demand multiplier",
        })
    return out


def quarter_key(year: int, quarter: int) -> str:
    return f"{year}Q{quarter}"


def quarter_parts(key: str) -> tuple[int, int]:
    return int(key[:4]), int(key[-1])


def shift_quarter(key: str, amount: int) -> str:
    year, quarter = quarter_parts(key)
    ix = year * 4 + quarter - 1 + amount
    return f"{ix // 4}Q{ix % 4 + 1}"


def build_quarterly_panel() -> list[dict]:
    ibge = read_csv(IBGE_FILE)
    levels = {row["quarter"]: float(row["gdp_volume_sa_index_1995_100"]) for row in ibge}
    ordered = sorted(levels)
    if len(ordered) != 123 or ordered[-1] != "2026Q3":
        raise AssertionError("Unexpected IBGE quarterly GDP coverage/vintage")
    qoq, yoy = {}, {}
    for i, q in enumerate(ordered):
        if i >= 1:
            qoq[q] = 100 * math.log(levels[q] / levels[ordered[i - 1]])
        if i >= 4:
            yoy[q] = 100 * math.log(levels[q] / levels[ordered[i - 4]])
    rtn = {row["month"]: row for row in read_csv(HEADLINE_FILE)}
    bcb = {row["month"]: row for row in read_csv(BCB_FILE)}
    fiscal = {}
    for q in ordered:
        y, qn = quarter_parts(q)
        month = f"{y}-{qn * 3:02d}"
        if month not in rtn or month not in bcb:
            continue
        bcb_balance = num(bcb[month]["gc_primary_balance_12m_pct_gdp"])
        # Match the RTN headline's 12-month comparison: current rolling-year
        # primary-balance ratio minus the same quarter one year earlier.
        prev_q = shift_quarter(q, -4)
        prev_month = f"{quarter_parts(prev_q)[0]}-{quarter_parts(prev_q)[1] * 3:02d}"
        previous_bcb = num(bcb.get(prev_month, {}).get("gc_primary_balance_12m_pct_gdp"))
        rtn_value = num(rtn[month]["headline_impulse_yoy_pp"])
        if previous_bcb is not None:
            bcb_impulse = previous_bcb - bcb_balance
        else:
            bcb_impulse = None
        fiscal[q] = {"rtn": rtn_value, "bcb": bcb_impulse}
    rows = []
    for i, q in enumerate(ordered):
        rows.append({
            "quarter": q,
            "gdp_volume_sa_index_1995_100": levels[q],
            "real_gdp_growth_qoq_log_pct": qoq.get(q),
            "real_gdp_growth_yoy_log_pct": yoy.get(q),
            "rtn_headline_impulse_yoy_pp": fiscal.get(q, {}).get("rtn"),
            "bcb_central_primary_balance_impulse_yoy_pp": fiscal.get(q, {}).get("bcb"),
            "ibge_vintage": "2026-12-04 current revised SIDRA table 1621",
        })
    return rows


def build_regression_rows(panel: list[dict], outcome: str, measure: str, lag: int, exclude_covid: bool):
    y_by_q = {r["quarter"]: num(r[outcome]) for r in panel}
    fkey = "rtn_headline_impulse_yoy_pp" if measure == "RTN above-the-line" else "bcb_central_primary_balance_impulse_yoy_pp"
    f_by_q = {r["quarter"]: num(r[fkey]) for r in panel}
    out = []
    for row in panel:
        q = row["quarter"]
        y = y_by_q[q]
        lag_y = y_by_q.get(shift_quarter(q, -1))
        fiscal = f_by_q.get(shift_quarter(q, -lag))
        year, quarter = quarter_parts(q)
        covid = (year == 2020 and quarter >= 2) or (year == 2021)
        if y is None or lag_y is None or fiscal is None or (exclude_covid and covid):
            continue
        out.append({"quarter": q, "y": y, "lag_y": lag_y, "impulse": fiscal, "fiscal_source_quarter": shift_quarter(q, -lag)})
    return out


def ols_newey_west(rows: list[dict], max_lag: int = 4) -> dict:
    y = np.asarray([r["y"] for r in rows], dtype=float)
    X = np.asarray([[1.0, r["lag_y"], r["impulse"]] for r in rows], dtype=float)
    n, k = X.shape
    if n <= k:
        raise ValueError("Insufficient observations")
    xtx_inv = np.linalg.inv(X.T @ X)
    beta = xtx_inv @ X.T @ y
    resid = y - X @ beta
    meat = np.zeros((k, k))
    for t in range(n):
        xt_e = X[t] * resid[t]
        meat += np.outer(xt_e, xt_e)
    L = min(max_lag, n - 1)
    for ell in range(1, L + 1):
        weight = 1.0 - ell / (L + 1.0)
        for t in range(ell, n):
            y0, q0 = quarter_parts(rows[t]["quarter"])
            y1, q1 = quarter_parts(rows[t - ell]["quarter"])
            if (y0 - y1) * 4 + (q0 - q1) != ell:
                # COVID-excluded samples have gaps. Do not treat observations
                # several quarters apart as adjacent HAC residuals.
                continue
            left = X[t] * resid[t]
            right = X[t - ell] * resid[t - ell]
            meat += weight * (np.outer(left, right) + np.outer(right, left))
    covariance = (n / (n - k)) * xtx_inv @ meat @ xtx_inv
    se = np.sqrt(np.maximum(np.diag(covariance), 0))
    df = n - k
    t_value = beta[2] / se[2] if se[2] > 0 else math.nan
    p_value = 2 * stats.t.sf(abs(t_value), df) if math.isfinite(t_value) else math.nan
    critical = stats.t.ppf(0.975, df)
    ybar = y.mean()
    r2 = 1 - float(np.sum(resid**2) / np.sum((y - ybar)**2))
    return {
        "n": n,
        "beta_impulse": float(beta[2]),
        "hac_se_lag4": float(se[2]),
        "t_stat": float(t_value),
        "p_value": float(p_value),
        "ci95_low": float(beta[2] - critical * se[2]),
        "ci95_high": float(beta[2] + critical * se[2]),
        "beta_lagged_growth": float(beta[1]),
        "r_squared": r2,
    }


def regression_suite(panel: list[dict]) -> list[dict]:
    rows = []
    for measure in ("RTN above-the-line", "BCB below-the-line"):
        for outcome in ("real_gdp_growth_qoq_log_pct", "real_gdp_growth_yoy_log_pct"):
            for lag in (1, 2, 4):
                for exclude in (False, True):
                    sample = build_regression_rows(panel, outcome, measure, lag, exclude)
                    result = ols_newey_west(sample, max_lag=4)
                    rows.append({
                        "fiscal_measure": measure,
                        "output_outcome": "q/q seasonally adjusted log growth" if "qoq" in outcome else "year-over-year log growth",
                        "fiscal_impulse_lag_quarters": lag,
                        "covid_2020q2_2021_excluded": exclude,
                        **result,
                        "interpretation": "Predictive association only; fiscal balance changes are endogenous and not identified shocks",
                    })
    return rows


def fit_predict(train: list[dict], target: dict, include_impulse: bool) -> float:
    cols = ["lag_y", "impulse"] if include_impulse else ["lag_y"]
    y = np.asarray([r["y"] for r in train], dtype=float)
    X = np.asarray([[1.0] + [r[c] for c in cols] for r in train], dtype=float)
    xt = np.asarray([1.0] + [target[c] for c in cols], dtype=float)
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    return float(xt @ beta)


def expanding_oos(panel: list[dict], measure: str, min_train: int = 40) -> tuple[dict, list[dict]]:
    """Expanding-window one-step prediction using only a two-quarter-lagged fiscal input."""
    sample = build_regression_rows(panel, "real_gdp_growth_qoq_log_pct", measure, 2, False)
    forecasts = []
    for i in range(min_train, len(sample)):
        train = sample[:i]
        target = sample[i]
        if train[-1]["quarter"] >= target["quarter"] or target["fiscal_source_quarter"] >= target["quarter"]:
            raise AssertionError("Pseudo-OOS forecast contains future information")
        forecasts.append({
            "quarter": target["quarter"],
            "actual": target["y"],
            "ar1": fit_predict(train, target, False),
            "ar1_plus_fiscal": fit_predict(train, target, True),
            "train_n": len(train),
            "train_last_quarter": train[-1]["quarter"],
            "fiscal_source_quarter": target["fiscal_source_quarter"],
        })
    def metrics(key):
        errors = np.array([r["actual"] - r[key] for r in forecasts])
        return {"rmse": float(np.sqrt(np.mean(errors**2))), "mae": float(np.mean(np.abs(errors)))}
    summary = {
        "measure": measure,
        "first_oos_quarter": forecasts[0]["quarter"],
        "last_oos_quarter": forecasts[-1]["quarter"],
        "n_oos": len(forecasts),
        "minimum_training_observations": min_train,
        "fiscal_predictor_lag_quarters": 2,
        "ar1": metrics("ar1"),
        "ar1_plus_fiscal": metrics("ar1_plus_fiscal"),
        "fiscal_minus_ar1_rmse_pct": 100 * (metrics("ar1_plus_fiscal")["rmse"] / metrics("ar1")["rmse"] - 1),
        "first_origin_training_n": forecasts[0]["train_n"],
        "first_origin_last_training_quarter": forecasts[0]["train_last_quarter"],
        "first_origin_fiscal_source_quarter": forecasts[0]["fiscal_source_quarter"],
        "status": "expanding-window pseudo-OOS on current revised data; two-quarter fiscal lag; not a real-time vintage evaluation",
    }
    return summary, forecasts


def make_figures(annual: list[dict], projections: list[dict], regressions: list[dict]):
    FIGURES.mkdir(parents=True, exist_ok=True)
    bridge = read_csv(BRIDGE_FILE)
    # Figure 1: three measures with deliberately separate scales/concepts.
    fig, axes = plt.subplots(3, 1, figsize=(10.5, 11))
    fig.subplots_adjust(top=0.94, bottom=0.13, hspace=0.34)
    fig.suptitle("Brazil fiscal impulse: benchmark and extensions", fontweight="bold")
    years = [int(r["year"]) for r in bridge]
    bcb = [np.nan if num(r["bcb_headline_pp"]) is None else num(r["bcb_headline_pp"]) for r in bridge]
    rtn = [np.nan if num(r["rtn_headline_pp"]) is None else num(r["rtn_headline_pp"]) for r in bridge]
    ax = axes[0]
    ax.axhline(0, color="#454545", linewidth=0.8)
    ax.bar(years, bcb, color="#2B6F9C", alpha=0.84, label="BCB below-the-line")
    ax.plot(years, rtn, color="#D17C24", marker="o", markersize=2.5, linewidth=1.3, label="RTN above-the-line")
    ax.set_title("A. Raw annual balance-change benchmark")
    ax.set_ylabel("Expansion impulse (pp of actual GDP)")
    ax.legend(frameon=False, ncol=2, loc="upper left")
    ax.set_xlim(min(years)-0.8, max(years)+0.8)
    ax.grid(axis="y", color="#dddddd", linewidth=0.5)
    ax = axes[1]
    years2 = [r["year"] for r in annual if r["year"] >= 2004]
    core_rows = [r for r in annual if r["year"] >= 2004 and r["budgetary_impulse_pp_actual_gdp"] is not None]
    core = [r["budgetary_impulse_pp_actual_gdp"] for r in core_rows]
    broad = [np.nan if r["bfdi_broad_support_impulse_pp"] is None else r["bfdi_broad_support_impulse_pp"] for r in annual if r["year"] >= 2004]
    credit = [np.nan if r["parafiscal_credit_support_change_pp_gdp"] is None else r["parafiscal_credit_support_change_pp_gdp"] for r in annual if r["year"] >= 2004]
    ax.axhline(0, color="#454545", linewidth=0.8)
    ax.bar([r["year"] for r in core_rows], core, color="#2B6F9C", alpha=0.78, label="Budgetary balance change")
    ax.plot(years2, credit, color="#7A5AA6", marker="s", markersize=3, linewidth=1.2, label="Change in OSU credit-subsidy equivalent")
    ax.plot(years2, broad, color="#D17C24", marker="o", markersize=3, linewidth=1.4, label="BFDI broad-support sum")
    ax.axvline(2020, color="#555555", linestyle=":", linewidth=0.9)
    ax.set_ylim(top=10.0)
    ax.annotate("BFDI unavailable in 2020\n(OSU method break)", xy=(2020, 8.59), xytext=(2020.8, 9.55), arrowprops={"arrowstyle": "->", "color": "#555555", "lw": 0.8}, fontsize=7, ha="left", va="top", bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.9, "pad": 1.5})
    ax.set_title("B. Provisional BFDI: budgetary impulse plus credit-subsidy change")
    ax.set_ylabel("Contribution (pp of GDP)")
    ax.legend(frameon=False, ncol=2, loc="upper left")
    ax.grid(axis="y", color="#dddddd", linewidth=0.5)
    ax = axes[2]
    recent = [r for r in bridge if r["spe_stance_pp_potential_gdp"] != ""]
    years3 = [int(r["year"]) for r in recent]
    stance = [float(r["spe_stance_pp_potential_gdp"]) for r in recent]
    structural = [np.nan if num(r["spe_structural_adjustment_pp_potential_gdp"]) is None else num(r["spe_structural_adjustment_pp_potential_gdp"]) for r in recent]
    ix = np.arange(len(years3))
    width = 0.34
    ax.axhline(0, color="#454545", linewidth=0.8)
    ax.bar(ix-width/2, stance, width, color="#2B6F9C", label="SPE stance (cycle-adjusted; pp potential GDP)")
    ax.bar(ix+width/2, structural, width, color="#D17C24", label="SPE structural adjustment (pp potential GDP)")
    ax.set_xticks(ix, years3)
    ax.set_title("C. Published SPE measures — separate concepts, not spliced into BFDI")
    ax.set_ylabel("Published change (pp potential GDP)")
    ax.legend(frameon=False, ncol=1, loc="upper right")
    ax.grid(axis="y", color="#dddddd", linewidth=0.5)
    fig.text(0.01, 0.065, "Notes: Positive is expansion in A–B. Panel B is an accounting proxy, not an output multiplier; BFDI is missing in 2020 because the OSU credit method changes.", fontsize=7.2)
    fig.text(0.01, 0.038, "Sources: RTN, BCB, OSU 2025 and SPE published structural-balance estimates. OSU tax and financial benefits are shown separately and excluded from BFDI.", fontsize=7.2)
    for suffix in ("svg", "png"):
        fig.savefig(FIGURES / f"annual_impulse_benchmarks.{suffix}", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Figure 2: OSU support footprint by official category.
    osu = read_csv(OSU_FILE)
    ys = [int(r["year"]) for r in osu]
    credit_bridge = {int(r["year"]): r for r in read_csv(OSU_CREDIT_BRIDGE_FILE)}
    fin = [float(r["financial_subsidies_pct_gdp"]) for r in osu]
    cre = [
        100 * float(credit_bridge[int(r["year"])]["new_method_comparable_credit_subsidies_brl_mn"]) / float(r["gdp_brl_mn"])
        if int(r["year"]) in credit_bridge else float(r["credit_subsidies_pct_gdp"])
        for r in osu
    ]
    tax = [float(r["tax_expenditures_pct_gdp"]) for r in osu]
    fig, ax = plt.subplots(figsize=(10, 5.2))
    ax.stackplot(ys, fin, cre, tax, labels=["Financial benefits", "Credit benefits", "Tax benefits"],
                 colors=["#2B6F9C", "#7A5AA6", "#D17C24"], alpha=0.88)
    ax.axvline(2020, color="#333333", linestyle="--", linewidth=0.9)
    ax.set_title("Union subsidy footprint reported by the 2025 OSU edition", fontweight="bold")
    ax.set_ylabel("Percent of GDP")
    ax.set_xlabel("Year")
    ax.set_xlim(min(ys), max(ys))
    ax.set_ylim(bottom=-0.12)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=8))
    ax.grid(axis="y", color="#dddddd", linewidth=0.5)
    ax.legend(frameon=False, ncol=3, loc="upper left")
    fig.text(0.01, 0.005, "2003-19 uses published credit estimates; 2020-24 uses official hypothetical new-method values; 2025 is published new-method. Tax/financial categories are published. Not primary savings or new demand.", fontsize=7.5)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    for suffix in ("svg", "png"):
        fig.savefig(FIGURES / f"osu_subsidy_footprint.{suffix}", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Figure 3: central-government primary scenarios.
    show = [r for r in projections if r["scenario_id"] != "BCB_actual_2025"]
    labels = [f'{r["year"]}  {r["scenario"]}' for r in show]
    vals = [r["primary_balance_pct_gdp"] for r in show]
    colors = []
    for r in show:
        if r["scenario_id"].startswith("internal"):
            colors.append("#2B6F9C")
        elif r["scenario_id"].startswith("IFI"):
            colors.append("#D17C24")
        elif r["scenario_id"].startswith("RARDP"):
            colors.append("#7A5AA6")
        else:
            colors.append("#6C8F5A")
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    yloc = np.arange(len(show))
    ax.barh(yloc, vals, color=colors, alpha=0.88)
    ax.axvline(0, color="#333333", linewidth=0.9)
    ax.set_yticks(yloc, labels)
    ax.invert_yaxis()
    ax.set_xlabel("Primary balance (% GDP; positive = surplus)")
    ax.set_xlim(-0.78, 0.38)
    ax.set_title("Central-government primary-balance scenarios", fontweight="bold")
    ax.grid(axis="x", color="#dddddd", linewidth=0.5)
    for y, value in zip(yloc, vals):
        ax.text(0.36, y, f"{value:.2f}%", va="center", ha="right", fontsize=8, color="#333333")
    fig.text(0.01, 0.004, "Internal figures are an unsubmitted Year Ahead draft. IFI and PLOA are alternatives; RARDP after-contingency is conditional.", fontsize=8)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    for suffix in ("svg", "png"):
        fig.savefig(FIGURES / f"primary_balance_scenarios.{suffix}", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Figure 4: predictive association robustness, not causal effect.
    chosen = [r for r in regressions if r["fiscal_impulse_lag_quarters"] == 1 and not r["covid_2020q2_2021_excluded"]]
    labels, beta, low, high = [], [], [], []
    for measure in ("RTN above-the-line", "BCB below-the-line"):
        for outcome in ("q/q seasonally adjusted log growth", "year-over-year log growth"):
            r = next(x for x in chosen if x["fiscal_measure"] == measure and x["output_outcome"] == outcome)
            labels.append(("RTN" if measure.startswith("RTN") else "BCB") + " · " + ("q/q" if outcome.startswith("q/q") else "y/y"))
            beta.append(r["beta_impulse"]); low.append(r["ci95_low"]); high.append(r["ci95_high"])
    fig, ax = plt.subplots(figsize=(8, 4.6))
    x = np.arange(len(labels))
    ax.errorbar(beta, x, xerr=[np.array(beta)-np.array(low), np.array(high)-np.array(beta)],
                fmt="o", color="#2B6F9C", ecolor="#777777", capsize=3)
    ax.axvline(0, color="#333333", linewidth=0.8)
    ax.set_yticks(x, labels)
    ax.set_xlabel("OLS coefficient (pp real GDP growth per 1 pp fiscal impulse)")
    ax.set_title("Fiscal-balance changes and subsequent real GDP growth", fontweight="bold")
    ax.grid(axis="x", color="#dddddd", linewidth=0.5)
    fig.text(0.01, 0.004, "95% Newey–West intervals, 4 lags. Associational diagnostic; balance changes are not identified shocks.", fontsize=8)
    fig.tight_layout(rect=(0, 0.10, 1, 1))
    for suffix in ("svg", "png"):
        fig.savefig(FIGURES / f"predictive_associations.{suffix}", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Figure 5: published BCB legacy impulse table, retained as a historical benchmark.
    legacy = read_csv(BCB_LEGACY_FILE)
    fig, ax = plt.subplots(figsize=(8.4, 4.5))
    legacy_years = [int(r["year"]) for r in legacy]
    for field, label, color, marker in (
        ("imf_method_pp_gdp", "IMF base-year method", "#2B6F9C", "o"),
        ("oecd_method_pp_gdp", "OECD elasticity method", "#D17C24", "s"),
        ("dutch_method_pp_gdp", "Dutch moving-base method", "#7A5AA6", "^")
    ):
        ax.plot(legacy_years, [float(r[field]) for r in legacy], color=color, marker=marker, markersize=4, linewidth=1.5, label=label)
    ax.axhline(0, color="#333333", linewidth=0.8)
    ax.set_xticks(legacy_years)
    ax.tick_params(axis="x", rotation=45)
    ax.set_ylabel("Published fiscal impulse (% GDP)")
    ax.set_title("BCB legacy fiscal-impulse benchmarks, 2001–2011", fontweight="bold")
    ax.grid(axis="y", color="#dddddd", linewidth=0.5)
    ax.legend(frameon=False, ncol=1, loc="lower left")
    fig.text(0.01, 0.015, "Source: BCB Inflation Report, June 2011, Table 1. 2011 is a conditional estimate assuming 4% real GDP growth; source values are transcribed at 0.1 pp precision.", fontsize=7.2)
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    for suffix in ("svg", "png"):
        fig.savefig(FIGURES / f"bcb_2011_legacy_methods.{suffix}", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Figure 6: preserve published IEG editions instead of splicing revisions.
    ieg = read_csv(SPE_IEG_ANNUAL_FILE)
    old_vintage = [r for r in ieg if r["source_vintage"] == "IEG bulletin Dec 2025"]
    updated_vintage = [r for r in ieg if r["source_vintage"].startswith("Balanço macrofiscal")]
    fig, ax = plt.subplots(figsize=(10, 4.8))
    old_years = [int(r["year"]) for r in old_vintage]
    old_values = [float(r["impulse_pp_gdp"]) for r in old_vintage]
    updated_actual = [r for r in updated_vintage if r["status"] != "LOA-based projection"]
    updated_years = [int(r["year"]) for r in updated_actual]
    updated_values = [float(r["impulse_pp_gdp"]) for r in updated_actual]
    projected = next(r for r in updated_vintage if r["status"] == "LOA-based projection")
    proj_year, proj_value = int(projected["year"]), float(projected["impulse_pp_gdp"])
    ax.plot(old_years, old_values, color="#7C8792", marker="o", markersize=3.2, linewidth=1.1, label="IEG bulletin vintage (2002–2024)")
    ax.plot(updated_years, updated_values, color="#D17C24", marker="s", markersize=4, linewidth=1.7, label="Updated annual estimates (2017–2025)")
    ax.plot([updated_years[-1], proj_year], [updated_values[-1], proj_value], color="#D17C24", linestyle=":", linewidth=1.2)
    ax.scatter([proj_year], [proj_value], marker="D", s=44, facecolors="white", edgecolors="#D17C24", linewidths=1.4, label="2026 LOA-based projection")
    ax.axhline(0, color="#333333", linewidth=0.8)
    ax.axvline(2016.5, color="#888888", linestyle="--", linewidth=0.8)
    ax.set_xlim(2001.5, 2026.5)
    ax.set_xticks(np.arange(2002, 2027, 2))
    ax.set_ylabel("IEG (pp of GDP)")
    ax.set_title("SPE published expenditure impulse: annual vintages", fontweight="bold")
    ax.grid(axis="y", color="#dddddd", linewidth=0.5)
    ax.legend(frameon=False, ncol=1, loc="upper left")
    fig.text(0.01, 0.015, "Sources: SPE IEG bulletin (Dec 2025) and Balanço macrofiscal de 2025 (Feb 2026). Editions are shown separately; 2026 is a projection, not an outturn.", fontsize=7.2)
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    for suffix in ("svg", "png"):
        fig.savefig(FIGURES / f"spe_ieg_annual_vintages.{suffix}", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Figure 7: official rolling-four-quarter IEG, not a quarter-on-quarter rate.
    rolling = read_csv(SPE_IEG_ROLLING_FILE)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    x = np.arange(len(rolling))
    vals = [float(r["impulse_pp_gdp"]) for r in rolling]
    labels = [r["quarter"] for r in rolling]
    ax.axhline(0, color="#333333", linewidth=0.8)
    ax.fill_between(x, 0, vals, where=np.asarray(vals) >= 0, color="#4C956C", alpha=0.28, interpolate=True)
    ax.fill_between(x, 0, vals, where=np.asarray(vals) < 0, color="#C45B58", alpha=0.25, interpolate=True)
    ax.plot(x, vals, color="#2B6F9C", marker="o", markersize=4, linewidth=1.7)
    ax.set_xticks(x, labels, rotation=45, ha="right")
    ax.set_ylabel("IEG accumulated over four quarters (pp GDP)")
    ax.set_title("SPE expenditure impulse, rolling four-quarter series", fontweight="bold")
    ax.grid(axis="y", color="#dddddd", linewidth=0.5)
    fig.text(0.01, 0.015, "Source: SPE, Balanço macrofiscal de 2025, figure reporting 1T23–4T25. 2023Q4–2024Q1 re-times R$95.3bn of precatórios to 2024Q1.", fontsize=7.2)
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    for suffix in ("svg", "png"):
        fig.savefig(FIGURES / f"spe_ieg_rolling4q.{suffix}", dpi=300, bbox_inches="tight")
    plt.close(fig)


def main():
    RESULTS.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    reproduction = reproduce_headline()
    annual = build_annual_bfdi()
    sensitivity = build_bfdi_sensitivity(annual)
    projections = build_projection_scenarios()
    panel = build_quarterly_panel()
    regressions = regression_suite(panel)
    oos_pairs = [expanding_oos(panel, measure, min_train=40) for measure in ("RTN above-the-line", "BCB below-the-line")]
    oos = [pair[0] for pair in oos_pairs]
    oos_forecasts = [dict(measure=summary["measure"], **row) for summary, forecasts in oos_pairs for row in forecasts]
    write_rows(RESULTS / "bfdi_annual.csv", annual)
    write_rows(RESULTS / "bfdi_weight_sensitivity.csv", sensitivity)
    write_rows(RESULTS / "primary_balance_scenarios.csv", projections)
    write_rows(RESULTS / "quarterly_validation_panel.csv", panel)
    write_rows(RESULTS / "econometric_validation.csv", regressions)
    write_rows(RESULTS / "pseudo_oos_forecasts.csv", oos_forecasts)
    with (RESULTS / "validation_diagnostics.json").open("w", encoding="utf-8") as f:
        json.dump({
            "headline_reproduction": reproduction,
            "quarterly_panel": {
                "observations": len(panel),
                "first_quarter": panel[0]["quarter"],
                "last_quarter": panel[-1]["quarter"],
                "source": "IBGE SIDRA table 1621, variable 584, seasonally adjusted volume index; current vintage retrieved 2026-12-04",
                "dependent_variable": "log change in seasonally adjusted real GDP volume index",
                "limitations": ["current revised vintage, not real-time", "fiscal balance changes are endogenous, not identified fiscal shocks", "short sample for regime-specific causal estimates"],
            },
            "econometric_design": {
                "specification": "real GDP growth_t = intercept + lagged GDP growth_(t-1) + fiscal balance-change impulse_(t-k) + error_t",
                "fiscal_lags_quarters": [1, 2, 4],
                "outcomes": ["q/q seasonally adjusted log growth", "year-over-year log growth"],
                "covariance": "Newey-West HAC with Bartlett kernel, 4 lags, finite-sample correction",
                "covid_exclusion": "2020Q2–2021Q4",
                "interpretation": "predictive robustness diagnostic only; not causal identification",
                "expanding_window_pseudo_oos": oos,
                "oos_forecast_origin": "previous observed GDP quarter; fiscal predictor lagged two quarters to allow a release buffer; current revised vintage still prevents genuine real-time evaluation",
            },
            "annual_metric": {
                "formula": "BFDI_t = -Δ(BCB central-government primary balance/actual GDP)_t + Δ(OSU credit-benefit equivalent/actual GDP)_t; equal-weight accounting sum",
                "sign": "positive = broader fiscal-equivalent support expands",
                "scope": "central-government BCB primary balance plus OSU implicit credit subsidy change",
                "overlap_rule": "OSU tax expenditures and explicit financial benefits are shown separately and excluded because they overlap with the primary balance perimeter",
                "method_break": "OSU 2020-24 credit values use official Appendix C simulations under the new method; 2025 uses the new-method published value; 2019-20 impulse is blank",
                "limitations": ["credit-benefit cost is not new loan volume or an identified demand shock", "unit weighting is an accounting convention, not an estimated multiplier", "not all parafiscal or quasi-fiscal channels are covered"],
                "years": [annual[0]["year"], annual[-1]["year"]],
                "first_impulse_year": next(r["year"] for r in annual if r["bfdi_broad_support_impulse_pp"] is not None),
                "credit_weight_sensitivity": [0.0, 0.5, 1.0, 1.5],
                "weight_sensitivity_is": "accounting scenario range, not statistical uncertainty",
            },
        }, f, indent=2, ensure_ascii=False)
    make_figures(annual, projections, regressions)
    print(json.dumps({
        "headline_reproduction": reproduction,
        "annual_bfdi_coverage": [annual[0]["year"], annual[-1]["year"]],
        "annual_bfdi_2025": annual[-1],
        "quarterly_panel": [panel[0]["quarter"], panel[-1]["quarter"], len(panel)],
        "econometric_rows": len(regressions),
        "oos": oos,
        "figures": sorted(p.name for p in FIGURES.glob("*")),
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

