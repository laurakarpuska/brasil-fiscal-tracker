#!/usr/bin/env python3
"""Nominal 12m/%PIB e DLSP estoque/%PIB, com perímetros GC e consolidado separados."""
import argparse
import csv
import hashlib
import io
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from estimate_siga_direct import load_siga, rolling_x
from regress_simple import iso_date, month_end, month_label, month_number, ols, write_csv

ROOT = SCRIPT_DIR.parent
SCOPES = {
    "gc": {"label": "Governo Federal + Banco Central", "nominal_ratio_code": 5717,
           "nominal_flow_code": 4573, "debt_ratio_code": 4503, "debt_stock_code": 4468},
    "spc": {"label": "Setor público consolidado", "nominal_ratio_code": 5727,
            "nominal_flow_code": 4583, "debt_ratio_code": 4513, "debt_stock_code": 4478},
}
NOMINAL_TERMS = {
    "siga_only": ("intercept", "siga_x"),
    "ar1": ("intercept", "nominal_lag1"),
    "ar1_siga": ("intercept", "nominal_lag1", "siga_x"),
    "ar1_siga_lagged": ("intercept", "nominal_lag1", "siga_x_lag1"),
}
NOMINAL_MODELS = (*NOMINAL_TERMS, "persistence")
DEBT_MODELS = ("persistence", "ar1", "drift", "bridge_zero", "bridge_fx")
FX_COLUMN = "usd_brl_buy_eop"
FX_CODE = 3695
HOLDOUT = 24
MIN_TRAIN = 60
HAC_LAGS = 11


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def finite(value):
    if value in (None, ""):
        return None
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("Valores numéricos precisam ser finitos")
    return number


def read_panel(path, required, as_of):
    raw = Path(path).read_bytes()
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    fields = reader.fieldnames or []
    if not {"month", *required}.issubset(fields) or len(fields) != len(set(fields)):
        raise ValueError(f"Colunas ausentes/duplicadas em {path}: {required}")
    rows, seen = {}, set()
    for line, record in enumerate(reader, 2):
        if None in record or any(value is None for value in record.values()):
            raise ValueError(f"Linha {line}: quantidade de campos inconsistente")
        month = month_number(record["month"])
        if month in seen:
            raise ValueError(f"Mês duplicado: {record['month']}")
        seen.add(month)
        if month_end(month) <= as_of:
            rows[month] = {field: finite(record[field]) for field in required}
    return rows, {"file": str(Path(path).resolve()), "sha256": sha256(raw), "rows_received": len(seen)}


def load_inputs(args):
    as_of = iso_date(args.as_of)
    if as_of > datetime.now(timezone.utc).date():
        raise ValueError("Data de corte futura")
    bcb_fields = ["gdp_12m_brl_million"]
    for scope in SCOPES:
        bcb_fields += [f"{scope}_nominal_balance_12m_pct_gdp", f"{scope}_nominal_balance_brl_million",
                       f"{scope}_nfsp_nominal_12m_pct_gdp", f"{scope}_nfsp_nominal_brl_million"]
    bcb, bcb_source = read_panel(args.bcb, bcb_fields, as_of)
    for month, row in bcb.items():
        gdp = row["gdp_12m_brl_million"]
        if gdp is not None and gdp <= 0:
            raise ValueError("PIB deve ser positivo")
        for scope in SCOPES:
            for unit in ("12m_pct_gdp", "brl_million"):
                balance, deficit = row[f"{scope}_nominal_balance_{unit}"], row[f"{scope}_nfsp_nominal_{unit}"]
                if (balance is None) != (deficit is None) or (balance is not None and abs(balance + deficit) > 1e-8):
                    raise ValueError(f"Sinal saldo/NFSP incompatível: {scope}, {month_label(month)}")
    debt_fields = [FX_COLUMN]
    for scope in SCOPES:
        debt_fields += [f"{scope}_net_debt_brl_million", f"{scope}_net_debt_pct_gdp"]
    debt, debt_source = read_panel(args.debt, debt_fields, as_of)
    meta_raw = Path(args.debt_manifest).read_bytes()
    meta = json.loads(meta_raw)
    if meta.get("panel", {}).get("sha256") != debt_source["sha256"]:
        raise ValueError("Hash do painel de dívida diverge do manifesto")
    expected = {FX_COLUMN: FX_CODE}
    for scope, spec in SCOPES.items():
        expected[f"{scope}_net_debt_brl_million"] = spec["debt_stock_code"]
        expected[f"{scope}_net_debt_pct_gdp"] = spec["debt_ratio_code"]
    observed = {entry["column"]: int(entry["code"]) for entry in meta.get("series", [])}
    if any(observed.get(column) != code for column, code in expected.items()):
        raise ValueError("Códigos SGS/perímetros/câmbio incompatíveis com o contrato")
    gaps = []
    for month, row in debt.items():
        if row[FX_COLUMN] is not None and row[FX_COLUMN] <= 0:
            raise ValueError("Câmbio compra fim de mês deve ser positivo")
        gdp = bcb.get(month, {}).get("gdp_12m_brl_million")
        for scope in SCOPES:
            stock, ratio = row[f"{scope}_net_debt_brl_million"], row[f"{scope}_net_debt_pct_gdp"]
            if stock is None or ratio is None or gdp is None:
                continue
            gap = 100 * stock / gdp - ratio
            if abs(gap) > 0.0051:
                raise ValueError(f"Estoque/PIB não reconcilia razão oficial: {scope}, {month_label(month)}")
            gaps.append(abs(gap))
    siga, siga_source = load_siga(args.siga, args.siga_manifest, as_of,
                                  args.allow_inferred_brl, args.allow_unconfirmed_month_close)
    x = rolling_x(siga, bcb)
    debt_source.update({"manifest_file": str(Path(args.debt_manifest).resolve()),
                        "manifest_sha256": sha256(meta_raw), "series": meta["series"],
                        "ratio_max_abs_gap_pct_gdp": max(gaps) if gaps else None})
    return bcb, debt, x, {"bcb": bcb_source, "debt": debt_source, "siga": siga_source}


def input_row(month, scope, bcb, debt, x, observed=True):
    """Calendar-indexed features. Current outcomes are required only in observed sample rows."""
    if month not in x or month - 1 not in x:
        raise ValueError("Indicador Siga ou sua defasagem mensal ausente")
    current, previous = debt.get(month, {}), debt.get(month - 1, {})
    b, bp = bcb.get(month, {}), bcb.get(month - 1, {})
    required = [b.get("gdp_12m_brl_million"), bp.get("gdp_12m_brl_million"),
                bp.get(f"{scope}_nominal_balance_12m_pct_gdp"), previous.get(f"{scope}_net_debt_brl_million"),
                previous.get(f"{scope}_net_debt_pct_gdp"), current.get(FX_COLUMN), previous.get(FX_COLUMN)]
    if any(value is None for value in required):
        raise ValueError("Insumos defasados, PIB ou câmbio ausentes")
    known = [bcb.get(j, {}).get(f"{scope}_nominal_balance_brl_million") for j in range(month - 11, month)]
    if len(known) != 11 or any(value is None for value in known):
        raise ValueError("Conversão de 12 meses exige onze fluxos mensais anteriores, sem lacunas")
    gdp, lag_gdp, nominal_lag, stock_lag, ratio_lag, fx, fx_lag = required
    if min(gdp, lag_gdp, fx, fx_lag) <= 0:
        raise ValueError("PIB e câmbio devem ser positivos")
    row = {"scope": scope, "month": month, "siga_x": x[month]["x"], "siga_x_lag1": x[month - 1]["x"],
           "nominal_lag1": nominal_lag, "debt_lag1": ratio_lag, "stock_lag1_brl_million": stock_lag,
           "gdp_brl_million": gdp, "gdp_lag1_brl_million": lag_gdp, "fx_buy_eop": fx,
           "fx_buy_eop_lag1": fx_lag, "fx_dlog": math.log(fx / fx_lag),
           "known_previous11_nominal_balance_brl_million": sum(known)}
    if observed:
        actual = [b.get(f"{scope}_nominal_balance_12m_pct_gdp"), b.get(f"{scope}_nominal_balance_brl_million"),
                  current.get(f"{scope}_net_debt_brl_million"), current.get(f"{scope}_net_debt_pct_gdp")]
        if any(value is None for value in actual):
            raise ValueError("Alvo nominal/dívida ou fluxo nominal observado ausente")
        nominal, nominal_month, stock, ratio = actual
        adjustment = stock - stock_lag + nominal_month
        row.update({"nominal": nominal, "nominal_balance_monthly_brl_million": nominal_month,
                    "debt_stock_brl_million": stock, "debt": ratio, "debt_change": ratio - ratio_lag,
                    "adjustment_brl_million": adjustment, "adjustment_pct_gdp": 100 * adjustment / gdp})
    return row


def prepare_sample(bcb, debt, x):
    samples = {scope: [] for scope in SCOPES}
    excluded = []
    for month in sorted(x):
        try:
            pair = {scope: input_row(month, scope, bcb, debt, x) for scope in SCOPES}
        except ValueError as exc:
            excluded.append({"month": month_label(month), "reason": str(exc)})
            continue
        for scope in SCOPES:
            samples[scope].append(pair[scope])
    months = [r["month"] for r in samples["gc"]]
    if not months or months != list(range(months[0], months[-1] + 1)):
        raise ValueError("Amostra comum precisa ser contínua")
    if len(months) < MIN_TRAIN + HOLDOUT:
        raise ValueError("Amostra insuficiente para treino e holdout")
    latest = []
    for scope in SCOPES:
        latest.append(max(k for k, r in bcb.items() if r.get(f"{scope}_nominal_balance_12m_pct_gdp") is not None))
        latest.append(max(k for k, r in debt.items() if r.get(f"{scope}_net_debt_pct_gdp") is not None))
    if any(month != months[-1] for month in latest):
        raise ValueError("Amostra comum não alcança o último alvo de ambos os perímetros")
    return samples, excluded


def features(row, terms):
    return [1.0 if term == "intercept" else row[term] for term in terms]


def fit_models(train):
    if len(train) < MIN_TRAIN:
        raise ValueError("Treino deve conter pelo menos 60 meses")
    times = np.array([r["month"] for r in train])
    fitted, coefficients = {}, []
    specs = [("nominal", model, terms, "nominal") for model, terms in NOMINAL_TERMS.items()]
    specs += [("net_debt", "ar1", ("intercept", "debt_lag1"), "debt"),
              ("net_debt", "drift", ("intercept",), "debt_change"),
              ("stock_flow_adjustment", "fx", ("intercept", "fx_dlog"), "adjustment_pct_gdp")]
    for target, model, terms, outcome in specs:
        X = np.array([features(row, terms) for row in train])
        y = np.array([row[outcome] for row in train])
        beta, se, _ = ols(X, y, times, HAC_LAGS)
        fitted[target, model] = (terms, beta)
        coefficients += [{"scope": train[0]["scope"], "target": target, "model": model, "term": term,
                          "coefficient": float(b), "standard_error_hac11": float(s), "n": len(train)}
                         for term, b, s in zip(terms, beta, se)]
    return fitted, coefficients


def fitted_value(fit, target, model, row):
    terms, beta = fit[target, model]
    return float(np.array(features(row, terms)) @ beta)


def bridge(row, nominal_balance_12m_pct, adjustment_pct):
    """D_t=D_(t-1)-monthly nominal surplus_t+A_t; debt is a stock, never a rolling sum."""
    gdp, prior_stock = row["gdp_brl_million"], row["stock_lag1_brl_million"]
    monthly_balance = nominal_balance_12m_pct * gdp / 100 - row["known_previous11_nominal_balance_brl_million"]
    deficit = -monthly_balance
    adjustment = adjustment_pct * gdp / 100
    stock = prior_stock + deficit + adjustment
    prior_ratio = 100 * prior_stock / row["gdp_lag1_brl_million"]
    rebased_prior = 100 * prior_stock / gdp
    result = {"prior_stock_brl_million": prior_stock, "prior_debt_ratio_official_pct": row["debt_lag1"],
              "prior_debt_ratio_from_stock_pct": prior_ratio, "gdp_lag1_brl_million": row["gdp_lag1_brl_million"],
              "gdp_brl_million": gdp, "nominal_model": "ar1_siga",
              "predicted_nominal_balance_12m_pct_gdp": nominal_balance_12m_pct,
              "known_previous11_nominal_balance_brl_million": row["known_previous11_nominal_balance_brl_million"],
              "predicted_nominal_balance_monthly_brl_million": monthly_balance,
              "predicted_nominal_deficit_monthly_brl_million": deficit,
              "fx_buy_eop": row["fx_buy_eop"], "fx_buy_eop_lag1": row["fx_buy_eop_lag1"], "fx_dlog": row["fx_dlog"],
              "predicted_adjustment_pct_gdp": adjustment_pct, "predicted_adjustment_brl_million": adjustment,
              "rounding_gap_vs_prior_official_pp": prior_ratio - row["debt_lag1"],
              "gdp_denominator_contribution_pp": rebased_prior - prior_ratio,
              "nominal_deficit_contribution_pp": 100 * deficit / gdp,
              "adjustment_contribution_pp": adjustment_pct, "predicted_stock_brl_million": stock,
              "predicted_debt_pct_gdp": 100 * stock / gdp}
    return result


def predict(fit, row):
    nominal = {name: row["nominal_lag1"] if name == "persistence" else fitted_value(fit, "nominal", name, row)
               for name in NOMINAL_MODELS}
    debt = {"persistence": row["debt_lag1"], "ar1": fitted_value(fit, "net_debt", "ar1", row),
            "drift": row["debt_lag1"] + fitted_value(fit, "net_debt", "drift", row)}
    components = {}
    for name, adj in (("bridge_zero", 0.0), ("bridge_fx", fitted_value(fit, "stock_flow_adjustment", "fx", row))):
        components[name] = bridge(row, nominal["ar1_siga"], adj)
        debt[name] = components[name]["predicted_debt_pct_gdp"]
    return {"nominal": nominal, "net_debt": debt}, components


def information_set(target, model):
    if target == "nominal" and model in ("siga_only", "ar1_siga"):
        return "conditional_on_contemporary_siga_and_gdp_revised"
    if target == "net_debt" and model.startswith("bridge"):
        return "conditional_on_contemporary_siga_gdp" + ("_and_fx_revised" if model == "bridge_fx" else "_revised")
    return "lagged_revised_information"


def prediction_rows(prediction, row, phase, train):
    out = []
    for target, models in prediction.items():
        actual = row.get("nominal" if target == "nominal" else "debt")
        for model, value in models.items():
            out.append({"phase": phase, "scope": row["scope"], "month": month_label(row["month"]),
                        "target": target, "model": model, "actual_pct_gdp": actual, "predicted_pct_gdp": value,
                        "error_pp": None if actual is None else actual - value, "train_n": len(train),
                        "train_first": month_label(train[0]["month"]), "train_last": month_label(train[-1]["month"]),
                        "unit": "balance_rolling12m_percent_gdp" if target == "nominal" else "stock_percent_gdp",
                        "information_set": information_set(target, model)})
    return out


def score(rows):
    actual = np.array([row["actual_pct_gdp"] for row in rows])
    predicted = np.array([row["predicted_pct_gdp"] for row in rows])
    error = actual - predicted
    return {"n": len(rows), "rmse_pp": float(np.sqrt(np.mean(error ** 2))), "mae_pp": float(np.mean(np.abs(error))),
            "mean_error_actual_minus_predicted_pp": float(np.mean(error))}


def run(args):
    destination = Path(args.out)
    if destination.exists():
        raise ValueError("--out exige diretório novo; não sobrescrever resultados")
    bcb, debt, x, sources = load_inputs(args)
    samples, excluded = prepare_sample(bcb, debt, x)
    first, last = samples["gc"][0]["month"], samples["gc"][-1]["month"]
    forecast_month = last + 1
    if args.forecast_month and month_number(args.forecast_month) != forecast_month:
        raise ValueError("Mês solicitado não sucede o último alvo comum")
    coefficients, fitted, holdout, forecasts, bridges = [], [], [], [], []
    for scope, sample in samples.items():
        for row in sample[-HOLDOUT:]:
            train = [r for r in sample if r["month"] < row["month"]]
            fit, _ = fit_models(train)
            prediction, components = predict(fit, row)
            holdout += prediction_rows(prediction, row, "holdout", train)
            bridges += [{"phase": "holdout", "scope": scope, "month": month_label(row["month"]), "model": name,
                         "train_n": len(train), "train_last": month_label(train[-1]["month"]), **component}
                        for name, component in components.items()]
        fit, coefs = fit_models(sample)
        coefficients += coefs
        for row in sample:
            prediction, _ = predict(fit, row)
            fitted += prediction_rows(prediction, row, "full_sample_fit", sample)
        future = input_row(forecast_month, scope, bcb, debt, x, observed=False)
        prediction, components = predict(fit, future)
        forecasts += prediction_rows(prediction, future, "forecast", sample)
        bridges += [{"phase": "forecast", "scope": scope, "month": month_label(forecast_month), "model": name,
                     "train_n": len(sample), "train_last": month_label(last), **component}
                    for name, component in components.items()]
    for row in forecasts:
        row["as_of"] = args.as_of
    validation = {}
    for scope in SCOPES:
        validation[scope] = {}
        for target, models in (("nominal", NOMINAL_MODELS), ("net_debt", DEBT_MODELS)):
            validation[scope][target] = {}
            for model in models:
                rows = [row for row in holdout if (row["scope"], row["target"], row["model"]) == (scope, target, model)]
                validation[scope][target][model] = score(rows)
            base = validation[scope][target]["persistence"]["rmse_pp"]
            for model in models:
                metrics = validation[scope][target][model]
                metrics["rmse_reduction_vs_persistence_pct"] = 100 * (1 - metrics["rmse_pp"] / base)
    sample_rows = [{**row, "month": month_label(row["month"])} for sample in samples.values() for row in sample]
    summary = {
        "analysis": "Forecast nominal em 12 meses/%PIB e DLSP estoque/%PIB, por perímetro", "as_of": args.as_of,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(), "forecast_month": month_label(forecast_month),
        "scopes": SCOPES, "sample": {"first": month_label(first), "last": month_label(last), "n_months": len(samples["gc"]),
                                      "common_across_scopes_targets_models": True},
        "holdout": {"first": month_label(last - HOLDOUT + 1), "last": month_label(last), "months": HOLDOUT,
                    "train_first_n": len(samples["gc"]) - HOLDOUT, "train_last_n": len(samples["gc"]) - 1,
                    "expanding_strictly_prior": True, "scores": validation},
        "nominal_models": {k: list(v) for k, v in NOMINAL_TERMS.items()}, "nominal_benchmark": "persistence",
        "debt_models": list(DEBT_MODELS), "bridge_nominal_model_fixed_before_debt_model_results": "ar1_siga",
        "bridge_identity": "D_t=D_(t-1)-nominal_balance_monthly_t+adjustment_t; ratio_t=100D_t/GDP4382_t",
        "monthly_conversion": "nominal_balance_monthly=forecast_balance12m_pct*GDP4382/100-sum(previous11monthly_balances)",
        "fx_adjustment_model": "100*(D_t-D_(t-1)+nominal_balance_monthly_t)/GDP4382_t=alpha+beta*log(FX3695_t/FX3695_(t-1))+error",
        "fx_code": FX_CODE, "fx_column": FX_COLUMN,
        "fx_choice_basis": "BCB Manual Estatísticas Fiscais, p. 10: obrigações e haveres externos usam câmbio de compra do fim do período; escolha anterior aos resultados da ponte cambial, sem comparação de desempenho entre compra e venda.",
        "methodology_url": "https://www.bcb.gov.br/ftp/infecon/Estatisticasfiscais.pdf",
        "covariance": "HAC Bartlett, 11 defasagens; correção n/(n-p); valores pontuais sem intervalos de previsão",
        "automatic_model_selection": False, "stock_rolling_sum_applied": False,
        "nominal_sign": "surplus_positive", "net_debt_sign": "positive_net_liability_stock",
        "sources": sources, "excluded_candidate_months": excluded,
        "implementation_sha256": {name: sha256((SCRIPT_DIR / name).read_bytes()) for name in
                                   ("estimate_nominal_debt.py", "estimate_siga_direct.py", "regress_simple.py")},
        "limitations": [
            "DLSP é estoque no fim do mês; apenas o denominador é PIB em 12 meses. Não somar estoques mensais.",
            "GC e consolidado são perímetros distintos; cada ponte utiliza o próprio nominal e estoque.",
            "Siga é execução federal; no consolidado funciona como proxy parcial, não cobre governos regionais/estatais integralmente.",
            "Nominal e DLSP são versões revisadas; holdout não reconstrói vintages de publicação.",
            "O bloco de 24 meses já foi consultado na comparação nominal anterior; não é validação final independente da escolha do modelo nominal que alimenta a ponte. Cada coeficiente rolling usa somente observações anteriores ao mês avaliado.",
            "Pontes são condicionais ao Siga e PIB do próprio mês; a ponte FX também condiciona no câmbio observado do mês.",
            "Ajuste residual reúne efeitos cambiais, patrimoniais, reconhecimentos e outros fatores. A regressão FX não mede exposição cambial causal nem reproduz a carteira pública.",
            "A ponte zero impõe ajuste residual zero como benchmark; não afirma ausência real de ajustes.",
            "Razões oficiais arredondadas podem divergir em até 0,005 p.p. da razão estoque/PIB; a decomposição preserva essa diferença.",
            "Unidade Siga inferida e fechamento não observado permanecem hipóteses explícitas; novembro parcial excluído.",
            "HAC com 11 defasagens não resolve quebras, revisões, janelas sobrepostas ou a informação limitada de 24 meses. Sem seleção automática por holdout.",
        ],
    }
    serialized = json.dumps(summary, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    destination.mkdir(parents=True, exist_ok=False)
    (destination / "summary.json").write_text(serialized, encoding="utf-8")
    for name, rows in (("sample.csv", sample_rows), ("coefficients.csv", coefficients), ("fitted.csv", fitted),
                       ("holdout.csv", holdout), ("forecasts.csv", forecasts), ("debt_bridge_components.csv", bridges)):
        write_csv(destination / name, rows)
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--siga", default=str(ROOT / "data/siga_direct/multiyear_2026-11-23/monthly.csv"))
    parser.add_argument("--siga-manifest", default=str(ROOT / "data/siga_direct/multiyear_2026-11-23/manifest.json"))
    parser.add_argument("--bcb", default=str(ROOT / "data/bcb/bcb_monthly.csv"))
    parser.add_argument("--debt", default=str(ROOT / "data/bcb_debt/2026-11-23/monthly.csv"))
    parser.add_argument("--debt-manifest", default=str(ROOT / "data/bcb_debt/2026-11-23/manifest.json"))
    parser.add_argument("--allow-inferred-brl", action="store_true")
    parser.add_argument("--allow-unconfirmed-month-close", action="store_true")
    parser.add_argument("--as-of", default=datetime.now(timezone.utc).date().isoformat())
    parser.add_argument("--forecast-month")
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    try:
        summary = run(args)
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.exit(1, f"Erro: {exc}\n")
    print(json.dumps({"sample": summary["sample"], "forecast_month": summary["forecast_month"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
