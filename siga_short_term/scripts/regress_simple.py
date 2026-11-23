#!/usr/bin/env python3
"""OLS Siga/BCB retrospectiva; exige CSV mensal real e não reconstrói vintages."""
import argparse
import calendar
import csv
import json
import math
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
REVENUE = "revenue_primary_net_transfers_brl_mn"
EXPENDITURE = "expenditure_primary_cash_brl_mn"
COMMON = {"month", EXPENDITURE, "coverage", "data_through", "source_url", "retrieved_at"}
TARGETS = ("primary", "nominal")


def month_number(value):
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", value):
        raise ValueError(f"Mês inválido: {value!r}; esperado YYYY-MM")
    year, month = map(int, value.split("-"))
    date(year, month, 1)
    return year * 12 + month - 1


def month_label(number):
    return f"{number // 12:04d}-{number % 12 + 1:02d}"


def month_end(number):
    year, month = number // 12, number % 12 + 1
    return date(year, month, calendar.monthrange(year, month)[1])


def iso_date(value):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError(f"Data inválida: {value!r}; esperado YYYY-MM-DD")
    return date.fromisoformat(value)


def number(value):
    if value is None or value.strip() == "":
        raise ValueError("Valor ausente não equivale a zero")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("Valor numérico deve ser finito")
    return result


def load_siga(path, as_of, regressor="primary_balance"):
    rows = {}
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames or []
        expected = COMMON | ({REVENUE} if regressor == "primary_balance" else set())
        if not expected.issubset(fields) or set(fields) - (COMMON | {REVENUE}) or len(fields) != len(set(fields)):
            raise ValueError(f"Cabeçalho Siga inválido; campos exigidos: {sorted(expected)}")
        for line, row in enumerate(reader, 2):
            try:
                if None in row or any(value is None for value in row.values()):
                    raise ValueError("Quantidade de campos inconsistente")
                month = month_number(row["month"])
                if month in rows:
                    raise ValueError("Mês duplicado")
                through = iso_date(row["data_through"])
                stamp = datetime.fromisoformat(row["retrieved_at"].replace("Z", "+00:00"))
                if stamp.tzinfo is None or stamp.utcoffset() is None:
                    raise ValueError("retrieved_at exige timezone")
                retrieved_day = stamp.astimezone(ZoneInfo("America/Sao_Paulo")).date()
                if row["coverage"] != "closed" or through < month_end(month):
                    raise ValueError("Exigido mês fechado e data_through cobrindo o fim do mês")
                if through > retrieved_day or retrieved_day > as_of or month_end(month) > as_of or stamp > datetime.now(timezone.utc):
                    raise ValueError("Data futura ou posterior à extração/corte")
                source = urlparse(row["source_url"])
                if source.scheme not in ("http", "https") or not source.hostname or source.username or source.password:
                    raise ValueError("source_url deve conter URL HTTP(S) fornecida pela fonte")
                expenditure = number(row[EXPENDITURE])
                x = number(row[REVENUE]) - expenditure if regressor == "primary_balance" else expenditure
                if REVENUE in row and row[REVENUE].strip():
                    number(row[REVENUE])
                rows[month] = dict(row, x=x)
            except (ValueError, TypeError) as exc:
                raise ValueError(f"Siga, linha {line}: {exc}") from exc
    if not rows:
        raise ValueError("CSV Siga vazio; não há dados para estimar")
    return rows


def load_bcb(path, as_of, mode):
    suffix = "12m_pct_gdp" if mode == "rolling12_pct_gdp" else "brl_million"
    columns = [f"gc_{target}_balance_{suffix}" for target in TARGETS]
    needed = columns + (["gdp_12m_brl_million"] if mode == "rolling12_pct_gdp" else [])
    rows, seen = {}, set()
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not {"month", *needed}.issubset(reader.fieldnames or []):
            raise ValueError(f"BCB exige colunas: {needed}")
        for row in reader:
            month = month_number(row["month"])
            if month in seen:
                raise ValueError(f"Mês BCB duplicado: {row['month']}")
            seen.add(month)
            if month_end(month) > as_of:
                continue
            values = [None if row.get(key, "") in ("", None) else number(row[key]) for key in needed]
            rows[month] = dict(zip(needed, values))
    return rows, columns


def prepare(siga, bcb, columns, mode):
    observations = []
    for month in sorted(siga):
        target = bcb.get(month, {})
        if any(target.get(column) is None for column in columns):
            continue
        x = siga[month]["x"]
        if mode == "rolling12_pct_gdp":
            window = range(month - 11, month + 1)
            gdp = target.get("gdp_12m_brl_million")
            if any(key not in siga for key in window) or gdp is None:
                continue
            if gdp <= 0:
                raise ValueError("PIB de 12 meses deve ser estritamente positivo")
            x = 100 * sum(siga[key]["x"] for key in window) / gdp
        observations.append((month, x, *(target[column] for column in columns)))
    if not observations:
        raise ValueError("Nenhuma observação conjunta completa; nenhuma regressão estimada")
    return np.asarray(observations, dtype=float)


def design(data, mode, regressor):
    terms = ["intercept", f"siga_{regressor}"]
    matrix = [np.ones(len(data)), data[:, 1]]
    if mode == "monthly_brl_mn":
        for month in range(2, 13):
            matrix.append((data[:, 0].astype(int) % 12 + 1 == month).astype(float))
            terms.append(f"month_{month:02d}")
    return np.column_stack(matrix), terms


def ols(matrix, target, months, lags=0):
    beta, _, rank, _ = np.linalg.lstsq(matrix, target, rcond=None)
    n, p = matrix.shape
    if rank < p or n <= p:
        raise ValueError("Amostra insuficiente ou matriz de regressão sem posto completo")
    residual = target - matrix @ beta
    scores = matrix * residual[:, None]
    meat = scores.T @ scores
    positions = {int(month): index for index, month in enumerate(months)}
    for lag in range(1, lags + 1):
        cross = np.zeros((p, p))
        for month, current in positions.items():
            previous = positions.get(month - lag)
            if previous is not None:
                cross += np.outer(scores[current], scores[previous])
        meat += (1 - lag / (lags + 1)) * (cross + cross.T)
    inverse = np.linalg.pinv(matrix)
    bread = inverse @ inverse.T
    covariance = bread @ meat @ bread * n / (n - p)
    return beta, np.sqrt(np.maximum(np.diag(covariance), 0)), residual


def metrics(actual, predicted):
    errors = np.asarray(actual) - np.asarray(predicted)
    return {"n": len(errors), "mae": float(np.mean(np.abs(errors))), "rmse": float(np.sqrt(np.mean(errors ** 2)))}


def rolling_holdout(data, matrix, bcb, columns):
    last = int(data[-1, 0])
    positions = {int(month): i for i, month in enumerate(data[:, 0])}
    test_months = range(last - 23, last + 1)
    if len(data) < 84 or any(month not in positions for month in test_months):
        return [], {"status": "unavailable", "reason": "Exige >=84 observações e 24 meses finais contínuos; treino mínimo 60"}
    output = []
    for month in test_months:
        train = data[:, 0] < month
        index = positions[month]
        if train.sum() < 60:
            raise ValueError("Holdout exige pelo menos 60 observações anteriores")
        for offset, target in enumerate(TARGETS):
            beta, _, _ = ols(matrix[train], data[train, 2 + offset], data[train, 0])
            previous = bcb.get(month - 1, {}).get(columns[offset])
            output.append({"month": month_label(month), "target": target, "actual": data[index, 2 + offset],
                           "predicted": float(matrix[index] @ beta), "persistence": previous,
                           "train_n": int(train.sum()), "train_end": month_label(int(data[train, 0].max()))})
    result = {"status": "retrospective", "months": 24, "models": {}}
    for target in TARGETS:
        subset = [row for row in output if row["target"] == target]
        paired = [row for row in subset if row["persistence"] is not None]
        result["models"][target] = {"ols": metrics([r["actual"] for r in subset], [r["predicted"] for r in subset]),
                                     "paired_ols": metrics([r["actual"] for r in paired], [r["predicted"] for r in paired]) if paired else None,
                                     "paired_n": len(paired), "persistence": metrics([r["actual"] for r in paired], [r["persistence"] for r in paired]) if paired else None}
    return output, result


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def run(args):
    destination = Path(args.out)
    if destination.exists():
        raise ValueError("--out deve indicar diretório novo; resultados existentes não são sobrescritos")
    as_of = iso_date(args.as_of)
    if as_of > datetime.now(ZoneInfo("America/Sao_Paulo")).date():
        raise ValueError("--as-of não pode estar no futuro")
    siga = load_siga(args.siga, as_of, args.regressor)
    bcb, columns = load_bcb(args.bcb, as_of, args.mode)
    data = prepare(siga, bcb, columns, args.mode)
    matrix, terms = design(data, args.mode, args.regressor)
    lags = 11 if args.mode == "rolling12_pct_gdp" else 0
    coefficients, fitted, models = [], [], {}
    for offset, target in enumerate(TARGETS):
        y = data[:, 2 + offset]
        beta, se, residual = ols(matrix, y, data[:, 0], lags)
        total_variation = float(np.sum((y - y.mean()) ** 2))
        models[target] = dict(metrics(y, y - residual), r_squared=1 - float(residual @ residual) / total_variation if total_variation else None)
        coefficients.extend({"target": target, "term": term, "coefficient": float(b), "standard_error": float(s)} for term, b, s in zip(terms, beta, se))
        fitted.extend({"month": month_label(int(row[0])), "target": target, "x": row[1], "actual": actual, "fitted": actual - error, "residual": error} for row, actual, error in zip(data, y, residual))
    holdout, validation = rolling_holdout(data, matrix, bcb, columns)
    summary = {"mode": args.mode, "regressor": args.regressor, "as_of": args.as_of,
               "scope": "Governo Federal e Banco Central, incluindo Previdência; BCB abaixo da linha",
               "balance_sign": "surplus_positive", "unit": "percent_gdp" if lags else "BRL_million",
               "x_definition": "receita primária líquida de repartição menos despesa primária paga incluindo RAP" if args.regressor == "primary_balance" else "despesa primária paga incluindo RAP; desembolso positivo",
               "target_columns": columns, "covariance": "HAC Bartlett, 11 defasagens mensais" if lags else "HC1",
               "sample": {"n": len(data), "first": month_label(int(data[0, 0])), "last": month_label(int(data[-1, 0])), "siga_rows": len(siga), "excluded_rows": len(siga) - len(data)},
               "inputs": {"siga": str(Path(args.siga).resolve()), "bcb": str(Path(args.bcb).resolve()),
                          "source_urls_supplied": sorted({row["source_url"] for row in siga.values()}),
                          "retrieved_at_supplied": sorted({row["retrieved_at"] for row in siga.values()}),
                          "data_through_max": max(row["data_through"] for row in siga.values())},
               "models": models, "validation": validation,
               "limitations": ["Dados fornecidos/revisados; holdout retrospectivo, sem vintages ou prova de disponibilidade histórica.",
                               "Regressão contemporânea; x do mês fechado não constitui previsão ex ante.",
                               "Janelas de 12 meses sobrepostas; HAC não resolve revisões, tendência ou quebras estruturais.",
                               "Níveis nominais mensais podem apresentar tendência; dummies mensais não eliminam tendência.",
                               "URLs e cobertura declaradas no CSV requerem auditoria da extração e do perímetro Siga.",
                               "O agregado preparado deve excluir intraorçamentárias e repartição já abatida na receita; o script não classifica rubricas."]}
    destination.mkdir(parents=True, exist_ok=False)
    (destination / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    write_csv(destination / "coefficients.csv", coefficients)
    write_csv(destination / "fitted.csv", fitted)
    if holdout:
        write_csv(destination / "holdout.csv", holdout)
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--siga", required=True, help="CSV mensal agregado auditado; não há dados de demonstração implícitos")
    parser.add_argument("--bcb", default=str(ROOT / "data/bcb/bcb_monthly.csv"))
    parser.add_argument("--out", required=True, help="Novo diretório de saída")
    parser.add_argument("--mode", choices=("rolling12_pct_gdp", "monthly_brl_mn"), default="rolling12_pct_gdp")
    parser.add_argument("--regressor", choices=("primary_balance", "primary_expenditure"), default="primary_balance")
    parser.add_argument("--as-of", default=datetime.now(ZoneInfo("America/Sao_Paulo")).date().isoformat())
    try:
        summary = run(parser.parse_args(argv))
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Erro: {exc}\n")
    print(json.dumps(summary["sample"], ensure_ascii=False))


if __name__ == "__main__":
    main()
