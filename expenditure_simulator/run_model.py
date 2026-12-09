#!/usr/bin/env python3
"""Reproducible historical estimation and fiscal expenditure scenarios, 2008–2036.

Historical coefficients are reduced-form expenditure trends selected by a
rolling-origin validation. They are not structural elasticities. Official 2027
PLOA cash projections anchor the forecast; policy and macro paths are explicit
scenarios documented in README.md.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SOURCE = DATA / "source_inputs"
ADMIN = DATA / "admin_inputs"
OUT = ROOT / "results"
FIG = OUT / "figures"
HISTORY_COMPONENTS = [
    "RGPS", "Payroll", "Abono_UI_combined", "BPC", "Fundeb", "Judicial_OCC",
    "Other_mandatory", "Bolsa_Familia", "Other_flow_controlled", "Discretionary",
]
FORECAST_COMPONENTS = [
    "RGPS", "Payroll", "Unemployment_insurance", "Wage_bonus_residual", "BPC",
    "Fundeb", "Judicial_OCC", "Other_mandatory", "Bolsa_Familia",
    "Other_flow_controlled", "Discretionary",
]
METHODS = ("naive", "mean3", "logtrend5")
SCENARIO_REGISTRY = [
    {"scenario": "LC200_baseline", "label": "LC 200 baseline", "classification": "benchmark",
     "includes": [], "color": "#15324b", "additivity_note": "Reference path; zero savings by construction."},
    {"scenario": "LC239_conditional", "label": "LC 239", "classification": "standalone_policy",
     "includes": ["LC239"], "color": "#6c8e7b", "additivity_note": "Standalone comparison against the LC 200 baseline."},
    {"scenario": "PEC_non_cumulative", "label": "PEC 26/2026 — non-cumulative (central)", "classification": "standalone_policy",
     "includes": ["PEC_non_cumulative"], "color": "#db6b38", "additivity_note": "PEC 26/2026 as-filed central mapping, anchored to the FAQ's 2027 gap; not a full line-item implementation."},
    {"scenario": "PEC_cumulative_1.8", "label": "PEC — cumulative 1.8% (counterfactual)", "classification": "counterfactual",
     "includes": ["PEC_cumulative_1.8"], "color": "#a23b47", "additivity_note": "Counterfactual path; not the central legal interpretation."},
    {"scenario": "PEC_plus_LC239", "label": "PEC + LC 239", "classification": "combined",
     "includes": ["PEC_non_cumulative", "LC239"], "color": "#805d93",
     "additivity_note": "Combined scenario; do not add the two standalone savings. Interaction is shown explicitly."},
]
SCENARIOS = tuple(row["scenario"] for row in SCENARIO_REGISTRY)

# Official PLOA 2027 financial/cash projections, R$ billion, current prices.
PLOA_CASH = {
    "RGPS": 1215.1,
    "Payroll": 474.1,
    "BPC": 154.2,
    "Abono_UI_combined": 104.8,
    "Fundeb": 73.9,
    "Judicial_OCC": 31.5,
    # Cash-line residual, adjusted by R$0.0265bn to reconcile the rounded PLOA lines to R$2,830.1bn.
    "Other_mandatory": 113.4265,
    "Bolsa_Familia": 157.0622,
    "Other_flow_controlled": 239.2113,
    "Discretionary": 266.8,
}
PLOA_CASH_TOTAL = 2830.1
PLOA_REVENUE = 2848.7
PLOA_GDP = 14782.901
PLOA_CEILING = 2576.5446
PLOA_BASE_2026 = 2392.5740
PLOA_IPCA_FACTOR = 1.0464
PLOA_CEILING_ADJUSTMENT = 10.3655
PEC_2027_ANNOUNCED_SAVING = 17.3  # Official FAQ scenario input; not an amount in the filed constitutional text.
PEC_TARGETED_SAVING = 21.3  # official FAQ 2027 table: R$17.2bn amendments + R$4.1bn administrative expenditure
PLOA_FLOOR = {"health": 272.16, "education": 138.8}
PLOA_FLOOR_PLAN = {"health": 272.2, "education": 141.2}


def _read_inputs() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    rtn = pd.read_csv(DATA / "rtn_paid_selected.csv")
    total = pd.read_csv(ROOT.parent / "siga_short_term/data/rtn/2026-09/rtn_value_paid_monthly.csv")
    ui = pd.read_csv(ADMIN / "mte_unemployment_insurance_monthly.csv")
    ipca = pd.read_csv(SOURCE / "ipca_monthly.csv")
    merged = rtn.merge(total[["month", "primary_expenditure_paid_brl_mn"]], on="month", validate="one_to_one")
    merged = merged.merge(ui, on="month", how="left", validate="one_to_one")
    merged = merged.merge(ipca, on="month", validate="one_to_one")
    return merged, total, ui, ipca


def build_history() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    monthly, _, _, _ = _read_inputs()
    monthly["month_start"] = pd.to_datetime(monthly["month"] + "-01")
    monthly["year"] = monthly.month_start.dt.year
    # Month-level CPI index; annual cash flows are deflated observation by observation.
    monthly = monthly.sort_values("month_start").copy()
    monthly["cpi_index"] = (1 + monthly["ipca_mom_pct"] / 100).cumprod()
    idx_2025 = monthly.loc[monthly.year.eq(2025), "cpi_index"].mean()
    monthly["price_factor_2025"] = idx_2025 / monthly["cpi_index"]
    monthly["RGPS"] = monthly["2.1"] / 1000
    monthly["Payroll"] = monthly["2.2"] / 1000
    monthly["Abono_UI_combined"] = monthly["2.3.1"] / 1000
    monthly["BPC"] = monthly["2.3.5"] / 1000
    monthly["Fundeb"] = monthly["2.3.10"] / 1000
    monthly["Judicial_OCC"] = monthly["2.3.14"] / 1000
    monthly["Bolsa_Familia"] = monthly["2.4.1.2"] / 1000
    monthly["Other_flow_controlled"] = (monthly["2.4.1"] - monthly["2.4.1.2"]) / 1000
    monthly["Discretionary"] = monthly["2.4.2"] / 1000
    monthly["Primary_total"] = monthly["primary_expenditure_paid_brl_mn"] / 1000
    assigned = [c for c in HISTORY_COMPONENTS if c != "Other_mandatory"]
    monthly["Other_mandatory"] = monthly["Primary_total"] - monthly[assigned].sum(axis=1)
    for component in HISTORY_COMPONENTS:
        monthly[component + "_real2025"] = monthly[component] * monthly["price_factor_2025"]
    monthly["Primary_total_real2025"] = monthly["Primary_total"] * monthly["price_factor_2025"]
    annual = monthly.groupby("year", as_index=False).agg(
        {**{c: "sum" for c in HISTORY_COMPONENTS},
         **{c + "_real2025": "sum" for c in HISTORY_COMPONENTS},
         "Primary_total": "sum", "Primary_total_real2025": "sum"}
    )
    annual = annual[(annual.year >= 2008) & (annual.year <= 2025)].copy()

    # Separate UI / wage-bonus estimation is possible only up to the last full MTE year.
    ui = pd.read_csv(ADMIN / "mte_unemployment_insurance_monthly.csv")
    ui["year"] = ui.month.str[:4].astype(int)
    ui["ui_bn"] = ui.ui_formal_value_brl / 1e9
    ui_annual = ui.groupby("year", as_index=False).agg(ui_bn=("ui_bn", "sum"), months_observed=("month", "count"))
    split = annual[["year", "Abono_UI_combined", "Abono_UI_combined_real2025"]].merge(ui_annual, on="year", how="left")
    annual_cpi = annual[["year", "Abono_UI_combined", "Abono_UI_combined_real2025"]].copy()
    # CPI-normalize MTE nominal values using the annual-average index from the source month panel.
    ui_monthly = pd.read_csv(ADMIN / "mte_unemployment_insurance_monthly.csv").merge(
        monthly[["month", "price_factor_2025"]], on="month", how="left", validate="one_to_one"
    )
    ui_monthly["ui_real2025"] = ui_monthly.ui_formal_value_brl / 1e9 * ui_monthly.price_factor_2025
    ui_real = ui_monthly.groupby(ui_monthly.month.str[:4].astype(int)).ui_real2025.sum().rename("ui_real2025").reset_index().rename(columns={"month": "year"})
    split = split.merge(ui_real, on="year", how="left")
    split["ui_full_year"] = split.months_observed.eq(12)
    split["Unemployment_insurance_real2025"] = split.ui_real2025.where(split.ui_full_year)
    split["Wage_bonus_residual_real2025"] = (
        split.Abono_UI_combined_real2025 - split.Unemployment_insurance_real2025
    ).where(split.ui_full_year)
    # The residual is a derived proxy: RTN's combined account less MTE formal-worker insurance.
    split.to_csv(OUT / "ui_bonus_split_diagnostics.csv", index=False, float_format="%.6f")

    hist_cols = ["year", *HISTORY_COMPONENTS, *[c + "_real2025" for c in HISTORY_COMPONENTS],
                 "Primary_total", "Primary_total_real2025"]
    annual[hist_cols].to_csv(OUT / "history_components.csv", index=False, float_format="%.8f")
    monthly[["month", "year", *HISTORY_COMPONENTS, "Primary_total", "price_factor_2025"]].to_csv(
        OUT / "history_monthly_components.csv", index=False, float_format="%.8f"
    )
    return annual, split, monthly


def _forecast_value(series: pd.Series, years: pd.Series, target_year: int, method: str) -> float:
    y = series.dropna().astype(float)
    yrs = years.loc[y.index].astype(float)
    if len(y) == 0:
        raise ValueError("empty series in forecast")
    if method == "naive":
        return float(y.iloc[-1])
    if method == "mean3":
        growth = np.diff(np.log(y.iloc[-4:].clip(lower=0.001)))
        rate = float(np.clip(np.mean(growth), -0.30, 0.30)) if len(growth) else 0.0
        return float(y.iloc[-1] * math.exp(rate * (target_year - yrs.iloc[-1])))
    if method == "logtrend5":
        take = min(5, len(y))
        xx = yrs.iloc[-take:].to_numpy()
        yy = np.log(y.iloc[-take:].clip(lower=0.001).to_numpy())
        slope = float(np.polyfit(xx, yy, 1)[0]) if take >= 2 else 0.0
        slope = float(np.clip(slope, -0.30, 0.30))
        intercept = float(np.mean(yy) - slope * np.mean(xx))
        return float(math.exp(intercept + slope * target_year))
    raise ValueError(method)


def estimate_and_backtest(annual: pd.DataFrame, split: pd.DataFrame) -> tuple[dict[str, float], pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    # Validation window selects the forecast rule; 2024–25 remain a later holdout.
    value_cols = [c + "_real2025" for c in HISTORY_COMPONENTS]
    panel = annual.set_index("year")
    pred_rows, score_rows, estimate_rows = [], [], []
    selected: dict[str, str] = {}
    for col in value_cols:
        component = col.removesuffix("_real2025")
        scores = {method: [] for method in METHODS}
        for target in range(2014, 2026):
            train = panel.loc[panel.index < target, col].dropna()
            train_years = pd.Series(train.index, index=train.index)
            if len(train) < 5 or target not in panel.index:
                continue
            actual = float(panel.loc[target, col])
            for method in METHODS:
                predicted = _forecast_value(train, train_years, target, method)
                period = "validation" if target <= 2023 else "holdout"
                pred_rows.append({"component": component, "target_year": target, "method": method,
                                  "actual_real2025_brl_bn": actual, "forecast_real2025_brl_bn": predicted,
                                  "error_brl_bn": predicted - actual, "ape_pct": abs(predicted / actual - 1) * 100,
                                  "evaluation_period": period})
                if period == "validation":
                    scores[method].append(abs(predicted / actual - 1))
        chosen = min(METHODS, key=lambda m: np.mean(scores[m]) if scores[m] else np.inf)
        selected[component] = chosen
        for method in METHODS:
            preds = [r for r in pred_rows if r["component"] == component and r["method"] == method]
            for period in ("validation", "holdout"):
                group = [r for r in preds if r["evaluation_period"] == period]
                if group:
                    err = np.array([r["error_brl_bn"] for r in group])
                    score_rows.append({"component": component, "method": method, "period": period,
                                       "n_forecasts": len(group), "mape_pct": float(np.mean([r["ape_pct"] for r in group])),
                                       "mae_real2025_brl_bn": float(np.mean(np.abs(err))),
                                       "rmse_real2025_brl_bn": float(np.sqrt(np.mean(err ** 2))),
                                       "selected_on_validation": method == chosen})
        full = panel.loc[panel.index <= 2025, col].dropna()
        final_rate = _estimated_growth(full, pd.Series(full.index, index=full.index), chosen)
        chosen_scores = [r for r in score_rows if r["component"] == component and r["method"] == chosen]
        hold = next((r for r in chosen_scores if r["period"] == "holdout"), {})
        estimate_rows.append({"component": component, "chosen_method": chosen,
                              "estimated_real_annual_growth_pct": final_rate * 100,
                              "fit_start_year": int(full.index.min()), "fit_end_year": int(full.index.max()),
                              "n_observations": len(full), "holdout_2024_25_mape_pct": hold.get("mape_pct", np.nan),
                              "interpretation": "reduced-form real-spending trend; not a causal elasticity"})
    # MTE-derived UI and wage-bonus trend estimates are supplementary component diagnostics.
    split_idx = split.set_index("year")
    for component, col in [("Unemployment_insurance", "Unemployment_insurance_real2025"),
                           ("Wage_bonus_residual", "Wage_bonus_residual_real2025")]:
        s = split_idx[col].dropna()
        yrs = pd.Series(s.index, index=s.index)
        scores = {m: [] for m in METHODS}
        for target in range(2014, 2025):
            train = s.loc[s.index < target]
            if len(train) < 5 or target not in s.index:
                continue
            for method in METHODS:
                pred = _forecast_value(train, pd.Series(train.index, index=train.index), target, method)
                act = float(s.loc[target])
                err = pred - act
                period = "validation" if target <= 2023 else "holdout"
                pred_rows.append({"component": component, "target_year": target, "method": method,
                                  "actual_real2025_brl_bn": act, "forecast_real2025_brl_bn": pred,
                                  "error_brl_bn": err, "ape_pct": abs(pred / act - 1) * 100,
                                  "evaluation_period": period})
                if period == "validation":
                    scores[method].append(abs(pred / act - 1))
        chosen = min(METHODS, key=lambda m: np.mean(scores[m]) if scores[m] else np.inf)
        selected[component] = chosen
        for method in METHODS:
            preds = [r for r in pred_rows if r["component"] == component and r["method"] == method]
            for period in ("validation", "holdout"):
                group = [r for r in preds if r["evaluation_period"] == period]
                if group:
                    err = np.array([r["error_brl_bn"] for r in group])
                    score_rows.append({"component": component, "method": method, "period": period,
                                       "n_forecasts": len(group), "mape_pct": float(np.mean([r["ape_pct"] for r in group])),
                                       "mae_real2025_brl_bn": float(np.mean(np.abs(err))),
                                       "rmse_real2025_brl_bn": float(np.sqrt(np.mean(err ** 2))),
                                       "selected_on_validation": method == chosen})
        estimate_rows.append({"component": component, "chosen_method": chosen,
                              "estimated_real_annual_growth_pct": _estimated_growth(s, yrs, chosen) * 100,
                              "fit_start_year": int(s.index.min()), "fit_end_year": int(s.index.max()),
                              "n_observations": len(s), "holdout_2024_25_mape_pct": np.nan,
                              "interpretation": "MTE formal-worker UI and derived abono residual; scope mismatch; not a Treasury split"})

    # Aggregate bottom-up forecasts compared with top-down persistence and three-year growth.
    agg_rows = []
    real_cols = [c + "_real2025" for c in HISTORY_COMPONENTS]
    for target in range(2014, 2026):
        train = panel.loc[panel.index < target]
        actual = float(panel.loc[target, "Primary_total_real2025"])
        for method in METHODS:
            forecasts = []
            for col in real_cols:
                s = train[col].dropna()
                forecasts.append(_forecast_value(s, pd.Series(s.index, index=s.index), target, method))
            agg_rows.append({"target_year": target, "method": "bottom_up_" + method,
                             "actual_real2025_brl_bn": actual, "forecast_real2025_brl_bn": float(sum(forecasts)),
                             "error_brl_bn": float(sum(forecasts) - actual)})
        for method in METHODS:
            predicted = _forecast_value(train.Primary_total_real2025.dropna(),
                                        pd.Series(train.dropna(subset=["Primary_total_real2025"]).index,
                                                  index=train.dropna(subset=["Primary_total_real2025"]).index), target, method)
            agg_rows.append({"target_year": target, "method": "top_down_" + method,
                             "actual_real2025_brl_bn": actual, "forecast_real2025_brl_bn": predicted,
                             "error_brl_bn": predicted - actual})
        selected_sum = 0.0
        for col in real_cols:
            past_scores = {m: [] for m in METHODS}
            for validation_year in range(2014, target):
                validation_train = panel.loc[panel.index < validation_year, col].dropna()
                if len(validation_train) < 5 or validation_year not in panel.index:
                    continue
                actual_validation = float(panel.loc[validation_year, col])
                for m in METHODS:
                    fit_years = pd.Series(validation_train.index, index=validation_train.index)
                    pred_validation = _forecast_value(validation_train, fit_years, validation_year, m)
                    past_scores[m].append(abs(pred_validation / actual_validation - 1))
            method_choice = min(METHODS, key=lambda m: np.mean(past_scores[m]) if past_scores[m] else np.inf)
            component_train = train[col].dropna()
            selected_sum += _forecast_value(component_train, pd.Series(component_train.index, index=component_train.index),
                                            target, method_choice)
        agg_rows.append({"target_year": target, "method": "bottom_up_nested_selected",
                         "actual_real2025_brl_bn": actual, "forecast_real2025_brl_bn": selected_sum,
                         "error_brl_bn": selected_sum - actual})
    pred_df, score_df, estimates_df = pd.DataFrame(pred_rows), pd.DataFrame(score_rows), pd.DataFrame(estimate_rows)
    agg_df = pd.DataFrame(agg_rows)
    pred_df.to_csv(OUT / "rolling_origin_predictions.csv", index=False, float_format="%.6f")
    score_df.to_csv(OUT / "backtest_scores.csv", index=False, float_format="%.6f")
    agg_df.to_csv(OUT / "benchmark_backtests.csv", index=False, float_format="%.6f")
    estimates_df.to_csv(OUT / "estimated_component_growth.csv", index=False, float_format="%.6f")

    # Convert selected slopes to forecast real-growth rates; split UI/abono estimates are separate.
    rates = {}
    estimates_map = estimates_df.set_index("component").estimated_real_annual_growth_pct / 100
    for component in FORECAST_COMPONENTS:
        if component in ("Unemployment_insurance", "Wage_bonus_residual"):
            rates[component] = float(estimates_map[component])
        elif component == "Wage_bonus_residual":
            rates[component] = float(estimates_map[component])
        elif component == "Unemployment_insurance":
            rates[component] = float(estimates_map[component])
        elif component in estimates_map:
            rates[component] = float(estimates_map[component])
        elif component == "Unemployment_insurance":
            rates[component] = float(estimates_map["Abono_UI_combined"])
        else:
            rates[component] = float(estimates_map.get(component, 0.0))
    driver_rates, driver_scores = _estimate_admin_driver_extension(annual, estimates_df, pred_df)
    rates.update(driver_rates)
    used_rows = []
    for component, rate in rates.items():
        selected_driver = component in driver_rates
        used_rows.append({"component": component, "projection_real_growth_pct": rate * 100,
                          "forecast_basis": "AEPS benefit-stock × unit-value decomposition passed both validation and holdout" if selected_driver
                          else "selected direct RTN cash-series reduced-form trend; AEPS driver extension not adopted"})
    pd.DataFrame(used_rows).to_csv(OUT / "projection_growth_used.csv", index=False, float_format="%.6f")
    # If the UI series only covers through 2025-04, the full-year estimate is through 2024.
    return rates, pred_df, score_df, estimates_df


def _estimated_growth(series: pd.Series, years: pd.Series, method: str) -> float:
    y = series.dropna().astype(float)
    yrs = years.loc[y.index].astype(float)
    if method == "naive" or len(y) < 2:
        return 0.0
    if method == "mean3":
        diffs = np.diff(np.log(y.iloc[-4:].clip(lower=0.001)))
        return float(np.clip(np.mean(diffs) if len(diffs) else 0, -0.30, 0.30))
    take = min(5, len(y))
    return float(np.clip(np.polyfit(yrs.iloc[-take:].to_numpy(), np.log(y.iloc[-take:].clip(lower=0.001)), 1)[0], -0.30, 0.30))


def _estimate_admin_driver_extension(annual: pd.DataFrame, direct_estimates: pd.DataFrame,
                                     direct_predictions: pd.DataFrame) -> tuple[dict[str, float], pd.DataFrame]:
    """Benchmark count × real benefit value against direct RTN expenditure trends.

    AEPS amounts are annual benefit issuance values, while RTN is Treasury cash.
    The decomposition is consequently an alternative forecasting predictor and
    diagnostic; it is adopted only if it beats the cash-series benchmark in both
    the validation window and the untouched 2024–25 holdout.
    """
    source = pd.read_csv(ADMIN / "aeps_annual_driver_history.csv")
    cpi = pd.read_csv(OUT / "history_monthly_components.csv")
    cpi["year"] = cpi.month.str[:4].astype(int)
    annual_factor = cpi.groupby("year").price_factor_2025.mean().rename("price_factor_2025")
    source = source.merge(annual_factor, on="year", how="inner", validate="many_to_one")
    source["aeps_value_real2025_brl"] = source.issued_value_brl * source.price_factor_2025
    source["unit_value_real2025_per_benefit"] = source.aeps_value_real2025_brl / source.benefits_year_end
    panel = source.pivot(index="year", columns="component",
                         values=["benefits_year_end", "unit_value_real2025_per_benefit"])
    annual_panel = annual.set_index("year")
    pairs = [(a, b) for a in METHODS for b in METHODS]
    pred_rows, selection_rows, decomposition_rows = [], [], []
    selected_rates: dict[str, float] = {}
    for component, name in (("rgps", "RGPS"), ("bpc", "BPC")):
        if name not in direct_estimates.component.to_list():
            continue
        count_series = panel["benefits_year_end"][component].dropna()
        unit_series = panel["unit_value_real2025_per_benefit"][component].dropna()
        common_years = count_series.index.intersection(unit_series.index).intersection(annual_panel.index)
        count_series, unit_series = count_series.loc[common_years], unit_series.loc[common_years]
        expense_col = name + "_real2025"
        actual_series = annual_panel.loc[common_years, expense_col]
        for target in range(2014, 2026):
            if target not in common_years:
                continue
            train_years = common_years[common_years < target]
            if len(train_years) < 5:
                continue
            last_year = int(train_years[-1])
            for count_method, unit_method in pairs:
                p_count = _forecast_value(count_series.loc[train_years], pd.Series(train_years, index=train_years), target, count_method)
                p_unit = _forecast_value(unit_series.loc[train_years], pd.Series(train_years, index=train_years), target, unit_method)
                predicted = float(actual_series.loc[last_year] * (p_count / count_series.loc[last_year])
                                  * (p_unit / unit_series.loc[last_year]))
                actual = float(actual_series.loc[target])
                period = "validation" if target <= 2023 else "holdout"
                pred_rows.append({"component": name, "target_year": target, "count_method": count_method,
                                  "unit_value_method": unit_method, "actual_rtn_real2025_brl_bn": actual,
                                  "forecast_rtn_real2025_brl_bn": predicted, "error_brl_bn": predicted - actual,
                                  "ape_pct": abs(predicted / actual - 1) * 100, "evaluation_period": period})

        component_rows = [r for r in pred_rows if r["component"] == name]
        candidate_scores = []
        for count_method, unit_method in pairs:
            selected = [r for r in component_rows if r["count_method"] == count_method
                        and r["unit_value_method"] == unit_method and r["evaluation_period"] == "validation"]
            if selected:
                candidate_scores.append((float(np.mean([r["ape_pct"] for r in selected])), count_method, unit_method))
        _, chosen_count, chosen_unit = min(candidate_scores)
        chosen_rows = [r for r in component_rows if r["count_method"] == chosen_count
                       and r["unit_value_method"] == chosen_unit]
        validation_mape = float(np.mean([r["ape_pct"] for r in chosen_rows if r["evaluation_period"] == "validation"]))
        holdout_mape = float(np.mean([r["ape_pct"] for r in chosen_rows if r["evaluation_period"] == "holdout"]))
        direct_method = str(direct_estimates.loc[direct_estimates.component.eq(name), "chosen_method"].iloc[0])
        direct_rows = direct_predictions[(direct_predictions.component.eq(name))
                                         & (direct_predictions.method.eq(direct_method))]
        direct_validation = direct_rows[direct_rows.evaluation_period.eq("validation")].ape_pct.mean()
        direct_holdout = direct_rows[direct_rows.evaluation_period.eq("holdout")].ape_pct.mean()
        # Both comparisons must pass before extending the benchmark with admin drivers.
        adopt = bool(validation_mape < direct_validation and holdout_mape < direct_holdout)
        count_full = count_series.loc[count_series.index <= 2025]
        unit_full = unit_series.loc[unit_series.index <= 2025]
        driver_rate = (_estimated_growth(count_full, pd.Series(count_full.index, index=count_full.index), chosen_count)
                       + _estimated_growth(unit_full, pd.Series(unit_full.index, index=unit_full.index), chosen_unit))
        if adopt:
            selected_rates[name] = float(driver_rate)
        selection_rows.append({"component": name, "count_method_selected_on_validation": chosen_count,
                               "unit_value_method_selected_on_validation": chosen_unit,
                               "driver_validation_mape_pct": validation_mape,
                               "driver_holdout_2024_25_mape_pct": holdout_mape,
                               "direct_cash_method": direct_method,
                               "direct_validation_mape_pct": direct_validation,
                               "direct_holdout_2024_25_mape_pct": direct_holdout,
                               "driver_real_growth_rate_pct": driver_rate * 100,
                               "driver_extension_adopted": adopt,
                               "decision_rule": "adopt only if driver MAPE is lower than selected direct cash method in validation and holdout"})

        for year in common_years:
            value = float(actual_series.loc[year])
            count = float(count_series.loc[year])
            unit = float(unit_series.loc[year])
            decomposition_rows.append({"year": int(year), "component": name,
                                       "rtn_cash_real2025_brl_bn": value,
                                       "aeps_year_end_benefit_stock": count,
                                       "aeps_average_monthly_stock_if_available": float(source[(source.year.eq(year)) & (source.component.eq(component))].benefits_average_monthly.iloc[0]) if pd.notna(source[(source.year.eq(year)) & (source.component.eq(component))].benefits_average_monthly.iloc[0]) else np.nan,
                                       "aeps_issued_value_real2025_brl_bn": float(source[(source.year.eq(year)) & (source.component.eq(component))].aeps_value_real2025_brl.iloc[0] / 1e9),
                                       "aeps_annual_value_per_december_benefit_real2025_brl": unit,
                                       "cash_per_december_benefit_real2025_brl": value * 1e9 / count,
                                       "cash_value_scope_note": "Treasury cash and AEPS issued-benefit annual value differ by timing, accrual and classification"})

    pd.DataFrame(pred_rows).to_csv(OUT / "admin_driver_rolling_origin_predictions.csv", index=False, float_format="%.6f")
    pd.DataFrame(selection_rows).to_csv(OUT / "admin_driver_backtest_scores.csv", index=False, float_format="%.6f")
    pd.DataFrame(decomposition_rows).to_csv(OUT / "admin_driver_decomposition.csv", index=False, float_format="%.6f")
    return selected_rates, pd.DataFrame(selection_rows)


def _historical_debt_parameters() -> tuple[float, float, dict[int, float]]:
    db = pd.read_csv(SOURCE / "dbgg_ratio_monthly.csv")
    db["year"] = db.month.str[:4].astype(int)
    end = db.groupby("year").tail(1).set_index("year").dbgg_pct_gdp / 100
    bcb = pd.read_csv(ROOT.parent / "siga_short_term/data/bcb/bcb_monthly.csv")
    bcb["year"] = bcb.month.str[:4].astype(int)
    dec = bcb[bcb.month.str.endswith("-12")].set_index("year")
    common = dec.index.intersection(end.index)
    prior_common = [y for y in common if y - 1 in end.index and y >= 2015 and y <= 2025 and y != 2020]
    bridge = (dec.loc[prior_common, "spc_primary_balance_12m_pct_gdp"] -
              dec.loc[prior_common, "gc_primary_balance_12m_pct_gdp"]).dropna() / 100
    bridge_est = float(bridge.median()) if len(bridge) else 0.0
    interest_rows = []
    for y in range(2017, 2026):
        if y not in dec.index or y not in end.index or y - 1 not in end.index:
            continue
        int_gdp = float(dec.loc[y, "spc_interest_12m_pct_gdp"] / 100)
        avg_debt = float((end[y] + end[y - 1]) / 2)
        if avg_debt > 0 and np.isfinite(int_gdp):
            interest_rows.append((y, int_gdp / avg_debt))
    recent = [v for y, v in interest_rows if 2021 <= y <= 2025]
    int_est = float(np.median(recent or [v for _, v in interest_rows]))
    return bridge_est, int_est, end.to_dict()


def _macro_projection_inputs() -> tuple[dict[int, float], dict[int, float], dict[int, float]]:
    # PLOA 2027 anchors; post-2027 real growth/deflator are explicit baseline assumptions.
    net_revenue, gdp = {2027: PLOA_REVENUE}, {2027: PLOA_GDP}
    deflator = {2027: 0.054}
    for year in range(2028, 2037):
        net_revenue[year] = net_revenue[year - 1] * (1 + 0.03) * (1 + 0.03)
        gdp[year] = gdp[year - 1] * (1 + 0.023) * (1 + 0.03)
        deflator[year] = 0.03
    return net_revenue, gdp, deflator


def _target_series(gdp: dict[int, float]) -> tuple[dict[int, float], dict[int, float], dict[int, str]]:
    target_ratio = {2027: 73.216092959 / gdp[2027],
                    2028: 0.010, 2029: 0.0125, 2030: 0.015}
    for year in range(2031, 2037):
        target_ratio[year] = 0.015  # extension after PLDO's explicit 2030 horizon
    lower_ratio = {year: max(0.0, target_ratio[year] - 0.0025) for year in target_ratio}
    # Official future total exclusions are available for 2028–30; 2031 onward is a disclosed scenario path.
    exclusions = {2027: 64.7356, 2028: 60.12, 2029: 53.60, 2030: 43.56,
                  2031: 48.6, 2032: 32.1, 2033: 25.7, 2034: 19.3, 2035: 12.9, 2036: 6.4}
    provenance = {2027: "PLOA 2027, itemized", 2028: "PLDO 2027, aggregate projection",
                  2029: "PLDO 2027, aggregate projection", 2030: "PLDO 2027, aggregate projection"}
    for year in range(2031, 2037):
        provenance[year] = "Scenario extension: PLDO outside-precatório vintage path; not current executed data"
    target_bn = {y: target_ratio[y] * gdp[y] for y in gdp}
    lower_bn = {y: lower_ratio[y] * gdp[y] for y in gdp}
    lower_bn[2027] = 36.608  # official PLOA tolerance-band lower bound
    return (target_bn,
            lower_bn,
            {y: f"{exclusions[y]:.4f}|{provenance.get(y, 'PLDO 2027 projected total; composition not itemized')}" for y in gdp})


def _make_exclusions() -> None:
    recon = [
        ("PLOA", "2027", "total_primary_budget", 3418.4506, "budgetary appropriation", "official PLOA Table 14"),
        ("PLOA", "2027", "revenue_sharing_transfers", 592.3622, "transfer; outside primary expenditure and ceiling base", "official PLOA Table 14"),
        ("PLOA", "2027", "net_primary_budgetary_expenditure", 2826.0884, "budgetary net of transfers", "official PLOA Table 14"),
        ("PLOA", "2027", "within_ceiling_budgetary_spending", 2576.5441, "budgetary appropriation", "official PLOA Table 14"),
        ("PLOA", "2027", "official_individualized_expenditure_limit", 2576.5446, "statutory limit; R$0.0005bn above displayed Table 14 in-cap appropriation due to rounding", "official PLOA Table 14 / limit notice"),
        ("PLOA", "2027", "other_primary_budgetary_exclusions", 249.5444, "budgetary appropriation; official total", "official PLOA Table 14"),
        ("PLOA", "2027", "cash_primary_expenditure", 2830.1000, "financial/cash projection", "official PLOA/IFI joint note"),
        ("PLOA", "2027", "cash_outside_ceiling_implied", PLOA_CASH_TOTAL - PLOA_CEILING, "cash projection less ceiling; implied", "calculated bridge"),
        ("PLOA", "2027", "cash_minus_budgetary_spending_bridge", PLOA_CASH_TOTAL - 2826.0884, "cash minus budgetary net expenditure", "calculated bridge"),
        ("PLOA", "2027", "budgetary_net_minus_cash_expenditure", 2826.0884 - PLOA_CASH_TOTAL, "budgetary net expenditure less financial/cash projection; scope/timing bridge", "calculated bridge"),
        ("PLOA", "2027", "cash_within_ceiling_implied", PLOA_CASH_TOTAL - (PLOA_CASH_TOTAL - PLOA_CEILING), "cash projection less implied outside-ceiling cash", "calculated bridge; not a direct budgetary line"),
        ("PLOA", "2027", "cash_line_rounding_reconciliation", 0.0265, "calculated residual from individually rounded published cash lines", "calculated bridge"),
        ("PLOA", "2027", "net_primary_revenue_cash", PLOA_REVENUE, "financial/cash projection", "official PLOA/IFI joint note"),
        ("PLOA", "2027", "effective_primary_balance_cash", PLOA_REVENUE - PLOA_CASH_TOTAL, "cash revenue less cash expenditure", "official PLOA/IFI joint note"),
        ("IFI", "2027", "net_primary_revenue_cash", 2720.8, "financial/cash projection", "official PLOA/IFI joint note"),
        ("IFI", "2027", "primary_expenditure_cash", 2806.9, "financial/cash projection", "official PLOA/IFI joint note"),
        ("IFI", "2027", "effective_primary_balance_cash", -86.1, "cash revenue less cash expenditure", "official PLOA/IFI joint note"),
        ("PLOA_minus_IFI", "2027", "net_primary_revenue_cash", 127.9, "PLOA less IFI cash projection", "calculated comparison"),
        ("PLOA_minus_IFI", "2027", "primary_expenditure_cash", 23.2, "PLOA less IFI cash projection", "calculated comparison"),
        ("PLOA_minus_IFI", "2027", "effective_primary_balance_cash", 104.7, "PLOA less IFI cash projection", "calculated comparison"),
        ("Treasury_RARDP", "2026", "effective_primary_balance_cash", -89.3065, "five-bimester projection", "Treasury RARDP 2026"),
        ("Treasury_RARDP", "2026", "primary_target_exclusions", 76.9847, "reported target adjustment; displayed aggregate", "Treasury RARDP 2026 fifth bimonthly report"),
        ("Treasury_RARDP", "2026", "target_adjusted_primary_balance", -12.3218, "effective plus legal target exclusions", "Treasury RARDP 2026"),
    ]
    selected_lines = [
        ("gross_primary_revenue", 3459.3, 3395.1, "gross primary cash revenue"),
        ("administered_revenue", 2222.5, 2208.1, "selected revenue line"),
        ("RGPS_revenue", 875.1, 808.5, "selected revenue line"),
        ("non_administered_revenue", 361.7, 378.4, "selected revenue line"),
        ("revenue_sharing_transfers_signed", -610.6, -674.3, "negative transfer line in the cash revenue table"),
        ("RGPS_expenditure", 1215.1, 1239.2, "selected cash expenditure line"),
        ("payroll_expenditure", 474.1, 457.1, "selected cash expenditure line"),
        ("BPC_expenditure", 154.2, 161.9, "selected cash expenditure line"),
        ("abono_plus_unemployment_insurance", 104.8, 113.1, "joint cash line; not separately reported by RTN"),
        ("Fundeb_complement", 73.9, 66.7, "selected cash expenditure line; ceiling treatment differs from cash perimeter"),
        ("judicial_sentences_selected_line", 31.5, 48.8, "selected cash line; do not equate to all precatórios or target exclusions"),
        ("other_flow_controlled_selected", 396.3, 406.3, "selected cash line; includes Bolsa Família and other controlled-flow items"),
        ("discretionary_expenditure", 266.8, 240.4, "selected cash expenditure line"),
    ]
    for metric, ploa_value, ifi_value, scope in selected_lines:
        recon.extend([
            ("PLOA", "2027", metric, ploa_value, scope, "official PLOA/IFI joint cash table; selected line"),
            ("IFI", "2027", metric, ifi_value, scope, "official PLOA/IFI joint cash table; selected line"),
            ("PLOA_minus_IFI", "2027", metric, ploa_value - ifi_value, scope, "calculated selected-line comparison"),
        ])
    pd.DataFrame(recon, columns=["source", "year", "metric", "value_brl_bn", "perimeter", "source_note"]).to_csv(
        OUT / "projection_reconciliation.csv", index=False, float_format="%.6f")
    rows = [
        ("Revenue sharing/transfers", 592.3622, "PLOA Table 14 transfer: outside primary spending and not part of Table 15", "separate perimeter", False),
        ("PLOA Table 15 authoritative exclusions total", 249.5444, "Official Table 15 aggregate; only exclusion row to sum", "authoritative total", True),
        ("Fundeb Union complement", 74.5504, "PLOA Table 15; expenditure is excluded from ceiling", "reported category; do not add to total", False),
        ("Federal District Constitutional Fund (FCDF)", 22.9921, "PLOA Table 15; reported total includes operating/capital detail", "reported category; do not add to total", False),
        ("FCDF operating/capital subline", 6.9811, "Nested detail within FCDF total", "nested/non-additive", False),
        ("Precatórios and RPVs", 97.6575, "PLOA Table 15; contains sublines and payment-vintage detail", "reported category; do not add to total", False),
        ("Extraordinary credits", 0.0, "No PLOA 2027 exclusion amount reported", "reported zero", False),
        ("Nonrecurring election expenses", 0.0397, "Nested under legislative/Judiciary/MPU/DPU operating and capital", "nested/non-additive", False),
        ("Legislative/Judiciary/MPU/DPU operating and capital", 1.0894, "PLOA Table 15; contains election expense detail", "reported category; do not add to total", False),
        ("Controlled-flow exclusions", 8.9994, "PLOA Table 15 aggregate; detail lines below overlap", "reported category; do not add to total", False),
        ("Strategic defense projects under LC 221", 5.0, "PLOA 2027 allocation under statutory ceiling", "nested in controlled-flow exclusions", False),
        ("Temporary health and education under LC 223", 0.5552, "PLOA 2027 allocation", "nested in controlled-flow exclusions", False),
        ("Directly executed works", 0.1010, "Reported controlled-flow subitem", "nested/non-additive", False),
        ("Disaster-related transfers/expenditure", 0.5018, "Reported controlled-flow subitem", "nested/non-additive", False),
        ("ICT/IFE institutions and related entities", 2.8413, "Reported controlled-flow subitem; distinct table hierarchies require care", "nested/non-additive", False),
        ("IPI-to-Selective-Tax compensation", 33.7776, "PLOA Table 15 line", "reported category; do not add to total", False),
        ("Judiciary/MPU own-source revenue spending", 3.0309, "Own-source spending; includes personnel and other sublines", "reported category; do not add to total", False),
        ("Judiciary/MPU own-source personnel subline", 1.4644, "Nested within Judiciary/MPU own-source total", "nested/non-additive", False),
        ("Judiciary/MPU own-source other subline", 1.5664, "Nested within Judiciary/MPU own-source total", "nested/non-additive", False),
        ("Higher-education, EBSERH and science-institution subline", 0.4263, "Reported institutional detail; hierarchy overlap to be checked against ICT/IFE lines", "nested/overlap unresolved", False),
        ("Personal expenses in excluded institutions", 23.4582, "PLOA Table 15 detail; hierarchy overlap unresolved", "nested/overlap unresolved", False),
        ("Fund for Constitutional Financing (FCBF)", 0.0, "No separate 2027 amount displayed", "reported zero", False),
        ("National Fund for Regional Development (FNDR)", 0.0, "No separate 2027 amount displayed", "reported zero", False),
        ("Other statutory categories without a separately published amount", np.nan, "May be embedded in Table 15 aggregate or not appropriated; no value imputed", "unitemized", False),
    ]
    pd.DataFrame(rows, columns=["item", "reported_value_brl_bn", "scope_and_overlap", "table_status", "additive_to_official_total"]).to_csv(
        OUT / "ceiling_exclusions.csv", index=False, float_format="%.6f")
    meta = [
        (2026, "Precatórios/RPVs", 53.5314, "RARDP 2026 target exclusion", "Treasury RARDP fifth bimonthly report"),
        (2026, "Strategic defense", 5.0, "RARDP 2026 target exclusion", "Treasury RARDP fifth bimonthly report"),
        (2026, "Temporary health/education", 6.9280, "RARDP 2026 target exclusion", "Treasury RARDP fifth bimonthly report"),
        (2026, "ADPF 1236 restitution", 1.0252, "RARDP 2026 target exclusion", "Treasury RARDP fifth bimonthly report"),
        (2026, "LC239 fuel subsidy", 10.5, "RARDP 2026 target exclusion", "Treasury RARDP fifth bimonthly report"),
        (2026, "Total", 76.9847, "RARDP 2026 authoritative displayed total; not sum rounded lines", "Treasury RARDP fifth bimonthly report"),
        (2027, "Precatórios outside target", 59.1804, "PLOA itemized target exclusion", "PLOA 2027 Table 11"),
        (2027, "Precatórios/RPVs within target", 38.4771, "Calculated as total PLOA precatórios/RPVs less outside-target amount; affects effective spending and target balance", "PLOA 2027 Tables 11 and 15; calculated bridge"),
        (2027, "Strategic defense", 5.0, "LC221 target exclusion", "PLOA 2027"),
        (2027, "Temporary health/education", 0.5552, "LC223 target exclusion", "PLOA 2027"),
        (2027, "Total", 64.7356, "official deductions from target", "PLOA 2027"),
        (2028, "Total", 60.12, "aggregate projected; composition not detailed", "PLDO 2027"),
        (2029, "Total", 53.60, "aggregate projected; composition not detailed", "PLDO 2027"),
        (2030, "Total", 43.56, "aggregate projected; composition not detailed", "PLDO 2027"),
    ]
    for year, value in zip(range(2031, 2037), [38.6, 32.1, 25.7, 19.3, 12.9, 6.4]):
        meta.append((year, "Outside-target precatórios, scenario", value, "older PLDO-vintage approximate path", "scenario assumption; not current PLOA"))
    for year in range(2031, 2032):
        meta.append((year, "Strategic defense", 5.0, "LC221 extension, maximum scenario", "scenario assumption; subject to appropriation"))
    pd.DataFrame(meta, columns=["year", "item", "value_brl_bn", "scope", "source_note"]).to_csv(
        OUT / "primary_target_exclusions.csv", index=False, float_format="%.6f")
    pec_rows = [
        ("Administrative operating expenses", "PEC spending measure", 4.1, 17.8, "gross spending reduction", "Included in the model's targeted 2027 cut; projection beyond 2027 is only a scenario indexation", "https://www.gov.br/planejamento/pt-br/assuntos/noticias/2026/arquivos/faq_plano.pdf"),
        ("Congressional amendments", "PEC spending measure", 17.2, 74.2, "gross spending reduction", "Included in the model's targeted 2027 cut; projection beyond 2027 is only a scenario indexation", "https://www.gov.br/planejamento/pt-br/assuntos/noticias/2026/arquivos/faq_plano.pdf"),
        ("Political and electoral funds", "PEC spending measure", 0.5, 5.3, "gross spending reduction", "Not separately modeled in bottom-up budget composition", "https://www.gov.br/planejamento/pt-br/assuntos/noticias/2026/arquivos/faq_plano.pdf"),
        ("Benefit-management programme", "PEC spending measure", 16.0, 67.7, "gross spending reduction / administrative efficiency", "Not separately modeled; no independently estimated benefit-count or unit-cost response", "https://www.gov.br/planejamento/pt-br/assuntos/noticias/2026/arquivos/faq_plano.pdf"),
        ("Judicial benefit awards", "PEC spending measure", 5.9, 24.8, "gross spending reduction", "Not separately modeled; no matching Treasury cash series or verified counterfactual", "https://www.gov.br/planejamento/pt-br/assuntos/noticias/2026/arquivos/faq_plano.pdf"),
        ("PNAE/PNATE financing through Fundeb", "PEC spending measure", 7.5, 32.3, "budgetary reclassification / substitution", "Not counted as consolidated expenditure savings; protect against double counting with Fundeb and education floors", "https://www.gov.br/planejamento/pt-br/assuntos/noticias/2026/arquivos/faq_plano.pdf"),
        ("Precatórios", "PEC spending measure", 15.0, 63.5, "cash-payment reduction / timing / negotiation", "Not in the core model; budgetary, cash, ceiling and target perimeters are not yet mapped to a verified same-vintage payment schedule", "https://www.gov.br/planejamento/pt-br/assuntos/noticias/2026/arquivos/faq_plano.pdf"),
        ("Additional adjustment for below-1.8% rule plus LC 239", "PEC spending measure", 12.3, 12.3, "incremental adjustment after overlap", "Core cap scenario models the limit; do not add this FAQ amount to the standalone R$17.3bn cap-gap estimate", "https://www.gov.br/planejamento/pt-br/assuntos/noticias/2026/arquivos/faq_plano.pdf"),
        ("Official PEC expenditure-measure total", "PEC spending measure", 78.4, 297.8, "official aggregate; line items rounded", "Benchmark only; does not equal a sum of core-model levers", "https://www.gov.br/planejamento/pt-br/assuntos/noticias/2026/arquivos/faq_plano.pdf"),
        ("Below-1.8% limit gap, standalone estimate", "PEC spending measure", 17.3, 75.5, "standalone estimate before overlap", "Central scenario applies only an annual non-cumulative adjustment relative to the unchanged LC 200 path; cumulative 1.8% is a counterfactual", "https://www.gov.br/planejamento/pt-br/assuntos/noticias/2026/arquivos/faq_plano.pdf"),
        ("IR on rural income", "Complementary revenue measure", 6.0, 25.4, "revenue proposal", "Not incorporated in the core path; annual post-2027 profile and enactment are not independently estimated", "https://www.gov.br/planejamento/pt-br/assuntos/noticias/2026/arquivos/faq_plano.pdf"),
        ("CIDE on large technology platforms", "Complementary revenue measure", 7.0, 29.6, "revenue proposal", "Not incorporated in the core path; annual post-2027 profile and enactment are not independently estimated", "https://www.gov.br/planejamento/pt-br/assuntos/noticias/2026/arquivos/faq_plano.pdf"),
        ("Higher bank CSLL", "Complementary revenue measure", 5.0, 21.2, "revenue proposal", "Not incorporated in the core path; annual post-2027 profile and enactment are not independently estimated", "https://www.gov.br/planejamento/pt-br/assuntos/noticias/2026/arquivos/faq_plano.pdf"),
        ("IOF on new incentivized securities", "Complementary revenue measure", 4.0, 16.9, "revenue proposal", "Not incorporated in the core path; annual post-2027 profile and enactment are not independently estimated", "https://www.gov.br/planejamento/pt-br/assuntos/noticias/2026/arquivos/faq_plano.pdf"),
        ("Complementary revenue-measure total", "Complementary revenue measure", 22.0, 93.1, "official aggregate", "Separate from expenditure measures; not counted as primary spending savings", "https://www.gov.br/planejamento/pt-br/assuntos/noticias/2026/arquivos/faq_plano.pdf"),
    ]
    pd.DataFrame(pec_rows, columns=["measure", "instrument", "2027_brl_bn", "2027_2030_brl_bn_cumulative",
                                    "fiscal_classification", "core_model_treatment", "source_url"]).to_csv(
        OUT / "pec_announced_measures.csv", index=False, float_format="%.6f")


def _make_component_map() -> None:
    rows = [
        ("RGPS", "2.1", "PLOA financial projection; cash", "Observed parent RTN account"),
        ("Payroll", "2.2", "PLOA financial projection; cash", "Observed parent RTN account"),
        ("Unemployment_insurance", "MTE Table 4, formal workers", "2027 PLOA abono+insurance split by 2024 MTE share", "Proxy split; MTE scope differs from RTN"),
        ("Wage_bonus_residual", "RTN 2.3.1 combined less MTE formal UI", "2027 PLOA abono+insurance split by 2024 MTE share", "Derived residual; not separately reported Treasury cash"),
        ("BPC", "2.3.5", "PLOA financial projection; cash", "Observed parent RTN account"),
        ("Fundeb", "2.3.10", "PLOA financial projection; cash", "Observed parent RTN account; legally outside cap"),
        ("Judicial_OCC", "2.3.14", "PLOA selected cash line; classification caveat", "Do not equate with all precatórios or target exclusions"),
        ("Other_mandatory", "Residual: RTN paid total less selected components", "PLOA other mandatory cash residual plus R$0.0265bn rounding", "Residual; not a separately observed homogeneous line"),
        ("Bolsa_Familia", "2.4.1.2", "PLOA cash; flow-controlled subline", "Separate program account"),
        ("Other_flow_controlled", "2.4.1 parent less 2.4.1.2", "PLOA flow-controlled cash less Bolsa Família", "Includes health/education and other flow-controlled spending"),
        ("Discretionary", "2.4.2", "PLOA financial projection; cash", "Observed parent RTN account"),
    ]
    frame = pd.DataFrame(rows, columns=["component", "historical_definition", "2027_anchor", "scope_and_overlap"])
    frame["included_in_historical_total_once"] = True
    frame["full_historical_ceiling_status_identified"] = False
    frame.to_csv(OUT / "component_classification_map.csv", index=False)


def _write_pec26_legal_mapping() -> pd.DataFrame:
    """Map the filed PEC 26/2026 text to core-model treatment and open data needs."""
    rows = [
        ("Debt-growth trigger", "CF art. 166, §§21 and 23",
         "Activates when BCB-reported DBGG/GDP increases in the exercise before PLOA preparation; effective from the 2027 budget.",
         "Implemented as an annual lagged comparison of debt ratios (t−2 against t−3).",
         "Mechanically modeled; this is a filed proposal, not enacted law."),
        ("Administrative expenditure ceiling", "CF art. 166, §21(I), §22",
         "Limits eligible administrative expenditure to 70% of the 2026 appropriation, IPCA-corrected; excludes health and education actions.",
         "Only the FAQ's R$4.1bn 2027 estimate is included in the aggregate targeted-cut input. Eligible 2026 budget lines are not separately mapped.",
         "Partially represented in an aggregate scenario; no category-level estimate."),
        ("Parliamentary amendments", "CF art. 166, §21(II)",
         "Limits specified amendments and other non-mandatory amendments to 70% of their global amount.",
         "Only the FAQ's R$17.2bn 2027 estimate is included in the aggregate targeted-cut input; amendment types are not separately mapped.",
         "Partially represented in an aggregate scenario; no amendment-level execution series."),
        ("Tax expenditures", "CF art. 166, §21(III)",
         "Limits the total in the tax-expenditure schedule to 80% of the stated amount when the trigger applies.",
         "Not added to the expenditure path or revenue forecast; the eligible tax-benefit baseline and exclusions are not yet reconciled.",
         "Catalogued as a legal measure; effect not quantified in the core model."),
        ("Political and electoral funds", "CF art. 166, §21(IV)",
         "Limits the two funds to 70% of their 2026 appropriations, IPCA-corrected.",
         "The FAQ reports R$0.5bn for 2027; it is not separately assigned in the component forecast.",
         "Not separately modeled."),
        ("Social-contribution credit offsets", "CF art. 166, §21(V)",
         "Bars specified social-contribution liabilities from being offset with credits from other federal taxes.",
         "No net cash-revenue estimate or taxpayer-level offset series is available in the model.",
         "Not quantified in the core revenue path."),
        ("Temporary below-1.8% spending growth", "PEC art. 2, §5",
         "When triggered, growth of Executive expenditure subject to the federal primary-spending limit must be below 1.8% real; the temporary reduction is not incorporated into the limit's calculation base.",
         "The central scenario uses the FAQ's R$17.3bn 2027 standalone gap, indexed by the deflator and kept off the following year's base. This is a FAQ-anchored operationalization; R$17.3bn is not stated as a statutory amount. The cumulative 1.8% path remains a counterfactual.",
         "Scenario modeled; exact annual statutory effect remains uncertain."),
        ("Primary-balance / investment-fund split", "PEC arts. 1–2; CF art. 165-A; PEC art. 2, §§1–3",
         "At least half of total primary-expenditure savings goes to the primary result until debt stabilizes; savings from capped expenditure may support the primary result or the structural-investment fund.",
         "The model directs half of PEC gross cuts to the primary result and half to the fund. The projected debt ratio rises through 2036, so the 50% minimum remains active throughout this horizon. Fund treatment follows the official FAQ perimeter.",
         "Aggregate allocation modeled; program-level uses are not identified."),
        ("LC 239 interaction", "PEC art. 2, §8; LC 239/2026, art. 6-F",
         "Allows PEC reductions allocated to the primary result to substitute, up to the corresponding amount, for the specified LC 239 adjustment.",
         "PEC + LC 239 is simulated as a combined path; the dashboard reports marginal savings and overlap rather than adding standalone estimates.",
         "Modeled as a scenario interaction; exact line-item substitution is not assigned."),
        ("Fundeb allocation changes", "CF art. 212-A, XV–XVI, as amended",
         "From 2027, directs at least 8% of Fundeb resources to full-time basic-education enrollment and permits up to 10% of the specified federal complement for school meals and transport while retaining Fundeb classification.",
         "No consolidated savings are recorded; spending substitution across Fundeb, PNAE/PNATE and education floors is not separately identified.",
         "Legal allocation is catalogued; no incremental savings estimated."),
        ("Prohibition on new earmarks and minimum spending floors", "PEC art. 4",
         "Until FY2030, prohibits legislation that creates or expands revenue earmarks or minimum primary-expenditure levels.",
         "No current floor is removed in the model. Health and education floors remain cross-cutting; future proposals to add floors are outside the forecast.",
         "Institutional constraint mapped; no direct baseline saving estimated."),
        ("Ceiling on federal transfers to subnational governments", "PEC art. 5",
         "Until FY2030, caps FPE/FPM transfers and the specified federal Fundeb complement at the respective amounts appropriated in the published annual budget.",
         "Not separately projected: the net-revenue path does not decompose these transfers by statutory formula and appropriation vintage.",
         "Potential fiscal effect not quantified in the core path."),
        ("Precatório conciliation and payment rules", "CF art. 100, as amended; PEC art. 3",
         "Creates a conciliation route for high-value precatórios and related payment procedures.",
         "The FAQ's R$15bn headline is not incorporated because budgetary, ceiling, target and cash-payment schedules are not reconciled on a same-vintage basis.",
         "Not in the core model; requires a payment-vintage bridge."),
        ("Benefit-management and eligibility procedures", "CF art. 195, §§20–26, as amended",
         "Changes the start date of benefit payments after administrative requests, review stages, medical-evaluation standards and related judicial procedures.",
         "No eligibility, caseload or unit-cost response is estimated; the FAQ's benefit-management and judicial-award values remain outside core scenarios.",
         "Not quantified; needs administrative microdata and a verified counterfactual."),
        ("Digital-services CIDE", "CF art. 153, as amended",
         "Provides for a federal contribution on large digital-services providers, with implementation details to be set in legislation.",
         "No tax base, rate or collection path is available; not included in core revenue.",
         "Revenue measure catalogued; not quantified in the core path."),
        ("PAYGO and fiscal governance", "CF art. 164-B, as added; new fiscal-governance provisions",
         "Requires multi-year impact estimates and compensation for specified new mandatory spending and tax expenditures; creates fiscal-governance and transparency mechanisms.",
         "These procedural and institutional provisions have no separately identified 2027–36 cash effect in the model.",
         "Not quantified; monitor implementation and subsequent regulation."),
        ("Shared administrative services", "CF art. 37, §17, as added",
         "Authorizes shared service centers across government entities and branches to seek scale economies and administrative efficiency.",
         "No administrative baseline or efficiency response is estimated separately from the FAQ's aggregate targeted-cut input.",
         "Potential efficiency effect not quantified."),
        ("Tax-transition provisions", "PEC arts. 6–7; ADCT arts. 126 and 126-A, as amended",
         "Changes transition treatment for specified IPI and Selective Tax products, including products associated with the Manaus Free Trade Zone.",
         "Not included in the expenditure model or the core net-revenue path; no same-vintage revenue estimate is available here.",
         "Outside the core expenditure scope; requires separate tax-revenue mapping."),
    ]
    frame = pd.DataFrame(rows, columns=[
        "measure", "filed_text_reference", "as_filed_mechanism", "core_model_treatment", "model_status"
    ])
    frame["proposal"] = "PEC 26/2026, initial Senate text filed 2026-12-08"
    frame["source_url"] = "https://www25.senado.leg.br/web/atividade/materias/-/materia/176820"
    frame.to_csv(OUT / "pec26_legal_mapping.csv", index=False)
    return frame


def _split_2027_cash(split: pd.DataFrame) -> dict[str, float]:
    full = split[split.ui_full_year].sort_values("year")
    last = full.iloc[-1]
    ui = float(last.Unemployment_insurance_real2025)
    bonus = float(last.Wage_bonus_residual_real2025)
    share = ui / (ui + bonus)
    return {"Unemployment_insurance": PLOA_CASH["Abono_UI_combined"] * share,
            "Wage_bonus_residual": PLOA_CASH["Abono_UI_combined"] * (1 - share),
            "ui_share_2024": share}


def _debt_trigger(year: int, debt_history: dict[int, float], debt_path: dict[int, float]) -> bool:
    t2, t3 = year - 2, year - 3
    a = debt_path.get(t2, debt_history.get(t2))
    b = debt_path.get(t3, debt_history.get(t3))
    if a is None or b is None:
        # For 2026, use the latest October observation; official December is not yet available.
        if t2 == 2026:
            a = debt_history.get(2026)
        if t3 == 2026:
            b = debt_history.get(2026)
    return bool(a is not None and b is not None and a > b)


def simulate_scenario(name: str, rates: dict[str, float], revenue_real_growth: float = 0.03,
                      interest_rate: float | None = None, growth_shift: float = 0.0,
                      outside_share: float | None = None) -> pd.DataFrame:
    revenue, gdp, deflator = _macro_projection_inputs()
    target, lower, exclusion_str = _target_series(gdp)
    bridge, estimated_interest, debt_history = _historical_debt_parameters()
    interest = float(estimated_interest if interest_rate is None else interest_rate)
    start = pd.read_csv(SOURCE / "dbgg_ratio_monthly.csv")
    initial_debt = float(start.iloc[-1].dbgg_pct_gdp / 100)
    debt_path: dict[int, float] = {2026: initial_debt}
    split = pd.read_csv(OUT / "ui_bonus_split_diagnostics.csv")
    shares = _split_2027_cash(split)
    comp_2027 = {c: PLOA_CASH[c] for c in PLOA_CASH if c != "Abono_UI_combined"}
    comp_2027["Unemployment_insurance"] = shares["Unemployment_insurance"]
    comp_2027["Wage_bonus_residual"] = shares["Wage_bonus_residual"]
    if not math.isclose(sum(comp_2027.values()), PLOA_CASH_TOTAL, abs_tol=0.01):
        raise AssertionError(f"2027 PLOA cash components do not reconcile: {sum(comp_2027.values())}")
    price_idx = {2027: 1.0}
    for year in range(2028, 2037):
        price_idx[year] = price_idx[year - 1] * (1 + deflator[year])

    legacy_cap = PLOA_CEILING
    cumulative_cap = PLOA_CEILING - PEC_2027_ANNOUNCED_SAVING
    projected_components = dict(comp_2027)
    rows = []
    previous_target_met = True
    for year in range(2027, 2037):
        if year > 2027:
            for c in FORECAST_COMPONENTS:
                rate = rates.get(c, rates.get("Abono_UI_combined", 0.0)) + growth_shift
                projected_components[c] *= (1 + float(np.clip(rate, -0.20, 0.20))) * (1 + deflator[year])
            revenue[year] = revenue[year - 1] * (1 + revenue_real_growth) * (1 + deflator[year])
            gdp[year] = gdp[year - 1] * (1 + 0.023) * (1 + deflator[year])
            target[year] = target[year - 1] / gdp[year - 1] * gdp[year] if year > 2030 else target[year]
            lower[year] = lower[year - 1] / gdp[year - 1] * gdp[year] if year > 2030 else lower[year]

        # LC 200 expenditure growth: 70% / 50% of net-revenue real growth, bounded at 0.6–2.5%.
        revenue_multiplier = 0.70 if previous_target_met else 0.50
        lc200_real_growth = float(np.clip(revenue_multiplier * revenue_real_growth, 0.006, 0.025))
        if year == 2027:
            legacy_cap = PLOA_CEILING
            lc239_cap = PLOA_BASE_2026 * PLOA_IPCA_FACTOR * 1.02 + PLOA_CEILING_ADJUSTMENT
        else:
            legacy_cap *= (1 + lc200_real_growth) * (1 + deflator[year])
            lc239_cap = legacy_cap / ((1 + lc200_real_growth) * (1 + deflator[year])) * (1 + min(lc200_real_growth, 0.02)) * (1 + deflator[year])

        debt_trigger = _debt_trigger(year, debt_history, debt_path)
        prior_target_miss = (year == 2027 and -12.3218 < 0) or (year > 2027 and not previous_target_met)
        lc239_trigger = prior_target_miss  # explicit policy scenario: contingency measures are assumed adopted
        central_pec_cap = legacy_cap
        cumulative_pec_cap = legacy_cap
        if debt_trigger:
            central_pec_cap = max(0.0, legacy_cap - PEC_2027_ANNOUNCED_SAVING * price_idx[year])
            if year == 2027:
                cumulative_cap = central_pec_cap
            else:
                cumulative_cap *= (1 + 0.018) * (1 + deflator[year])
            cumulative_pec_cap = cumulative_cap
        else:
            cumulative_cap = legacy_cap
            cumulative_pec_cap = legacy_cap

        if name == "LC200_baseline":
            cap = legacy_cap
        elif name == "LC239_conditional":
            cap = lc239_cap if lc239_trigger else legacy_cap
        elif name == "PEC_non_cumulative":
            cap = central_pec_cap if debt_trigger else legacy_cap
        elif name == "PEC_cumulative_1.8":
            cap = cumulative_pec_cap if debt_trigger else legacy_cap
        elif name == "PEC_plus_LC239":
            cap = min(central_pec_cap if debt_trigger else legacy_cap,
                      lc239_cap if lc239_trigger else legacy_cap)
        else:
            raise ValueError(name)

        demand = float(sum(projected_components.values()))
        share = float(outside_share if outside_share is not None else (PLOA_CASH_TOTAL - PLOA_CEILING) / PLOA_CASH_TOTAL)
        out_of_cap = demand * share
        in_cap_demand = demand - out_of_cap
        floor_scale = revenue[year] / PLOA_REVENUE
        health_floor = PLOA_FLOOR["health"] * floor_scale
        education_floor = PLOA_FLOOR["education"] * floor_scale
        health_plan = PLOA_FLOOR_PLAN["health"] * floor_scale
        education_plan = PLOA_FLOOR_PLAN["education"] * floor_scale
        floor_protected = health_floor + education_floor
        flexible_before_cuts = max(0.0, in_cap_demand - floor_protected)
        pec_active = name.startswith("PEC") and debt_trigger
        targeted_cut = (min(PEC_TARGETED_SAVING * price_idx[year], flexible_before_cuts)
                        if pec_active else 0.0)
        # The FAQ says the investment fund is inside both the spending ceiling and
        # the primary target. Reinvesting half of gross savings therefore requires
        # twice the net cap reduction in gross cuts. Any amount above identified
        # 2027 amendment/admin savings is shown as an unallocated adjustment, not
        # silently assigned to a component.
        reference_inside = min(legacy_cap, floor_protected + flexible_before_cuts)
        required_net_cut = max(0.0, reference_inside - cap) if pec_active else 0.0
        required_gross_cut = 2.0 * required_net_cut
        gross_saving = min(flexible_before_cuts, max(targeted_cut, required_gross_cut)) if pec_active else 0.0
        extra_unallocated_cut = max(0.0, gross_saving - targeted_cut)
        nonfund_spending = floor_protected + max(0.0, flexible_before_cuts - gross_saving)
        investment_fund = 0.5 * gross_saving
        inside_uncapped = nonfund_spending + investment_fund
        # If a floor or non-cuttable item makes the cap infeasible, the code records
        # the shortfall; it does not suppress the legal constraint or invent savings.
        inside_spending = min(cap, inside_uncapped)
        realized_investment_fund = min(investment_fund, max(0.0, inside_spending - min(inside_spending, floor_protected)))
        nonfund_actual = min(nonfund_spending, max(0.0, inside_spending - realized_investment_fund))
        if pec_active:
            extra_unallocated_cut += max(0.0, nonfund_spending - nonfund_actual)
        floor_shortfall = max(0.0, floor_protected - nonfund_actual)
        cap_overrun_proxy = max(0.0, inside_uncapped - cap)
        total_spending = out_of_cap + inside_spending
        effective_primary = revenue[year] - total_spending
        exclusion_s = exclusion_str[year].split("|", 1)[0]
        target_adjustment = float(exclusion_s)
        target_primary = effective_primary + target_adjustment
        lower_bound = float(lower[year])
        target_met = target_primary >= lower_bound
        primary_ratio = effective_primary / gdp[year]
        public_primary_ratio = primary_ratio + bridge
        nominal_gdp_growth = (1 + (0.025 if year == 2027 else 0.023)) * (1 + deflator[year]) - 1
        previous_debt = debt_path[year - 1] if year > 2027 else initial_debt
        debt_ratio = previous_debt * (1 + interest) / (1 + nominal_gdp_growth) - public_primary_ratio
        debt_path[year] = debt_ratio
        rows.append({
            "scenario": name, "year": year, "revenue_brl_bn": revenue[year], "gdp_brl_bn": gdp[year],
            **{f"component_{k}_brl_bn": v for k, v in projected_components.items()},
            "unconstrained_primary_expenditure_brl_bn": demand,
            "ceiling_brl_bn": cap, "legacy_lc200_ceiling_brl_bn": legacy_cap,
            "outside_ceiling_spending_proxy_brl_bn": out_of_cap, "inside_ceiling_demand_brl_bn": in_cap_demand,
            "inside_ceiling_spending_brl_bn": inside_spending, "floor_protected_health_education_brl_bn": floor_protected,
            "inside_ceiling_nonfund_spending_brl_bn": nonfund_actual,
            "in_cap_spending_reduction_vs_lc200_brl_bn": max(0.0, reference_inside - inside_spending),
            "health_floor_brl_bn": health_floor, "education_floor_brl_bn": education_floor,
            "health_plan_proxy_brl_bn": health_plan, "education_plan_proxy_brl_bn": education_plan,
            "health_floor_slack_proxy_brl_bn": health_plan - health_floor,
            "education_floor_slack_proxy_brl_bn": education_plan - education_floor,
            "floor_shortfall_proxy_brl_bn": floor_shortfall,
            "targeted_pec_savings_assumption_brl_bn": targeted_cut,
            "additional_unallocated_pec_cut_required_brl_bn": extra_unallocated_cut,
            "pec_investment_fund_reallocation_brl_bn": realized_investment_fund,
            "pec_investment_fund_is_within_ceiling_and_total": True,
            "gross_in_cap_savings_brl_bn": gross_saving,
            "net_in_cap_primary_adjustment_after_fund_brl_bn": gross_saving - realized_investment_fund,
            "ceiling_overrun_before_unfunded_adjustment_proxy_brl_bn": cap_overrun_proxy,
            "total_primary_expenditure_brl_bn": total_spending,
            "effective_primary_balance_brl_bn": effective_primary,
            "target_adjustment_brl_bn": target_adjustment,
            "target_adjustment_provenance": exclusion_str[year].split("|", 1)[1],
            "target_adjusted_primary_balance_brl_bn": target_primary,
            "primary_target_lower_bound_brl_bn": lower_bound, "target_met_for_next_rule_year": target_met,
            "lc200_real_ceiling_growth_pct": lc200_real_growth * 100,
            "debt_trigger_lagged_dbgg_increase": debt_trigger, "lc239_contingency_scenario_trigger": lc239_trigger,
            "pec_trigger_applied": debt_trigger, "nominal_effective_interest_rate_assumption": interest,
            "public_sector_primary_bridge_estimate_pct_gdp": bridge * 100,
            "dbgg_pct_gdp_model": debt_ratio * 100,
            "outside_cap_share_assumption": share,
        })
        previous_target_met = target_met
    return pd.DataFrame(rows)


def _write_floor_overlay() -> None:
    _, gdp, _ = _macro_projection_inputs()
    rev, _, deflator = _macro_projection_inputs()
    rows = []
    for year in range(2027, 2037):
        if year > 2027:
            rev[year] = rev[year - 1] * 1.03 * (1 + deflator[year])
        scale = rev[year] / PLOA_REVENUE
        rows.append({"year": year, "health_floor_brl_bn": PLOA_FLOOR["health"] * scale,
                     "education_floor_brl_bn": PLOA_FLOOR["education"] * scale,
                     "health_planned_proxy_brl_bn": PLOA_FLOOR_PLAN["health"] * scale,
                     "education_planned_proxy_brl_bn": PLOA_FLOOR_PLAN["education"] * scale,
                     "cross_cutting_not_additive": True,
                     "growth_proxy": "net primary revenue nominal growth; exact RCL and tax-receipt denominators not forecast",
                     "model_treatment": "carved out of flexible in-ceiling demand; never added to aggregate expenditure"})
    pd.DataFrame(rows).to_csv(OUT / "floor_overlay.csv", index=False, float_format="%.6f")


def build_admin_diagnostics(annual: pd.DataFrame, split: pd.DataFrame) -> None:
    rgps = pd.read_csv(ADMIN / "inss_aeps_benefits_issued_2025.csv")
    rgps_avg = rgps["rgps_benefits_issued"].mean()
    bpc_avg = rgps["bpc_assistance_benefits_issued"].mean()
    actual = annual.set_index("year").loc[2025]
    bolsa = pd.read_csv(ADMIN / "bolsa_familia_december_admin.csv")
    bolsa25 = bolsa.loc[bolsa.year.eq(2025)].iloc[0]
    ui25 = split.loc[(split.year.eq(2024)) & split.ui_full_year].iloc[0]
    ui_admin = pd.read_csv(ADMIN / "mte_unemployment_insurance_monthly.csv")
    ui_admin["year"] = ui_admin.month.str[:4].astype(int)
    ui_admin_annual = ui_admin.groupby("year", as_index=False).agg(
        parcels=("ui_formal_parcels_paid", "sum"), ui_cash_brl=("ui_formal_value_brl", "sum"))
    ui_admin_2024 = ui_admin_annual.loc[ui_admin_annual.year.eq(2024)].iloc[0]
    rows = [
        {"driver": "RGPS monthly benefits issued", "reference_period": "2025 average month", "quantity": rgps_avg,
         "cash_expenditure_reference_brl_bn": actual.RGPS, "unit_cost_proxy_brl_month": actual.RGPS * 1e9 / (rgps_avg * 12),
         "status": "admin quantity available for one year; unit-cost proxy, not estimated elasticity"},
        {"driver": "BPC monthly benefits issued", "reference_period": "2025 average month", "quantity": bpc_avg,
         "cash_expenditure_reference_brl_bn": actual.BPC, "unit_cost_proxy_brl_month": actual.BPC * 1e9 / (bpc_avg * 12),
         "status": "admin quantity available for one year; unit-cost proxy, not estimated elasticity"},
        {"driver": "Bolsa Família recipient families", "reference_period": "2025 December", "quantity": bolsa25.families,
         "cash_expenditure_reference_brl_bn": actual.Bolsa_Familia,
         "unit_cost_proxy_brl_month": actual.Bolsa_Familia * 1e9 / (bolsa25.families * 12),
         "status": "December snapshot; AL uses November 2025 because December workbook unavailable"},
        {"driver": "Formal unemployment insurance installments", "reference_period": "2024 full year",
         "quantity": ui_admin_2024.parcels, "cash_expenditure_reference_brl_bn": ui_admin_2024.ui_cash_brl / 1e9,
         "unit_cost_proxy_brl_month": ui_admin_2024.ui_cash_brl / ui_admin_2024.parcels,
         "status": f"MTE formal-worker cash R$bn={ui25.ui_bn:.3f}; RTN combined abono+UI cash R$bn={ui25.Abono_UI_combined:.3f}; scope differs"},
        {"driver": "Wage bonus", "reference_period": "2008–2024", "quantity": np.nan,
         "cash_expenditure_reference_brl_bn": np.nan, "unit_cost_proxy_brl_month": np.nan,
         "status": "RTN abono+UI account less MTE formal UI cash; derived residual, not separately reported Treasury cash"},
    ]
    pd.DataFrame(rows).to_csv(OUT / "administrative_driver_diagnostics.csv", index=False, float_format="%.6f")


def _unanchored_official_comparison(annual: pd.DataFrame, rates: dict[str, float], split: pd.DataFrame) -> pd.DataFrame:
    """Two-year pseudo-out-of-sample check before anchoring projections to the PLOA."""
    history = annual.set_index("year")
    row2025 = history.loc[2025]
    full_split = split[split.ui_full_year].sort_values("year")
    split2024 = full_split.iloc[-1]
    ui_share = float(split2024.Unemployment_insurance_real2025 /
                     (split2024.Unemployment_insurance_real2025 + split2024.Wage_bonus_residual_real2025))
    values = {c: float(row2025[c]) for c in HISTORY_COMPONENTS}
    values["Unemployment_insurance"] = values.pop("Abono_UI_combined") * ui_share
    values["Wage_bonus_residual"] = float(row2025.Abono_UI_combined) * (1 - ui_share)
    values.pop("Abono_UI_combined", None)
    rows = []
    # RARDP 2026 annual IPCA is used as a nominal deflator proxy; PLOA supplies the 2027 GDP deflator.
    for year, defl in [(2026, 0.0526), (2027, 0.054)]:
        for component in FORECAST_COMPONENTS:
            values[component] *= (1 + float(np.clip(rates.get(component, 0.0), -0.2, .2))) * (1 + defl)
        total = sum(values.values())
        if year == 2026:
            benchmark, label = 2694.4675, "Treasury RARDP 2026 fifth bimonthly projection"
        else:
            benchmark, label = PLOA_CASH_TOTAL, "PLOA 2027 cash/financial projection"
        rows.append({"forecast_year": year, "forecast_vintage": "training data through 2025; no policy cap applied",
                     "model_forecast_brl_bn": total, "official_benchmark_brl_bn": benchmark,
                     "benchmark": label, "error_brl_bn": total - benchmark,
                     "error_pct": (total / benchmark - 1) * 100,
                     "benchmark_scope_note": "PLOA/RTN cash perimeter close but not identical; component history is value paid"})
        if year == 2027:
            rows.append({"forecast_year": 2027, "forecast_vintage": "training data through 2025; no policy cap applied",
                         "model_forecast_brl_bn": total, "official_benchmark_brl_bn": 2806.9,
                         "benchmark": "IFI 2027 cash/financial projection",
                         "error_brl_bn": total - 2806.9, "error_pct": (total / 2806.9 - 1) * 100,
                         "benchmark_scope_note": "PLOA/IFI uses different macro, revenue and spending assumptions"})
    result = pd.DataFrame(rows)
    result.to_csv(OUT / "model_vs_official_benchmarks.csv", index=False, float_format="%.6f")
    return result


def build_sensitivity(rates: dict[str, float], interest: float) -> pd.DataFrame:
    rows = []
    # One-at-a-time and joint transparent scenario grid for the central PEC interpretation.
    for rg in (0.02, 0.03, 0.04):
        for dr in (-0.01, 0.0, 0.01):
            for ir in (-0.01, 0.0, 0.01):
                for outside in (0.08, (PLOA_CASH_TOTAL - PLOA_CEILING) / PLOA_CASH_TOTAL, 0.10):
                    result = simulate_scenario("PEC_non_cumulative", rates, revenue_real_growth=rg,
                                               interest_rate=interest + ir, growth_shift=dr, outside_share=outside)
                    end = result.iloc[-1]
                    rows.append({"revenue_real_growth_assumption": rg, "component_growth_shift": dr,
                                 "nominal_interest_cost_assumption": interest + ir, "outside_cap_share": outside,
                                 "dbgg_pct_gdp_2036": end.dbgg_pct_gdp_model,
                                 "effective_primary_balance_2036_brl_bn": end.effective_primary_balance_brl_bn,
                                 "primary_expenditure_2036_brl_bn": end.total_primary_expenditure_brl_bn,
                                 "scenario": "PEC_non_cumulative"})
    frame = pd.DataFrame(rows)
    frame.to_csv(OUT / "sensitivity_grid.csv", index=False, float_format="%.6f")
    return frame


def _make_charts(annual: pd.DataFrame, scenarios: pd.DataFrame, backtests: pd.DataFrame) -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    colors = {"LC200_baseline": "#15324b", "LC239_conditional": "#6c8e7b",
              "PEC_non_cumulative": "#db6b38", "PEC_cumulative_1.8": "#a23b47",
              "PEC_plus_LC239": "#805d93"}
    fig, ax = plt.subplots(figsize=(10.5, 6.2), dpi=180)
    for s in SCENARIOS:
        subset = scenarios[scenarios.scenario.eq(s)]
        ax.plot(subset.year, subset.inside_ceiling_spending_brl_bn, lw=2.3, color=colors[s], label=s.replace("_", " "))
    base = scenarios[scenarios.scenario.eq("LC200_baseline")]
    ax.plot(base.year, base.ceiling_brl_bn, color="#111111", lw=1.8, ls="--", label="Spending ceiling")
    ax.set(title="In-ceiling spending and legal ceiling scenarios",
           xlabel="Calendar year", ylabel="R$ billion, current prices")
    ax.grid(axis="y", alpha=.22); ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, ncol=2, loc="upper left")
    fig.tight_layout(); fig.savefig(FIG / "expenditure_ceiling_scenarios.png", bbox_inches="tight"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(10.5, 6.2), dpi=180)
    for s in SCENARIOS:
        subset = scenarios[scenarios.scenario.eq(s)]
        ax.plot(subset.year, subset.dbgg_pct_gdp_model, lw=2.3, color=colors[s], label=s.replace("_", " "))
    observed = pd.read_csv(SOURCE / "dbgg_ratio_monthly.csv")
    obs = observed[observed.month.isin(["2024-12", "2025-12", "2026-10"])]
    ax.scatter([2024, 2025, 2026], obs.dbgg_pct_gdp, color="#111111", s=28, label="BCB observed (Oct 2026 latest)", zorder=3)
    ax.set(title="Gross general government debt: observed and modeled paths",
           xlabel="Calendar year", ylabel="Percent of GDP")
    ax.grid(axis="y", alpha=.22); ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, ncol=2, loc="upper left")
    fig.tight_layout(); fig.savefig(FIG / "debt_scenarios.png", bbox_inches="tight"); plt.close(fig)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10.5, 8), dpi=180, sharex=True)
    for s in SCENARIOS:
        subset = scenarios[scenarios.scenario.eq(s)]
        ax1.plot(subset.year, subset.effective_primary_balance_brl_bn, lw=2, color=colors[s], label=s.replace("_", " "))
        ax2.plot(subset.year, subset.target_adjusted_primary_balance_brl_bn, lw=2, color=colors[s], label=s.replace("_", " "))
    ax1.axhline(0, color="#111111", lw=1); ax2.axhline(0, color="#111111", lw=1)
    target_vals, _, _ = _target_series(_macro_projection_inputs()[1])
    ax2.plot(list(target_vals), list(target_vals.values()), color="#a23b47", ls="--", lw=1.5,
             label="PLDO target center / extension")
    ax1.set(title="Effective primary balance", ylabel="R$ billion, current prices")
    ax2.set(title="Target-adjusted primary balance", xlabel="Calendar year", ylabel="R$ billion, current prices")
    for ax in (ax1, ax2):
        ax.grid(axis="y", alpha=.22); ax.spines[["top", "right"]].set_visible(False)
        ax.legend(frameon=False, ncol=3, loc="upper left", fontsize=8)
    fig.tight_layout(); fig.savefig(FIG / "primary_balance_scenarios.png", bbox_inches="tight"); plt.close(fig)

    sens = pd.read_csv(OUT / "sensitivity_grid.csv")
    fig, ax = plt.subplots(figsize=(9.5, 5.5), dpi=180)
    groups = [sens.loc[sens.component_growth_shift.eq(shift), "dbgg_pct_gdp_2036"] for shift in (-0.01, 0, 0.01)]
    ax.boxplot(groups, tick_labels=["−1 pp spending trend", "Baseline", "+1 pp spending trend"], showfliers=False,
               patch_artist=True, boxprops={"facecolor": "#dce7ee", "edgecolor": "#46657a"},
               medianprops={"color": "#db6b38", "linewidth": 2})
    ax.set(title="Sensitivity of 2036 DBGG to component-growth uncertainty",
           ylabel="DBGG, % of GDP", xlabel="Other assumptions span the revenue, interest and outside-cap grid")
    ax.grid(axis="y", alpha=.22); ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(FIG / "sensitivity_debt_2036.png", bbox_inches="tight"); plt.close(fig)

    # Historical validation chart: rolling-origin total expenditure benchmark.
    fig, ax = plt.subplots(figsize=(10.5, 5.7), dpi=180)
    selected = backtests[(backtests.method.isin(["bottom_up_naive", "bottom_up_mean3", "bottom_up_logtrend5",
                                                  "bottom_up_nested_selected", "top_down_naive", "top_down_mean3",
                                                  "top_down_logtrend5"]))]
    for name, grp in selected.groupby("method"):
        ax.plot(grp.target_year, grp.error_brl_bn, marker="o", ms=3, lw=1.5, label=name.replace("_", " "))
    ax.axhline(0, color="#111111", lw=1)
    ax.set(title="Rolling-origin one-year expenditure forecast errors",
           xlabel="Forecast year", ylabel="Error, R$ billion in 2025 prices")
    ax.grid(axis="y", alpha=.22); ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, ncol=3, loc="upper left")
    fig.tight_layout(); fig.savefig(FIG / "rolling_origin_errors.png", bbox_inches="tight"); plt.close(fig)

    # Actual RTN cash history and official-anchor projections, in constant 2027 BRL.
    fig, ax = plt.subplots(figsize=(11, 6.4), dpi=180)
    history = annual.copy()
    hist_mult = 1.04 * 1.041  # 2026/27 price-level bridge to constant 2027 BRL (assumption)
    hist_lines = history[[c + "_real2025" for c in HISTORY_COMPONENTS]].to_numpy() * hist_mult
    x_hist = history.year.to_numpy()
    proj = scenarios[scenarios.scenario.eq("PEC_non_cumulative")].sort_values("year")
    price_factor = {2027: 1.0}
    for y in range(2028, 2037): price_factor[y] = price_factor[y - 1] * 1.03
    proj_cols = []
    comp_names = [c for c in HISTORY_COMPONENTS if c != "Abono_UI_combined"]
    for c in comp_names:
        proj_cols.append(proj[f"component_{c}_brl_bn"].to_numpy() / np.array([price_factor[y] for y in proj.year]))
    ui_bonus = (proj.component_Unemployment_insurance_brl_bn + proj.component_Wage_bonus_residual_brl_bn).to_numpy() / np.array([price_factor[y] for y in proj.year])
    future = np.column_stack([proj_cols[comp_names.index(c)] for c in HISTORY_COMPONENTS if c != "Abono_UI_combined"])
    # Reinsert the combined UI/bonus row in the original historical component order.
    future_map = {c: proj[f"component_{c}_brl_bn"].to_numpy() / np.array([price_factor[y] for y in proj.year]) for c in comp_names}
    future_map["Abono_UI_combined"] = ui_bonus
    future = np.column_stack([future_map[c] for c in HISTORY_COMPONENTS])
    series_colors = ["#15324b", "#3e6f91", "#d8893e", "#9b5a89", "#619b77", "#6e83ab",
                     "#b77b6d", "#c1a64a", "#7a8f8f", "#59636e"]
    ax.stackplot(x_hist, *hist_lines.T, labels=[c.replace("_", " ") for c in HISTORY_COMPONENTS],
                 colors=series_colors, alpha=.75)
    future_x = proj.year.to_numpy()
    ax.stackplot(future_x, *future.T, colors=series_colors, alpha=.38)
    ax.axvline(2026.5, color="#263849", ls="--", lw=1.3)
    ax.text(2024.6, ax.get_ylim()[1] * .95, "PLOA 2027 cash anchor →", fontsize=9, color="#263849")
    ax.set(title="Central government primary expenditure: RTN history and PLOA-anchored path",
           xlabel="Year", ylabel="R$ billion, constant 2027 prices")
    ax.grid(axis="y", alpha=.18); ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, ncol=2, loc="upper left", fontsize=8)
    fig.tight_layout(); fig.savefig(FIG / "historical_and_projection_components.png", bbox_inches="tight"); plt.close(fig)

def _write_policy_scenario_registry() -> None:
    frame = pd.DataFrame([{
        "scenario": row["scenario"],
        "display_name": row["label"],
        "classification": row["classification"],
        "included_policy_modules": "+".join(row["includes"]),
        "additivity_note": row["additivity_note"],
    } for row in SCENARIO_REGISTRY])
    frame.to_csv(OUT / "policy_scenario_registry.csv", index=False)


def build_plan_savings_comparison(scenarios: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Measure each plan against LC 200, then expose the combined-plan overlap."""
    base = scenarios.loc[scenarios.scenario.eq("LC200_baseline"), [
        "year", "total_primary_expenditure_brl_bn", "effective_primary_balance_brl_bn",
        "target_adjusted_primary_balance_brl_bn", "dbgg_pct_gdp_model",
    ]].rename(columns={
        "total_primary_expenditure_brl_bn": "baseline_spending_brl_bn",
        "effective_primary_balance_brl_bn": "baseline_effective_primary_balance_brl_bn",
        "target_adjusted_primary_balance_brl_bn": "baseline_target_adjusted_primary_balance_brl_bn",
        "dbgg_pct_gdp_model": "baseline_dbgg_pct_gdp",
    })
    if base.empty:
        raise ValueError("LC200 baseline is required to calculate plan savings")

    frames = []
    for meta in SCENARIO_REGISTRY:
        current = scenarios.loc[scenarios.scenario.eq(meta["scenario"])].copy()
        merged = current.merge(base, on="year", validate="one_to_one")
        merged = merged.sort_values("year")
        annual = merged.baseline_spending_brl_bn - merged.total_primary_expenditure_brl_bn
        # Report cumulative savings in 2027 purchasing power, not as an undiscounted nominal sum.
        deflator_to_2027 = np.array([1.03 ** (int(y) - 2027) for y in merged.year])
        real_annual = annual.to_numpy() / deflator_to_2027
        merged["scenario_label"] = meta["label"]
        merged["classification"] = meta["classification"]
        merged["included_policy_modules"] = "+".join(meta["includes"])
        merged["annual_savings_nominal_brl_bn"] = annual.to_numpy()
        merged["annual_savings_real2027_brl_bn"] = real_annual
        merged["cumulative_savings_real2027_brl_bn"] = np.cumsum(real_annual)
        merged["annual_savings_pct_of_baseline"] = annual / merged.baseline_spending_brl_bn * 100
        merged["effective_primary_balance_improvement_brl_bn"] = (
            merged.effective_primary_balance_brl_bn - merged.baseline_effective_primary_balance_brl_bn)
        merged["target_adjusted_primary_balance_improvement_brl_bn"] = (
            merged.target_adjusted_primary_balance_brl_bn - merged.baseline_target_adjusted_primary_balance_brl_bn)
        merged["dbgg_change_vs_lc200_pct_points"] = merged.dbgg_pct_gdp_model - merged.baseline_dbgg_pct_gdp
        frames.append(merged)
    savings = pd.concat(frames, ignore_index=True)

    wide_nominal = savings.pivot(index="year", columns="scenario", values="annual_savings_nominal_brl_bn")
    wide_cumulative = savings.pivot(index="year", columns="scenario", values="cumulative_savings_real2027_brl_bn")
    interaction_rows = []
    for year in wide_nominal.index:
        lc239 = float(wide_nominal.loc[year, "LC239_conditional"])
        pec = float(wide_nominal.loc[year, "PEC_non_cumulative"])
        combined = float(wide_nominal.loc[year, "PEC_plus_LC239"])
        lc239_real = float(wide_cumulative.loc[year, "LC239_conditional"])
        pec_real = float(wide_cumulative.loc[year, "PEC_non_cumulative"])
        combined_real = float(wide_cumulative.loc[year, "PEC_plus_LC239"])
        interaction_rows.append({
            "year": int(year),
            "lc239_standalone_annual_savings_brl_bn": lc239,
            "pec_standalone_annual_savings_brl_bn": pec,
            "standalone_sum_annual_savings_brl_bn": lc239 + pec,
            "combined_annual_savings_brl_bn": combined,
            "interaction_annual_combined_minus_standalone_sum_brl_bn": combined - lc239 - pec,
            "pec_marginal_annual_saving_on_lc239_brl_bn": combined - lc239,
            "lc239_marginal_annual_saving_on_pec_brl_bn": combined - pec,
            "lc239_standalone_cumulative_real2027_brl_bn": lc239_real,
            "pec_standalone_cumulative_real2027_brl_bn": pec_real,
            "standalone_sum_cumulative_real2027_brl_bn": lc239_real + pec_real,
            "combined_cumulative_real2027_brl_bn": combined_real,
            "interaction_cumulative_combined_minus_standalone_sum_real2027_brl_bn": combined_real - lc239_real - pec_real,
            "pec_marginal_cumulative_on_lc239_real2027_brl_bn": combined_real - lc239_real,
            "lc239_marginal_cumulative_on_pec_real2027_brl_bn": combined_real - pec_real,
        })
    interactions = pd.DataFrame(interaction_rows)
    savings.to_csv(OUT / "plan_savings_comparison.csv", index=False, float_format="%.6f")
    interactions.to_csv(OUT / "plan_interactions.csv", index=False, float_format="%.6f")
    _write_policy_scenario_registry()
    return savings, interactions


def build_category_spending_scenarios(scenarios: pd.DataFrame) -> pd.DataFrame:
    """Reconcile mandatory/flow-controlled and discretionary paths under explicit allocations.

    The fiscal rules constrain aggregate spending; they do not identify the allocation
    of cuts across categories. We therefore publish unconstrained demand plus two
    accounting allocations, never as estimated component execution.
    """
    component_columns = {c: f"component_{c}_brl_bn" for c in FORECAST_COMPONENTS}
    mandatory_components = [c for c in FORECAST_COMPONENTS if c != "Discretionary"]
    rows = []
    for _, item in scenarios.iterrows():
        mandatory_demand = float(sum(item[component_columns[c]] for c in mandatory_components))
        discretionary_demand = float(item[component_columns["Discretionary"]])
        outside_share = float(item.outside_cap_share_assumption)
        mandatory_inside_demand = mandatory_demand * (1 - outside_share)
        discretionary_inside_demand = discretionary_demand * (1 - outside_share)
        inside_nonfund = float(item.inside_ceiling_nonfund_spending_brl_bn)
        fund = float(item.pec_investment_fund_reallocation_brl_bn)

        # The demand-only path does not impose the ceiling and is common across rules.
        rows.append({
            "scenario": item.scenario, "scenario_label": next(m["label"] for m in SCENARIO_REGISTRY if m["scenario"] == item.scenario),
            "year": int(item.year), "allocation_rule": "unconstrained_demand",
            "mandatory_flow_controlled_brl_bn": mandatory_demand,
            "discretionary_brl_bn": discretionary_demand,
            "pec_investment_fund_brl_bn": 0.0,
            "total_grouped_spending_brl_bn": mandatory_demand + discretionary_demand,
            "scenario_total_primary_expenditure_brl_bn": float(item.unconstrained_primary_expenditure_brl_bn),
            "allocation_reconciliation_error_brl_bn": 0.0,
            "mandatory_flow_controlled_demand_brl_bn": mandatory_demand,
            "discretionary_demand_brl_bn": discretionary_demand,
            "allocation_note": "Unconstrained component demand; the legal expenditure ceiling is not allocated.",
        })

        # Under both cap-adjusted cases, out-of-ceiling expenditure remains at the
        # model's uniform-share proxy. The investment fund is shown as its own group.
        mandatory_outside = mandatory_demand * outside_share
        discretionary_outside = discretionary_demand * outside_share

        # Alternative 1: preserve mandatory/flow-controlled spending first; discretionary
        # absorbs the in-ceiling reduction until exhausted, then mandatory pressure appears.
        mandatory_inside_discretionary_first = min(mandatory_inside_demand, inside_nonfund)
        discretionary_inside_discretionary_first = min(
            discretionary_inside_demand,
            max(0.0, inside_nonfund - mandatory_inside_discretionary_first),
        )
        mandatory_first_total = (mandatory_outside + mandatory_inside_discretionary_first
                                 + discretionary_outside + discretionary_inside_discretionary_first + fund)
        rows.append({
            "scenario": item.scenario, "scenario_label": next(m["label"] for m in SCENARIO_REGISTRY if m["scenario"] == item.scenario),
            "year": int(item.year), "allocation_rule": "discretionary_first",
            "mandatory_flow_controlled_brl_bn": mandatory_outside + mandatory_inside_discretionary_first,
            "discretionary_brl_bn": discretionary_outside + discretionary_inside_discretionary_first,
            "pec_investment_fund_brl_bn": fund,
            "total_grouped_spending_brl_bn": mandatory_first_total,
            "scenario_total_primary_expenditure_brl_bn": float(item.total_primary_expenditure_brl_bn),
            "allocation_reconciliation_error_brl_bn": mandatory_first_total - float(item.total_primary_expenditure_brl_bn),
            "mandatory_flow_controlled_demand_brl_bn": mandatory_demand,
            "discretionary_demand_brl_bn": discretionary_demand,
            "allocation_note": "Accounting scenario: mandatory/flow-controlled spending absorbs cuts only after discretionary in-ceiling spending is exhausted; cross-cutting floors remain unassigned within categories.",
        })

        # Alternative 2: spread the in-ceiling nonfund outturn proportionally over
        # the two group demands. This is a neutral accounting allocation, not execution data.
        in_cap_demand = mandatory_inside_demand + discretionary_inside_demand
        scale = inside_nonfund / in_cap_demand if in_cap_demand > 0 else 0.0
        mandatory_pro_rata = mandatory_outside + mandatory_inside_demand * scale
        discretionary_pro_rata = discretionary_outside + discretionary_inside_demand * scale
        prorata_total = mandatory_pro_rata + discretionary_pro_rata + fund
        rows.append({
            "scenario": item.scenario, "scenario_label": next(m["label"] for m in SCENARIO_REGISTRY if m["scenario"] == item.scenario),
            "year": int(item.year), "allocation_rule": "pro_rata",
            "mandatory_flow_controlled_brl_bn": mandatory_pro_rata,
            "discretionary_brl_bn": discretionary_pro_rata,
            "pec_investment_fund_brl_bn": fund,
            "total_grouped_spending_brl_bn": prorata_total,
            "scenario_total_primary_expenditure_brl_bn": float(item.total_primary_expenditure_brl_bn),
            "allocation_reconciliation_error_brl_bn": prorata_total - float(item.total_primary_expenditure_brl_bn),
            "mandatory_flow_controlled_demand_brl_bn": mandatory_demand,
            "discretionary_demand_brl_bn": discretionary_demand,
            "allocation_note": "Accounting scenario: in-ceiling nonfund outturn allocated pro rata to mandatory/flow-controlled and discretionary demand; cross-cutting floors are not attributed by category.",
        })

    frame = pd.DataFrame(rows)
    frame.to_csv(OUT / "component_group_scenario_paths.csv", index=False, float_format="%.6f")
    return frame


def _make_savings_chart(savings: pd.DataFrame) -> None:
    fig, axes = plt.subplots(2, 1, figsize=(11, 8.6), dpi=180, sharex=True)
    for meta in SCENARIO_REGISTRY:
        subset = savings.loc[savings.scenario.eq(meta["scenario"])].sort_values("year")
        axes[0].plot(subset.year, subset.annual_savings_nominal_brl_bn, lw=2.2,
                     color=meta["color"], label=meta["label"])
        axes[1].plot(subset.year, subset.cumulative_savings_real2027_brl_bn, lw=2.2,
                     color=meta["color"], label=meta["label"])
    axes[0].axhline(0, color="#111111", lw=1)
    axes[0].set(title="Annual primary-spending savings against LC 200", ylabel="R$ billion, current prices")
    axes[1].axhline(0, color="#111111", lw=1)
    axes[1].set(title="Cumulative primary-spending savings against LC 200", xlabel="Year",
                ylabel="R$ billion, constant 2027 prices")
    for ax in axes:
        ax.grid(axis="y", alpha=.22)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].legend(frameon=False, ncol=2, loc="upper left", fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "scenario_savings_all_plans.png", bbox_inches="tight")
    plt.close(fig)


def _make_category_spending_chart(category_paths: pd.DataFrame) -> None:
    paths = category_paths.loc[category_paths.allocation_rule.eq("discretionary_first")]
    fig, axes = plt.subplots(2, 1, figsize=(11, 8.6), dpi=180, sharex=True)
    for meta in SCENARIO_REGISTRY:
        subset = paths.loc[paths.scenario.eq(meta["scenario"])].sort_values("year")
        axes[0].plot(subset.year, subset.mandatory_flow_controlled_brl_bn, lw=2.2,
                     color=meta["color"], label=meta["label"])
        axes[1].plot(subset.year, subset.discretionary_brl_bn, lw=2.2,
                     color=meta["color"], label=meta["label"])
    axes[0].set(title="Mandatory / flow-controlled spending: discretionary-first allocation",
                ylabel="R$ billion, current prices")
    axes[1].set(title="Discretionary spending: discretionary-first allocation", xlabel="Year",
                ylabel="R$ billion, current prices")
    for ax in axes:
        ax.grid(axis="y", alpha=.22)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].legend(frameon=False, ncol=2, loc="upper left", fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "mandatory_discretionary_scenarios.png", bbox_inches="tight")
    plt.close(fig)


def _dashboard(scenarios: pd.DataFrame, backtest_scores: pd.DataFrame,
               savings: pd.DataFrame, interactions: pd.DataFrame,
               category_paths: pd.DataFrame) -> None:
    # Keep the self-contained page light by embedding only the fields it renders.
    savings_fields = [
        "year", "scenario", "scenario_label", "annual_savings_nominal_brl_bn",
        "cumulative_savings_real2027_brl_bn", "effective_primary_balance_improvement_brl_bn",
        "dbgg_change_vs_lc200_pct_points", "additional_unallocated_pec_cut_required_brl_bn",
    ]
    interaction_fields = [
        "year", "lc239_standalone_annual_savings_brl_bn", "pec_standalone_annual_savings_brl_bn",
        "standalone_sum_annual_savings_brl_bn", "combined_annual_savings_brl_bn",
        "interaction_annual_combined_minus_standalone_sum_brl_bn",
        "pec_marginal_annual_saving_on_lc239_brl_bn", "lc239_marginal_annual_saving_on_pec_brl_bn",
        "lc239_standalone_cumulative_real2027_brl_bn", "pec_standalone_cumulative_real2027_brl_bn",
        "standalone_sum_cumulative_real2027_brl_bn", "combined_cumulative_real2027_brl_bn",
        "interaction_cumulative_combined_minus_standalone_sum_real2027_brl_bn",
        "pec_marginal_cumulative_on_lc239_real2027_brl_bn", "lc239_marginal_cumulative_on_pec_real2027_brl_bn",
    ]
    category_fields = [
        "scenario", "scenario_label", "year", "allocation_rule",
        "mandatory_flow_controlled_brl_bn", "discretionary_brl_bn", "pec_investment_fund_brl_bn",
        "total_grouped_spending_brl_bn", "scenario_total_primary_expenditure_brl_bn",
    ]
    payload = {
        "scenarios": scenarios[["scenario", "year", "dbgg_pct_gdp_model"]].to_dict(orient="records"),
        "scores": backtest_scores[["period", "component", "method", "n_forecasts", "mape_pct",
                                    "rmse_real2025_brl_bn"]].to_dict(orient="records"),
        "savings": savings[savings_fields].to_dict(orient="records"),
        "interactions": interactions[interaction_fields].to_dict(orient="records"),
        "categorySpending": category_paths[category_fields].to_dict(orient="records"),
        "registry": SCENARIO_REGISTRY,
    }
    data = json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    template = (ROOT / "templates" / "dashboard.html").read_text(encoding="utf-8")
    (OUT / "dashboard.html").write_text(template.replace("__DATA__", data), encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    annual, split, _ = build_history()
    rates, _, backtest_scores, _ = estimate_and_backtest(annual, split)
    build_admin_diagnostics(annual, split)
    official_benchmark = _unanchored_official_comparison(annual, rates, split)
    _make_exclusions()
    pec_legal_mapping = _write_pec26_legal_mapping()
    _make_component_map()
    _write_floor_overlay()
    bridge, interest, _ = _historical_debt_parameters()
    scenarios = pd.concat([simulate_scenario(s, rates) for s in SCENARIOS], ignore_index=True)
    scenarios.to_csv(OUT / "annual_projection.csv", index=False, float_format="%.6f")
    sensitivity = build_sensitivity(rates, interest)
    savings, interactions = build_plan_savings_comparison(scenarios)
    category_paths = build_category_spending_scenarios(scenarios)
    benchmark = pd.read_csv(OUT / "benchmark_backtests.csv")
    bt = benchmark[benchmark.method.eq("bottom_up_logtrend5")].copy()
    bt["ape_pct"] = (bt.error_brl_bn / bt.actual_real2025_brl_bn).abs() * 100
    bt_all = {"n": len(bt), "mape_pct": float(bt.ape_pct.mean()),
              "mae_real2025_brl_bn": float(bt.error_brl_bn.abs().mean()),
              "rmse_real2025_brl_bn": float(np.sqrt(np.mean(bt.error_brl_bn ** 2)))}
    bt_pre = bt[bt.target_year.le(2019)]
    bt_post = bt[bt.target_year.ge(2020)]
    # Report aggregate benchmark methods and the component-wise selected strategy side by side.
    method_summary = []
    for method, group in benchmark.groupby("method"):
        group = group.copy()
        group["ape_pct"] = (group.error_brl_bn / group.actual_real2025_brl_bn).abs() * 100
        for period, subset in (("all", group),
                               ("validation_2014_2023", group[group.target_year.le(2023)]),
                               ("holdout_2024_2025", group[group.target_year.ge(2024)])):
            if subset.empty:
                continue
            method_summary.append({"method": method, "period": period, "n_forecasts": len(subset),
                                   "mape_pct": float(subset.ape_pct.mean()),
                                   "mae_real2025_brl_bn": float(subset.error_brl_bn.abs().mean()),
                                   "rmse_real2025_brl_bn": float(np.sqrt(np.mean(subset.error_brl_bn ** 2)))})
    method_summary = pd.DataFrame(method_summary)
    method_summary.to_csv(OUT / "benchmark_method_summary.csv", index=False, float_format="%.6f")
    component_selected = method_summary[method_summary.method.eq("bottom_up_nested_selected")].set_index("period")
    component_selected_all = component_selected.loc["all"].to_dict()
    component_selected_validation = component_selected.loc["validation_2014_2023"].to_dict()
    component_selected_holdout = component_selected.loc["holdout_2024_2025"].to_dict()
    admin_driver_scores = pd.read_csv(OUT / "admin_driver_backtest_scores.csv")
    _make_charts(annual, scenarios, benchmark)
    _make_savings_chart(savings)
    _make_category_spending_chart(category_paths)
    _dashboard(scenarios, backtest_scores, savings, interactions, category_paths)
    # Compact annual component table from the central PEC path.
    central = scenarios[scenarios.scenario.eq("PEC_non_cumulative")]
    central.to_csv(OUT / "annual_projection_central_pec.csv", index=False, float_format="%.6f")
    report = {
        "history_start": int(annual.year.min()), "history_end": int(annual.year.max()),
        "projection_start": 2027, "projection_end": 2036,
        "historical_rows": len(annual), "forecast_scenarios": list(SCENARIOS),
        "policy_savings_definition": "LC200 total primary cash expenditure minus scenario total; cumulative savings are summed in constant 2027 prices and are not discounted present values",
        "policy_savings_cumulative_2027_2036_real2027_brl_bn": {
            row["scenario"]: float(row["cumulative_savings_real2027_brl_bn"])
            for row in savings.loc[savings.year.eq(2036), ["scenario", "cumulative_savings_real2027_brl_bn"]].to_dict(orient="records")
        },
        "pec_lc239_interaction_2036_annual_brl_bn": float(
            interactions.loc[interactions.year.eq(2036), "interaction_annual_combined_minus_standalone_sum_brl_bn"].iloc[0]),
        "pec_lc239_interaction_2027_2036_cumulative_real2027_brl_bn": float(
            interactions.loc[interactions.year.eq(2036), "interaction_cumulative_combined_minus_standalone_sum_real2027_brl_bn"].iloc[0]),
        "real_component_growth_estimates_pct": {k: round(v * 100, 4) for k, v in rates.items()},
        "public_sector_primary_bridge_estimate_pct_gdp": round(bridge * 100, 4),
        "effective_nominal_interest_proxy_estimate_pct": round(interest * 100, 4),
        "revenue_real_growth_2028_plus_assumption_pct": 3.0,
        "gdp_real_growth_2028_plus_assumption_pct": 2.3,
        "gdp_deflator_2028_plus_assumption_pct": 3.0,
        "dbgg_start_oct_2026_pct_gdp": 83.7,
        "ui_bonus_split_2024_share_ui": _split_2027_cash(split)["ui_share_2024"],
        "administrative_driver_extension_decisions": admin_driver_scores.to_dict(orient="records"),
        "pec_targeted_2027_savings_official_faq_brl_bn": PEC_TARGETED_SAVING,
        "pec_legislative_status": {
            "identifier": "PEC 26/2026",
            "initial_text_filed_date": "2026-12-08",
            "status_at_model_vintage": "Initial Senate text filed; proposal not enacted",
            "official_record_url": "https://www25.senado.leg.br/web/atividade/materias/-/materia/176820",
            "article_level_mapping_rows": len(pec_legal_mapping),
            "core_model_scope": "Lagged debt trigger, FAQ-anchored R$17.3bn non-cumulative standalone cap-gap, and 50% primary-result reinvestment; other article-level measures remain outside core scenarios when not independently quantified.",
        },
        "pec_investment_fund_is_inside_ceiling_and_target": True,
        "component_allocation_note": (
            "Unconstrained demand is by RTN account grouping; cap-adjusted mandatory/flow-controlled and "
            "discretionary outputs use discretionary-first and pro-rata accounting alternatives, not "
            "estimated realized allocations. The health and education floors remain cross-cutting."
        ),
        "category_reconciliation_max_abs_brl_bn": float(
            category_paths.loc[category_paths.allocation_rule.ne("unconstrained_demand"),
                               "allocation_reconciliation_error_brl_bn"].abs().max()
        ),
        "pec_2027_unallocated_gross_cut_needed_for_half_reinvestment_brl_bn": float(
            scenarios.query("scenario == 'PEC_non_cumulative' and year == 2027").additional_unallocated_pec_cut_required_brl_bn.iloc[0]),
        "sensitivity_rows": len(sensitivity),
        "sensitivity_dbgg_2036_min_pct": float(sensitivity.dbgg_pct_gdp_2036.min()),
        "sensitivity_dbgg_2036_max_pct": float(sensitivity.dbgg_pct_gdp_2036.max()),
        "rolling_origin_bottom_up_logtrend5_all": bt_all,
        "rolling_origin_bottom_up_logtrend5_2014_2019_mape_pct": float(bt_pre.ape_pct.mean()),
        "rolling_origin_bottom_up_logtrend5_2020_2025_mape_pct": float(bt_post.ape_pct.mean()),
        "rolling_origin_componentwise_selected_all": component_selected_all,
        "rolling_origin_componentwise_selected_validation_2014_2023": component_selected_validation,
        "rolling_origin_componentwise_selected_holdout_2024_2025": component_selected_holdout,
        "aggregate_validation_best_benchmark": "bottom_up_logtrend5; lower validation MAPE than componentwise nested selection",
        "unanchored_2027_official_benchmark_forecast_brl_bn": float(official_benchmark.loc[official_benchmark.forecast_year.eq(2027), "model_forecast_brl_bn"].iloc[0]),
        "provisional_limitations": [
            "Direct cash-trend estimates are reduced-form; only the BPC AEPS count × real issued-value extension passes both the validation and 2024–25 holdout comparisons. RGPS remains on the direct RTN trend.",
            "AEPS historical counts are year-end stocks through 2023, while monthly averages are available for 2024–25; AEPS annual issued values and Treasury cash have different timing and classification.",
            "MTE unemployment-insurance data cover formal-worker payments through 2025-04; RTN records unemployment insurance and wage bonus jointly.",
            "Wage-bonus cash is the residual of RTN combined account less MTE formal-worker insurance; this is a scope-mismatched proxy, not a separate Treasury series.",
            "The cap-excluded cash-spending share is held at the PLOA 2027 implied share; full monthly historical statutory-exclusion mapping is unavailable.",
            "Health and education floors are non-additive overlays; forward denominators are revenue-growth proxies and not full RCL/net-tax projections.",
            "Mandatory/flow-controlled versus discretionary cap-adjusted paths are accounting allocations, not estimated or observed execution; component incidence and floor attribution remain unidentified.",
            "Debt projection is a consolidated DBGG identity with a historical central-to-public primary balance bridge; future stock-flow adjustments are zero by assumption.",
            "PEC 26/2026's initial Senate text was filed on 2026-12-08 and remains a proposal, not enacted law. The central scenario uses the official FAQ's R$17.3bn standalone 2027 gap as an operational input and does not carry the temporary adjustment into the LC 200 base; the text itself specifies below-1.8% real growth and non-incorporation into the base, not a statutory R$17.3bn annual amount.",
            "The PEC's administrative, amendment, tax-expenditure, party/electoral-fund, tax-credit-offset, Fundeb, precatório, benefit-management and digital-services provisions are mapped in pec26_legal_mapping.csv; several are not separately quantified in core paths because eligible baselines, cash schedules, legal scope or tax bases are not yet reconciled.",
            "The official FAQ places the PEC investment fund inside the spending ceiling and primary target. The 2027 constraint plus half-reinvestment identity requires R$13.3bn in additional unallocated gross cuts beyond the R$21.3bn amendment/admin estimate; this residual is displayed, not assigned to components or treated as an estimated saving.",
            "Other announced PEC spending and revenue measures are catalogued separately; they are not added to core scenarios where budgetary/cash/target overlaps or annualization remain unresolved.",
        ],
    }
    (OUT / "run_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
