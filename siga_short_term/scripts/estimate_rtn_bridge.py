#!/usr/bin/env python3
"""Ponte RTN/BCB revisada: distingue informação contemporânea e modelos defasados."""
import argparse
import csv
import hashlib
import io
import json
import math
import sys
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from regress_simple import iso_date, load_bcb, metrics, month_end, month_label, month_number, ols, prepare, write_csv

ROOT = SCRIPT_DIR.parent
RTN_FIELDS = ("month", "gross_revenue_brl_mn", "revenue_sharing_brl_mn", "net_revenue_brl_mn",
              "primary_expenditure_brl_mn", "primary_balance_above_line_brl_mn")
EXPECTED_METADATA = {"source_type": "official_rtn", "scope": "central_government", "frequency": "monthly",
                     "unit": "BRL_million", "price_basis": "current", "accounting_basis": "above_the_line",
                     "balance_sign": "surplus_positive", "source_sheet": "1.1"}
IDENTITY_TOLERANCE = Decimal("0.000001")  # R$1, retaining the workbook's numeric precision.
TARGETS = ("primary", "nominal")
CONTEMPORANEOUS = "contemporaneous_revised_bridge"
LAGGED = "lagged_revised_forecast"
MODEL_TERMS = {
    "rtn_balance_only": ("intercept", "rtn_balance"),
    "ar1": ("intercept", "target_lag1"),
    "ar1_rtn_balance": ("intercept", "target_lag1", "rtn_balance"),
    "ar1_rtn_components": ("intercept", "target_lag1", "rtn_net_revenue", "rtn_primary_expenditure"),
    "ar1_rtn_balance_lagged": ("intercept", "target_lag1", "rtn_balance_lag1"),
}
AVAILABILITY = {name: (LAGGED if name in ("ar1", "ar1_rtn_balance_lagged") else CONTEMPORANEOUS) for name in MODEL_TERMS}
AVAILABILITY.update(persistence=LAGGED, bridge_gap_persistence=CONTEMPORANEOUS)
SAMPLE_FIELDS = ("month", "rtn_net_revenue_12m_pct_gdp", "rtn_primary_expenditure_12m_pct_gdp",
                 "rtn_balance_12m_pct_gdp", "rtn_balance_lag1_12m_pct_gdp", "gdp_12m_brl_mn", "gdp_lag1_12m_brl_mn",
                 "primary_balance_12m_pct_gdp", "nominal_balance_12m_pct_gdp", "primary_lag1_12m_pct_gdp", "nominal_lag1_12m_pct_gdp")


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def declared_month(value):
    return month_number(value if len(value) == 7 else iso_date(value).strftime("%Y-%m"))


def load_rtn(path, manifest_path, as_of):
    raw, metadata_raw = Path(path).read_bytes(), Path(manifest_path).read_bytes()
    metadata = json.loads(metadata_raw)
    for key, expected in EXPECTED_METADATA.items():
        if metadata.get(key) != expected:
            raise ValueError(f"Perímetro/metadado RTN incompatível: {key} deve ser {expected!r}")
    if metadata.get("columns") != list(RTN_FIELDS) or metadata.get("data_sha256") != sha256(raw):
        raise ValueError("Schema ou hash do CSV RTN diverge do manifesto de origem")
    if Decimal(str(metadata.get("identity_tolerance_brl_mn"))) != IDENTITY_TOLERANCE:
        raise ValueError("Tolerância de identidade RTN deve ser 0.000001 R$ milhão")
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    if reader.fieldnames != list(RTN_FIELDS):
        raise ValueError("Cabeçalho RTN deve conter exatamente os seis campos e sua ordem documentada")
    rows, seen, max_errors = {}, set(), [Decimal(0), Decimal(0)]
    for line, row in enumerate(reader, 2):
        try:
            if None in row or any(value is None or value.strip() == "" for value in row.values()):
                raise ValueError("Valor ausente não equivale a zero; conferir quantidade de campos")
            month = month_number(row["month"])
            if month in seen:
                raise ValueError("Mês duplicado")
            seen.add(month)
            values = {key: Decimal(row[key]) for key in RTN_FIELDS[1:]}
            if any(not value.is_finite() or not math.isfinite(float(value)) for value in values.values()):
                raise ValueError("Todos os valores devem ser finitos")
            errors = (values[RTN_FIELDS[1]] - values[RTN_FIELDS[2]] - values[RTN_FIELDS[3]],
                      values[RTN_FIELDS[3]] - values[RTN_FIELDS[4]] - values[RTN_FIELDS[5]])
            if any(abs(error) > IDENTITY_TOLERANCE for error in errors):
                raise ValueError(f"Identidade contábil falhou em {row['month']}; resíduos R$mi: {errors}")
            max_errors = [max(previous, abs(error)) for previous, error in zip(max_errors, errors)]
            if month_end(month) <= as_of:
                rows[month] = {key: float(value) for key, value in values.items()}
        except (ValueError, TypeError, InvalidOperation) as exc:
            raise ValueError(f"RTN, linha {line}: {exc}") from exc
    if not seen or not rows:
        raise ValueError("Sem observações RTN fechadas até o corte")
    if (metadata.get("row_count") != len(seen) or declared_month(metadata["observation_start"]) != min(seen)
            or declared_month(metadata["observation_end"]) != max(seen)):
        raise ValueError("Cobertura RTN diverge do manifesto")
    if len(seen) != max(seen) - min(seen) + 1:
        raise ValueError("Há meses ausentes na série RTN; não interpolar nem substituir por zero")
    return rows, {"csv_file": str(Path(path).resolve()), "sha256": sha256(raw),
                  "manifest_file": str(Path(manifest_path).resolve()), "manifest_sha256": sha256(metadata_raw),
                  "source_url": metadata.get("source_url"), "source_sha256": metadata.get("source_sha256"),
                  "source_sheet": metadata["source_sheet"], "retrieved_at_utc": metadata.get("retrieved_at_utc"),
                  "csv_rows": len(seen), "used_monthly_rows": len(rows), "first": month_label(min(rows)), "last": month_label(max(rows)),
                  "identity_max_abs_residuals_brl_mn": list(map(str, max_errors)), "identity_tolerance_brl_mn": str(IDENTITY_TOLERANCE)}


def prepare_sample(rtn, bcb, columns):
    rolling = {}
    for key in RTN_FIELDS[3:]:
        transformed = prepare({month: {"x": row[key]} for month, row in rtn.items()}, bcb, columns, "rolling12_pct_gdp")
        rolling[key] = {int(row[0]): float(row[1]) for row in transformed}
    revenue, expenditure, balance = (rolling[key] for key in RTN_FIELDS[3:])
    output = []
    for month in sorted(balance):
        previous = bcb.get(month - 1, {})
        if month - 1 not in balance or any(previous.get(column) is None for column in columns):
            continue
        output.append([month, revenue[month], expenditure[month], balance[month], balance[month - 1],
                       bcb[month]["gdp_12m_brl_million"], previous["gdp_12m_brl_million"],
                       bcb[month][columns[0]], bcb[month][columns[1]], previous[columns[0]], previous[columns[1]]])
    if not output:
        raise ValueError("Nenhuma amostra comum com janelas, PIB, alvos e defasagens por calendário")
    return np.asarray(output, dtype=float)


def design(data, target_index, name):
    values = {"intercept": np.ones(len(data)), "target_lag1": data[:, 9 + target_index],
              "rtn_net_revenue": data[:, 1], "rtn_primary_expenditure": data[:, 2],
              "rtn_balance": data[:, 3], "rtn_balance_lag1": data[:, 4]}
    return np.column_stack([values[term] for term in MODEL_TERMS[name]])


def benchmark_prediction(data, target_index, name):
    lag = data[:, 9 + target_index]
    return lag if name == "persistence" else lag + data[:, 3] - data[:, 4]


def evaluate(actual, predicted):
    actual, predicted = np.asarray(actual), np.asarray(predicted)
    sst = float(np.sum((actual - actual.mean()) ** 2))
    return dict(metrics(actual, predicted), r_squared_descriptive=1 - float(np.sum((actual - predicted) ** 2)) / sst if sst else None)


def holdout_evaluation(data):
    positions = {int(row[0]): i for i, row in enumerate(data)}
    last = int(data[-1, 0])
    test_months = range(last - 23, last + 1)
    if any(month not in positions for month in test_months):
        raise ValueError("Holdout exige os mesmos 24 meses finais contínuos")
    matrices = {(i, name): design(data, i, name) for i in range(2) for name in MODEL_TERMS}
    output = []
    for month in test_months:
        train, index = data[:, 0] < month, positions[month]
        if int(train.sum()) < 60:
            raise ValueError("Cada origem exige pelo menos 60 observações anteriores")
        for offset, target in enumerate(TARGETS):
            y = data[:, 7 + offset]
            for name, availability in AVAILABILITY.items():
                if name in MODEL_TERMS:
                    matrix = matrices[offset, name]
                    beta, _, _ = ols(matrix[train], y[train], data[train, 0])
                    prediction = float(matrix[index] @ beta)
                else:
                    prediction = float(benchmark_prediction(data[index:index + 1], offset, name)[0])
                output.append({"month": month_label(month), "target": target, "model": name, "availability": availability,
                               "actual": float(y[index]), "predicted": prediction, "error": float(y[index] - prediction),
                               "train_n": int(train.sum()) if name in MODEL_TERMS else None,
                               "train_first": month_label(int(data[train, 0].min())) if name in MODEL_TERMS else None,
                               "train_last": month_label(int(data[train, 0].max())) if name in MODEL_TERMS else None})
    result = {"first": month_label(last - 23), "last": month_label(last), "months": 24, "targets": {}}
    for target in TARGETS:
        subsets = {name: [row for row in output if row["target"] == target and row["model"] == name] for name in AVAILABILITY}
        result["targets"][target] = {}
        for name, subset in subsets.items():
            benchmark = "persistence" if AVAILABILITY[name] == LAGGED else "bridge_gap_persistence"
            benchmark_sse = sum(row["error"] ** 2 for row in subsets[benchmark])
            result["targets"][target][name] = dict(evaluate([row["actual"] for row in subset], [row["predicted"] for row in subset]),
                availability=AVAILABILITY[name], comparison_benchmark=benchmark,
                skill_relative_to_comparison_benchmark=1 - sum(row["error"] ** 2 for row in subset) / benchmark_sse if benchmark_sse else None)
    return output, result


def next_month_forecasts(data, fitted_betas, as_of):
    last, output = data[-1], []
    for offset, target in enumerate(TARGETS):
        observed = float(last[7 + offset])
        for name in ("ar1", "ar1_rtn_balance_lagged", "persistence"):
            predictors = [1.0, observed] + ([float(last[3])] if name == "ar1_rtn_balance_lagged" else [])
            prediction = observed if name == "persistence" else float(np.asarray(predictors) @ fitted_betas[target, name])
            output.append({"target": target, "model": name, "availability": LAGGED, "as_of": as_of,
                           "origin_observation_month": month_label(int(last[0])), "month": month_label(int(last[0]) + 1),
                           "horizon_months": 1, "predicted_balance_12m_pct_gdp": prediction,
                           "target_lag1_used": observed, "rtn_balance_lag1_used": float(last[3]) if name == "ar1_rtn_balance_lagged" else None,
                           "balance_sign": "surplus_positive", "real_time_validated": False})
    return output


def run(args):
    destination = Path(args.out)
    if destination.exists():
        raise ValueError("--out deve indicar diretório novo; resultados existentes não são sobrescritos")
    as_of = iso_date(args.as_of)
    if as_of > datetime.now(timezone.utc).date():
        raise ValueError("--as-of não pode estar no futuro")
    rtn, rtn_source = load_rtn(args.rtn, args.manifest, as_of)
    bcb_hash = sha256(Path(args.bcb).read_bytes())
    bcb, columns = load_bcb(args.bcb, as_of, "rolling12_pct_gdp")
    if sha256(Path(args.bcb).read_bytes()) != bcb_hash:
        raise ValueError("CSV BCB mudou durante a leitura")
    data = prepare_sample(rtn, bcb, columns)
    latest_bcb = [max(month for month, row in bcb.items() if row.get(column) is not None) for column in columns]
    if len(set([max(rtn), int(data[-1, 0]), *latest_bcb])) != 1:
        raise ValueError("RTN, alvos BCB e amostra comum terminam em meses diferentes; não extrapolar cobertura")
    holdout, validation = holdout_evaluation(data)
    coefficients, fitted, betas, models = [], [], {}, {}
    for offset, target in enumerate(TARGETS):
        y, models[target] = data[:, 7 + offset], {}
        for name, availability in AVAILABILITY.items():
            if name in MODEL_TERMS:
                matrix = design(data, offset, name)
                beta, se, residual = ols(matrix, y, data[:, 0], 11)
                betas[target, name] = beta
                prediction = y - residual
                coefficients.extend({"target": target, "model": name, "availability": availability, "term": term,
                                     "coefficient": float(b), "standard_error_hac11": float(s), "n": len(data)}
                                    for term, b, s in zip(MODEL_TERMS[name], beta, se))
            else:
                prediction = benchmark_prediction(data, offset, name)
            models[target][name] = dict(evaluate(y, prediction), availability=availability)
            fitted.extend({"month": month_label(int(row[0])), "target": target, "model": name, "availability": availability,
                           "actual": float(actual), "fitted": float(predicted), "residual": float(actual - predicted)}
                          for row, actual, predicted in zip(data, y, prediction))
    forecasts = next_month_forecasts(data, betas, args.as_of)
    sample = [dict(zip(SAMPLE_FIELDS, [month_label(int(row[0])), *map(float, row[1:])])) for row in data]
    summary = {"analysis": "Ponte RTN acima da linha / BCB abaixo da linha; dados revisados; sem Siga",
               "as_of": args.as_of, "generated_at_utc": datetime.now(timezone.utc).isoformat(), "siga_used": False,
               "scope": "Governo Central: Tesouro Nacional, Previdência e Banco Central", "balance_sign": "surplus_positive",
               "unit": "percent_gdp_accumulated_12m", "rtn_transform": "100 * soma dos 12 fluxos mensais / PIB4382 do respectivo mês",
               "target_sgs": {"primary": 5783, "nominal": 5717}, "gdp_sgs": 4382,
               "availability": AVAILABILITY, "model_terms": {key: list(value) for key, value in MODEL_TERMS.items()},
               "benchmark_formula": {"persistence": "yhat_t = y_(t-1)", "bridge_gap_persistence": "yhat_t = y_(t-1) + S_t - S_(t-1)"},
               "covariance": "HAC Bartlett, 11 defasagens mensais; correção n/(n-p)",
               "sample": {"n": len(data), "first": sample[0]["month"], "last": sample[-1]["month"],
                          "same_observations_for_all_models": True, "columns": list(SAMPLE_FIELDS)},
               "inputs": {"rtn": rtn_source, "bcb": {"file": str(Path(args.bcb).resolve()), "sha256": bcb_hash}},
               "implementation_sha256": {"estimate_rtn_bridge.py": sha256(Path(__file__).read_bytes()),
                                           "regress_simple.py": sha256((SCRIPT_DIR / "regress_simple.py").read_bytes())},
               "models": models, "holdout": validation, "forecast_month": forecasts[0]["month"],
               "r_squared_definition": "1-SSE/SST contra a média dos alvos da respectiva amostra; descritivo",
               "limitations": ["RTN é fonte STN oficial acima da linha; não é extração nem sinal antecedente do Siga Brasil.",
                               "Receita líquida menos despesa é o saldo RTN por identidade; a proximidade com o primário BCB não demonstra antecipação.",
                               "Modelos contemporâneos usam receitas/despesas/saldo realizados e revisados do próprio mês; são pontes retrospectivas pós-divulgação.",
                               "O benchmark contemporâneo conserva a diferença anterior BCB−RTN; no nominal essa diferença também inclui juros e ajustes.",
                               "Modelos defasados usam somente y e RTN anteriores ao alvo; avaliação em dados revisados não comprova desempenho com vintages em tempo real.",
                               "As datas históricas de publicação não estão reconstruídas; a origem operacional deve esperar a disponibilidade de todos os dados do mês anterior.",
                               "O saldo RTN defasado usa o PIB do mês defasado, inclusive na projeção seguinte; não requer PIB ou receita/despesa do mês previsto.",
                               "Alvos BCB já são acumulados em12meses/%PIB e não foram somados novamente; denominador comum e sobreposição limitam interpretação causal.",
                               "Resultados acima e abaixo da linha podem divergir por ajustes e discrepâncias estatísticas; o script não impõe igualdade entre eles.",
                               "A comparação principal usa persistência para modelos defasados e conservação da diferença BCB−RTN para pontes contemporâneas.",
                               "Somente AR1, AR1+saldo RTN defasado e persistência produzem projeção de um passo; sem intervalos, probabilidades ou alteração de premissas anuais."]}
    serialized = json.dumps(summary, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    destination.mkdir(parents=True, exist_ok=False)
    (destination / "summary.json").write_text(serialized, encoding="utf-8")
    for filename, rows in (("coefficients.csv", coefficients), ("sample.csv", sample), ("fitted.csv", fitted),
                           ("holdout.csv", holdout), ("forecasts.csv", forecasts)):
        write_csv(destination / filename, rows)
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rtn", default=str(ROOT / "data/rtn/2026-09/rtn_monthly.csv"))
    parser.add_argument("--manifest", required=True, help="Manifesto da extração RTN oficial com hash do CSV e perímetro")
    parser.add_argument("--bcb", default=str(ROOT / "data/bcb/bcb_monthly.csv"))
    parser.add_argument("--out", required=True, help="Novo diretório; não sobrescrever")
    parser.add_argument("--as-of", default=datetime.now(timezone.utc).date().isoformat())
    args = parser.parse_args(argv)
    try:
        summary = run(args)
    except (OSError, ValueError, TypeError, KeyError, UnicodeError, InvalidOperation) as exc:
        parser.exit(1, f"Erro: {exc}\n")
    print(json.dumps({"sample": summary["sample"], "forecast_month": summary["forecast_month"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
