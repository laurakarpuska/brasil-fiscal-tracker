#!/usr/bin/env python3
"""Benchmark BCB AR(1), sem Siga; avaliação retrospectiva com dados revisados."""
import argparse
import csv
import hashlib
import io
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

# The sibling module is shared by the CLI and imports from any working directory.
SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from regress_simple import iso_date, metrics, month_end, month_label, month_number, number, ols

ROOT = SCRIPT_DIR.parent
TARGETS = {
    "primary": {"column": "gc_primary_balance_12m_pct_gdp", "sgs_code": 5783},
    "nominal": {"column": "gc_nominal_balance_12m_pct_gdp", "sgs_code": 5717},
}
HOLDOUT_MONTHS = 24
MIN_TRAIN = 60
HAC_LAGS = 11


def digest(content):
    return hashlib.sha256(content).hexdigest()


def load_panel(path, as_of):
    """Read the exact bytes hashed; missing fiscal cells remain missing."""
    raw = Path(path).read_bytes()
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    fields = reader.fieldnames or []
    required = {"month", *(spec["column"] for spec in TARGETS.values())}
    if not required.issubset(fields) or len(fields) != len(set(fields)):
        raise ValueError(f"Cabeçalho BCB inválido; exige {sorted(required)} sem duplicação")
    rows, seen, excluded = {}, set(), []
    for line, row in enumerate(reader, 2):
        try:
            if None in row or any(value is None for value in row.values()):
                raise ValueError("Quantidade de campos inconsistente")
            month = month_number(row["month"])
            if month in seen:
                raise ValueError("Mês duplicado")
            seen.add(month)
            values = {target: None if not row[spec["column"]].strip() else number(row[spec["column"]])
                      for target, spec in TARGETS.items()}
            if month_end(month) > as_of:
                excluded.append(month_label(month))
            else:
                rows[month] = values
        except (ValueError, TypeError) as exc:
            raise ValueError(f"BCB, linha {line}: {exc}") from exc
    if not rows:
        raise ValueError("CSV BCB sem meses fechados anteriores ao corte")
    return rows, {"file": str(Path(path).resolve()), "sha256": digest(raw),
                  "csv_rows": len(seen), "months_excluded_after_cutoff": sorted(excluded)}


def lagged(series):
    """Calendar lag, never the preceding row when a month is absent."""
    pairs = [(month, series[month - 1], value) for month, value in sorted(series.items())
             if value is not None and series.get(month - 1) is not None]
    return np.asarray(pairs, dtype=float).reshape((-1, 3))


def matrix(data):
    return np.column_stack((np.ones(len(data)), data[:, 1]))


def evaluation(actual, predicted):
    actual, predicted = np.asarray(actual), np.asarray(predicted)
    total = float(np.sum((actual - actual.mean()) ** 2))
    sse = float(np.sum((actual - predicted) ** 2))
    return dict(metrics(actual, predicted), r_squared_descriptive=1 - sse / total if total else None)


def expanding_holdout(data):
    if not len(data):
        raise ValueError("Nenhum par de meses consecutivos para o AR(1)")
    last = int(data[-1, 0])
    positions = {int(row[0]): index for index, row in enumerate(data)}
    test_months = range(last - HOLDOUT_MONTHS + 1, last + 1)
    if any(month not in positions for month in test_months):
        raise ValueError("Holdout exige 24 meses finais contínuos com defasagem observada")
    design, output = matrix(data), []
    for month in test_months:
        train = data[:, 0] < month
        if int(train.sum()) < MIN_TRAIN:
            raise ValueError("Holdout exige pelo menos 60 pares mensais anteriores a cada previsão")
        index = positions[month]
        # Only preceding outcomes enter this fit; the current lag is observed y_(t-1).
        beta, _, _ = ols(design[train], data[train, 2], data[train, 0])
        output.append({"month": month_label(month), "lag_month": month_label(month - 1),
                       "actual": float(data[index, 2]), "ar1": float(design[index] @ beta),
                       "persistence": float(data[index, 1]), "train_n": int(train.sum()),
                       "train_first": month_label(int(data[train, 0].min())),
                       "train_last": month_label(int(data[train, 0].max()))})
    actual = np.asarray([row["actual"] for row in output])
    ar1 = np.asarray([row["ar1"] for row in output])
    persistence = np.asarray([row["persistence"] for row in output])
    persistence_sse = float(np.sum((actual - persistence) ** 2))
    return output, {"first": output[0]["month"], "last": output[-1]["month"],
                    "ar1": evaluation(actual, ar1), "persistence": evaluation(actual, persistence),
                    "ar1_skill_relative_to_persistence": 1 - float(np.sum((actual - ar1) ** 2)) / persistence_sse
                    if persistence_sse else None}


def write_csv(path, rows):
    with path.open("x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def run(args):
    destination = Path(args.out)
    if destination.exists():
        raise ValueError("--out deve indicar diretório novo; resultados existentes não são sobrescritos")
    as_of = iso_date(args.as_of)
    if as_of > datetime.now(timezone.utc).date():
        raise ValueError("--as-of não pode estar no futuro")
    rows, provenance = load_panel(args.bcb, as_of)
    series = {target: {month: row[target] for month, row in rows.items()} for target in TARGETS}
    observed = {target: sorted(month for month, value in values.items() if value is not None)
                for target, values in series.items()}
    if any(not months for months in observed.values()):
        raise ValueError("Ausência de observações fiscais para um dos alvos")
    if len({months[-1] for months in observed.values()}) != 1:
        raise ValueError("Últimos meses fiscais divergem entre primário e nominal; conferir cobertura")
    coefficients, holdout, forecasts, models = [], [], [], {}
    for target, spec in TARGETS.items():
        data = lagged(series[target])
        if not len(data) or int(data[-1, 0]) != observed[target][-1]:
            raise ValueError(f"{target}: último mês fiscal não possui defasagem mensal observada")
        validation_rows, validation = expanding_holdout(data)
        design = matrix(data)
        beta, se, residual = ols(design, data[:, 2], data[:, 0], HAC_LAGS)
        first, last = observed[target][0], observed[target][-1]
        models[target] = {**spec, "source_url": f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{spec['sgs_code']}/dados?formato=json",
                          "observed": {"n": len(observed[target]), "first": month_label(first), "last": month_label(last),
                                       "missing_months": [month_label(m) for m in range(first, last + 1) if series[target].get(m) is None]},
                          "estimation": {"n": len(data), "first": month_label(int(data[0, 0])), "last": month_label(last),
                                         "observations_without_calendar_lag": len(observed[target]) - len(data)},
                          "in_sample": evaluation(data[:, 2], data[:, 2] - residual), "holdout": validation}
        coefficients.extend({"target": target, "sgs_code": spec["sgs_code"], "term": term,
                             "coefficient": float(b), "standard_error_hac11": float(s), "n": len(data),
                             "sample_first": month_label(int(data[0, 0])), "sample_last": month_label(last)}
                            for term, b, s in zip(("intercept", "lag1"), beta, se))
        holdout.extend({"target": target, "sgs_code": spec["sgs_code"], **row} for row in validation_rows)
        predictions = {"ar1": float(beta @ np.asarray([1.0, series[target][last]])),
                       "persistence": float(series[target][last])}
        forecasts.extend({"target": target, "sgs_code": spec["sgs_code"], "model": model,
                          "as_of": args.as_of, "origin_month": month_label(last), "month": month_label(last + 1),
                          "horizon_months": 1, "predicted_balance_12m_pct_gdp": prediction,
                          "balance_sign": "surplus_positive", "siga_used": False}
                         for model, prediction in predictions.items())
    summary = {"benchmark": "BCB AR(1), sem Siga", "as_of": args.as_of,
               "generated_at_utc": datetime.now(timezone.utc).isoformat(),
               "model": "y_t = alpha + rho * y_(t-1)", "siga_used": False,
               "scope": "Governo Federal e Banco Central, incluindo Previdência; BCB abaixo da linha",
               "unit": "percent_gdp_accumulated_12m", "balance_sign": "surplus_positive",
               "covariance": "HAC Bartlett, 11 defasagens mensais; correção n/(n-p)",
               "validation": "retrospectiva/pseudo fora da amostra; expanding window; 24 meses finais; mínimo 60 pares de treino",
               "r_squared_definition": "1-SSE/SST, sendo SST calculado contra a média dos alvos da respectiva amostra; descritivo",
               "skill_definition": "1-SSE_AR1/SSE_persistência nos mesmos 24 meses; maior que zero favorece AR1",
               "inputs": provenance,
               "implementation_sha256": {"benchmark_bcb.py": digest(Path(__file__).read_bytes()),
                                           "regress_simple.py": digest((SCRIPT_DIR / "regress_simple.py").read_bytes())},
               "models": models,
               "forecast_month": forecasts[0]["month"],
               "limitations": ["Benchmark exclusivamente BCB; não incorpora dados nem sinais do Siga Brasil.",
                               "Dados revisados; sem vintages históricos, calibração real-time ou prova de disponibilidade na data de cada origem.",
                               "Holdout de um passo atualiza a defasagem com o valor anterior realizado/revisado; não é previsão fixa de 24 passos.",
                               "O alvo é saldo acumulado em 12 meses como % do PIB, não saldo mensal nem R$.",
                               "Janelas sobrepostas e só 24 meses de validação reduzem a informação independente; HAC11 não resolve revisões ou quebras estruturais.",
                               "A amostra integral inclui mudanças de regime e metodologia desde 1991; não há estabilidade imposta a rho.",
                               "Sem intervalos de previsão ou probabilidades; resultados pontuais não constituem calibração prospectiva."]}
    # Complete calculations and JSON validation before creating any deliverable.
    serialized = json.dumps(summary, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    destination.mkdir(parents=True, exist_ok=False)
    (destination / "summary.json").write_text(serialized, encoding="utf-8")
    write_csv(destination / "coefficients.csv", coefficients)
    write_csv(destination / "holdout.csv", holdout)
    write_csv(destination / "forecasts.csv", forecasts)
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bcb", default=str(ROOT / "data/bcb/bcb_monthly.csv"))
    parser.add_argument("--out", required=True, help="Diretório novo de saída; nunca sobrescrever")
    parser.add_argument("--as-of", default=datetime.now(timezone.utc).date().isoformat())
    args = parser.parse_args(argv)
    try:
        summary = run(args)
    except (OSError, ValueError, UnicodeError) as exc:
        parser.exit(1, f"Erro: {exc}\n")
    print(json.dumps({"benchmark": summary["benchmark"], "forecast_month": summary["forecast_month"],
                      "output": str(Path(args.out).resolve())},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
