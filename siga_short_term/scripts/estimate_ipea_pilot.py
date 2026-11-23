#!/usr/bin/env python3
"""Piloto retrospectivo Ipea/Siga 2002–2009; sem previsão fiscal contemporânea."""
import argparse
import csv
import hashlib
import io
import json
import sys
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from regress_simple import iso_date, load_bcb, metrics, month_end, month_label, month_number, ols, prepare, write_csv

ROOT = SCRIPT_DIR.parent
BASE = "nonfinancial_classes_1_5_brl_mn"
RESIDUAL = "residual_class_7_brl_mn"
COMBINED = "nonfinancial_classes_1_5_plus_7_brl_mn"
FINANCIAL = "financial_class_6_brl_mn"
TOTAL = "total_reported_brl_mn"
AGGREGATE_FIELDS = (BASE, RESIDUAL, COMBINED, FINANCIAL, TOTAL)
TARGETS = ("primary", "nominal")
SGS_CODES = {"primary": 5783, "nominal": 5717, "gdp_12m": 4382}
MODELS = ("siga_only", "ar1", "ar1_siga")
SAMPLE_FIELDS = ("month", "x_12m_pct_gdp", "gdp_12m_brl_mn", "primary_balance_12m_pct_gdp",
                 "nominal_balance_12m_pct_gdp", "primary_lag1_12m_pct_gdp", "nominal_lag1_12m_pct_gdp")


def sha256(content):
    return hashlib.sha256(content).hexdigest()


def load_aggregates(path, as_of, include_class7=False):
    """Dedicated Ipea aggregate schema; this is not the normalized Siga contract."""
    raw = Path(path).read_bytes()
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    fields = reader.fieldnames or []
    if set(fields) != {"month", *AGGREGATE_FIELDS} or len(fields) != len(set(fields)):
        raise ValueError("Cabeçalho dos agregados Ipea inválido")
    rows, seen = {}, set()
    for line, row in enumerate(reader, 2):
        try:
            if None in row or any(value is None for value in row.values()):
                raise ValueError("Quantidade de campos inconsistente")
            month = month_number(row["month"])
            if month in seen:
                raise ValueError("Mês duplicado")
            seen.add(month)
            if any(not row[field].strip() for field in AGGREGATE_FIELDS):
                raise ValueError("Valor ausente não equivale a zero")
            try:
                values = {field: Decimal(row[field]) for field in AGGREGATE_FIELDS}
            except InvalidOperation as exc:
                raise ValueError("Valor inválido; usar decimal normalizado com ponto, sem separador de milhar") from exc
            if any(not value.is_finite() for value in values.values()):
                raise ValueError("Valores ausentes/não finitos não equivalem a zero")
            if values[BASE] + values[RESIDUAL] != values[COMBINED] or values[COMBINED] + values[FINANCIAL] != values[TOTAL]:
                raise ValueError("Identidades das classes 1–5, 7 e 6 não conferem")
            if month_end(month) <= as_of:
                rows[month] = {"x": float(values[BASE] + (values[RESIDUAL] if include_class7 else Decimal(0)))}
        except (ValueError, TypeError) as exc:
            raise ValueError(f"Ipea, linha {line}: {exc}") from exc
    if not rows:
        raise ValueError("Nenhum fluxo Ipea disponível até o corte")
    return rows, {"file": str(Path(path).resolve()), "sha256": sha256(raw), "source_rows": len(seen),
                  "used_monthly_rows": len(rows), "first": month_label(min(rows)), "last": month_label(max(rows)),
                  "missing_months": [month_label(m) for m in range(min(rows), max(rows) + 1) if m not in rows]}


def prepare_sample(aggregates, bcb, columns):
    # prepare requires all 12 calendar months, divides by GDP4382, and leaves BCB y unchanged.
    base = prepare(aggregates, bcb, columns, "rolling12_pct_gdp")
    observations = []
    for row in base:
        month = int(row[0])
        previous = bcb.get(month - 1, {})
        if any(previous.get(column) is None for column in columns):
            continue
        observations.append([month, row[1], bcb[month]["gdp_12m_brl_million"], row[2], row[3],
                             previous[columns[0]], previous[columns[1]]])
    if not observations:
        raise ValueError("Nenhuma observação comum com 12 fluxos, PIB, alvos e defasagens mensais")
    return np.asarray(observations, dtype=float)


def design(data, target_index, model):
    columns, terms = [np.ones(len(data))], ["intercept"]
    if model in ("ar1", "ar1_siga"):
        columns.append(data[:, 5 + target_index])
        terms.append("target_lag1")
    if model in ("siga_only", "ar1_siga"):
        columns.append(data[:, 1])
        terms.append("ipea_nonfinancial_12m_pct_gdp")
    return np.column_stack(columns), terms


def evaluate(actual, predicted):
    actual, predicted = np.asarray(actual), np.asarray(predicted)
    total = float(np.sum((actual - actual.mean()) ** 2))
    return dict(metrics(actual, predicted), r_squared_descriptive=1 - float(np.sum((actual - predicted) ** 2)) / total if total else None)


def expanding_holdout(data):
    positions = {int(row[0]): index for index, row in enumerate(data)}
    last = int(data[-1, 0])
    test_months = range(last - 23, last + 1)
    if any(month not in positions for month in test_months):
        raise ValueError("Holdout exige os mesmos 24 meses finais contínuos para todos os modelos")
    output = []
    for month in test_months:
        train = data[:, 0] < month
        if int(train.sum()) < 60:
            raise ValueError("Holdout exige pelo menos 60 observações anteriores ao mês avaliado")
        index = positions[month]
        for offset, target in enumerate(TARGETS):
            y = data[:, 3 + offset]
            for name in (*MODELS, "persistence"):
                if name == "persistence":
                    prediction = float(data[index, 5 + offset])
                else:
                    matrix, _ = design(data, offset, name)
                    beta, _, _ = ols(matrix[train], y[train], data[train, 0])
                    prediction = float(matrix[index] @ beta)
                output.append({"month": month_label(month), "target": target, "model": name,
                               "actual": float(y[index]), "predicted": prediction, "error": float(y[index] - prediction),
                               "train_n": int(train.sum()) if name != "persistence" else None,
                               "train_first": month_label(int(data[train, 0].min())) if name != "persistence" else None,
                               "train_last": month_label(int(data[train, 0].max())) if name != "persistence" else None,
                               "uses_contemporaneous_x": name in ("siga_only", "ar1_siga")})
    validation = {"first": month_label(last - 23), "last": month_label(last), "months": 24, "targets": {}}
    for target in TARGETS:
        persistence_sse = sum(row["error"] ** 2 for row in output if row["target"] == target and row["model"] == "persistence")
        validation["targets"][target] = {}
        for name in (*MODELS, "persistence"):
            subset = [row for row in output if row["target"] == target and row["model"] == name]
            result = evaluate([row["actual"] for row in subset], [row["predicted"] for row in subset])
            result["skill_relative_to_persistence"] = 1 - sum(row["error"] ** 2 for row in subset) / persistence_sse if persistence_sse else None
            validation["targets"][target][name] = result
    return output, validation


def run(args):
    destination = Path(args.out)
    if destination.exists():
        raise ValueError("--out deve indicar diretório novo; resultados existentes não são sobrescritos")
    as_of = iso_date(args.as_of)
    if as_of > datetime.now(timezone.utc).date():
        raise ValueError("--as-of não pode estar no futuro")
    aggregates, input_ipea = load_aggregates(args.aggregates, as_of, args.include_class7)
    bcb_hash = sha256(Path(args.bcb).read_bytes())
    bcb, columns = load_bcb(args.bcb, as_of, "rolling12_pct_gdp")
    if sha256(Path(args.bcb).read_bytes()) != bcb_hash:
        raise ValueError("CSV BCB mudou durante a leitura; repetir com arquivo estável")
    data = prepare_sample(aggregates, bcb, columns)
    holdout, validation = expanding_holdout(data)
    coefficients, fitted, models = [], [], {}
    for offset, target in enumerate(TARGETS):
        y, models[target] = data[:, 3 + offset], {}
        for name in MODELS:
            matrix, terms = design(data, offset, name)
            beta, se, residual = ols(matrix, y, data[:, 0], 11)
            models[target][name] = evaluate(y, y - residual)
            coefficients.extend({"target": target, "model": name, "term": term,
                                 "coefficient": float(b), "standard_error_hac11": float(s), "n": len(data)}
                                for term, b, s in zip(terms, beta, se))
            fitted.extend({"month": month_label(int(row[0])), "target": target, "model": name,
                           "actual": float(actual), "fitted": float(actual - error), "residual": float(error)}
                          for row, actual, error in zip(data, y, residual))
    sample = [dict(zip(SAMPLE_FIELDS, [month_label(int(row[0])), *map(float, row[1:])])) for row in data]
    summary = {"analysis": "Piloto retrospectivo Ipea/Siga 2002–2009", "as_of": args.as_of,
               "generated_at_utc": datetime.now(timezone.utc).isoformat(),
               "source_label": "Siga Brasil/Siafi tratado e publicado pelo Ipea; não é exportação bruta do Siga",
               "regressor": {"column": COMBINED if args.include_class7 else BASE,
                             "label": "Indicador de gasto não financeiro Ipea, classes 1–5" + (" e residual classe 7" if args.include_class7 else ""),
                             "include_class7": args.include_class7, "financial_class6_included": False,
                             "formula": "100 * soma dos 12 fluxos mensais / PIB nominal acumulado em 12 meses (SGS4382)",
                             "sign": "positive_outlays", "is_exact_primary_expenditure": False},
               "targets": {target: {"column": column, "sgs_code": SGS_CODES[target]} for target, column in zip(TARGETS, columns)},
               "scope": "Alvos: Governo Federal e Banco Central, incluindo Previdência; BCB abaixo da linha",
               "unit": "percent_gdp_accumulated_12m", "balance_sign": "surplus_positive",
               "models_specification": {"siga_only": "y_t = alpha + beta*x_t", "ar1": "y_t = alpha + rho*y_(t-1)",
                                        "ar1_siga": "y_t = alpha + rho*y_(t-1) + beta*x_t", "persistence": "yhat_t = y_(t-1); benchmark no holdout"},
               "covariance": "HAC Bartlett, 11 defasagens mensais; correção n/(n-p)",
               "sample": {"n": len(data), "first": sample[0]["month"], "last": sample[-1]["month"],
                          "same_observations_for_all_models": True, "columns": list(SAMPLE_FIELDS)},
               "inputs": {"ipea_aggregates": input_ipea, "bcb": {"file": str(Path(args.bcb).resolve()), "sha256": bcb_hash}},
               "implementation_sha256": {"estimate_ipea_pilot.py": sha256(Path(__file__).read_bytes()),
                                           "regress_simple.py": sha256((SCRIPT_DIR / "regress_simple.py").read_bytes())},
               "models": models, "holdout": validation,
               "validation_type": "retrospectiva/pseudo fora da amostra, treino crescente; x contemporâneo revisado",
               "r_squared_definition": "1-SSE/SST contra a média dos alvos da respectiva amostra; descritivo",
               "skill_definition": "1-SSE_modelo/SSE_persistência nos mesmos 24 meses; maior que zero favorece o modelo",
               "current_forecasts_produced": False,
               "limitations": ["Classes 1–5 são classificação macroeconômica própria do Ipea, sem equivalência demonstrada ao RP primário ou à despesa líquida do RTN.",
                               "Inclui transferências intergovernamentais de repartição e FCDF; classe 6 excluída; classe 7 somente na sensibilidade indicada.",
                               "Intraorçamentárias e contribuição patronal virtual já foram excluídas pelos autores; nenhuma segunda dedução aplicada.",
                               "Ajustes de calendário publicados pelo Ipea preservados, inclusive R$11.940,45 milhões de janeiro/2010 atribuídos a dezembro/2009.",
                               "x contemporâneo e revisado, publicação histórica e BCB revisado: não há vintages, prova de disponibilidade mensal nem validação de nowcast em tempo real.",
                               "As três regressões usam exatamente os mesmos meses; somente y anteriores entram no treino de cada origem; x_t é usado retrospectivamente.",
                               "Janelas sobrepostas e denominador PIB comum: coeficientes representam associações, não efeitos causais; HAC11 não elimina esses limites.",
                               "O alvo BCB já é acumulado de 12 meses/%PIB e não foi somado novamente.",
                               "A amostra termina em 2009; nenhuma previsão atual, intervalo ou probabilidade foi produzido."]}
    serialized = json.dumps(summary, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    destination.mkdir(parents=True, exist_ok=False)
    (destination / "summary.json").write_text(serialized, encoding="utf-8")
    for filename, rows in (("coefficients.csv", coefficients), ("sample.csv", sample), ("fitted.csv", fitted), ("holdout.csv", holdout)):
        write_csv(destination / filename, rows)
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--aggregates", default=str(ROOT / "data/siga_ipea_2002_2009/aggregates_monthly.csv"))
    parser.add_argument("--bcb", default=str(ROOT / "data/bcb/bcb_monthly.csv"))
    parser.add_argument("--include-class7", action="store_true", help="Sensibilidade: acrescentar a classe residual 7")
    parser.add_argument("--as-of", default=datetime.now(timezone.utc).date().isoformat())
    parser.add_argument("--out", required=True, help="Novo diretório; nunca sobrescrever")
    args = parser.parse_args(argv)
    try:
        summary = run(args)
    except (OSError, ValueError, UnicodeError) as exc:
        parser.exit(1, f"Erro: {exc}\n")
    print(json.dumps({"sample": summary["sample"], "include_class7": args.include_class7}, ensure_ascii=False))


if __name__ == "__main__":
    main()
