#!/usr/bin/env python3
"""Regressão exploratória do Siga direto; unidade inferida e fechamento não observado."""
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
from regress_simple import iso_date, load_bcb, metrics, month_end, month_label, month_number, ols, write_csv

ROOT = SCRIPT_DIR.parent
PRIMARY_CODES = {"1", "2", "3", "6", "7", "8", "9"}
PAST = "past_calendar_month_status_unavailable"
PARTIAL = "current_partial_month"
TARGETS = ("primary", "nominal")
TERMS = {"siga_only": ("intercept", "siga_x"), "ar1": ("intercept", "target_lag1"),
         "ar1_siga": ("intercept", "target_lag1", "siga_x"),
         "ar1_siga_lagged": ("intercept", "target_lag1", "siga_x_lag1")}
AVAILABILITY = {name: ("contemporaneous_revised_nowcast" if name in ("siga_only", "ar1_siga") else "lagged_revised_forecast") for name in TERMS}
AVAILABILITY["persistence"] = "lagged_revised_forecast"
SAMPLE_FIELDS = ("month", "siga_x_12m_pct_gdp", "siga_x_lag1_12m_pct_gdp", "siga_cash_12m_brl_mn",
                 "gdp_12m_brl_mn", "gdp_lag1_12m_brl_mn", "primary_balance_12m_pct_gdp",
                 "nominal_balance_12m_pct_gdp", "primary_lag1_12m_pct_gdp", "nominal_lag1_12m_pct_gdp")
CALENDAR_URL = "https://www.bcb.gov.br/estatisticas/notas_calendario?modalAberto=Acesso_antecipado_estatisticas"


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def decimal(value):
    if value is None or not value.strip():
        raise ValueError("Valor ausente não equivale a zero")
    result = Decimal(value)
    if not result.is_finite() or not math.isfinite(float(result)):
        raise ValueError("Valor deve ser finito")
    return result


def load_siga(path, manifest_path, as_of, allow_inferred_brl=False, allow_unconfirmed_month_close=False):
    if not allow_inferred_brl or not allow_unconfirmed_month_close:
        raise ValueError("Uso exploratório exige --allow-inferred-brl e --allow-unconfirmed-month-close")
    raw, meta_raw = Path(path).read_bytes(), Path(manifest_path).read_bytes()
    meta = json.loads(meta_raw)
    if (meta.get("source_type") != "direct_siga_public_ui_capture" or meta.get("unit") != "BRL_inferred"
            or set(map(str, meta.get("primary_eof_codes", []))) != PRIMARY_CODES
            or set(meta.get("primary_spheres", [])) != {"F", "S"}):
        raise ValueError("Fonte, unidade ou perímetro EOF/F-S incompatível com o piloto Siga direto")
    if meta.get("data_sha256") != sha256(raw):
        raise ValueError("Hash do CSV diverge do manifesto Siga")
    stamp = datetime.fromisoformat(meta["captured_at_utc"].replace("Z", "+00:00"))
    if stamp.tzinfo is None or stamp.astimezone(timezone.utc).date() > as_of:
        raise ValueError("Captura exige timezone e data não posterior ao corte declarado")
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    required = {"month", "primary_paid_exercise_brl", "primary_rap_paid_brl", "primary_cash_brl", "financial_cash_brl",
                "unknown_cash_brl", "total_cash_brl", "primary_source_rows", "classification_available",
                "unknown_share_of_abs_amount_pct", "coverage", "unit"}
    fields = reader.fieldnames or []
    if not required.issubset(fields) or len(fields) != len(set(fields)):
        raise ValueError("Schema do CSV mensal Siga inválido")
    eligible, seen, excluded, unknown = {}, set(), [], []
    for line, row in enumerate(reader, 2):
        try:
            if None in row or any(value is None for value in row.values()):
                raise ValueError("Quantidade de campos inconsistente")
            month = month_number(row["month"])
            if month in seen:
                raise ValueError("Mês duplicado")
            seen.add(month)
            if row["unit"] != "BRL_inferred" or row["coverage"] not in (PAST, PARTIAL):
                raise ValueError("Unidade ou cobertura não documentada")
            available = row["classification_available"]
            if available not in ("true", "false"):
                raise ValueError("classification_available exige true/false")
            total, unclassified = decimal(row["total_cash_brl"]), decimal(row["unknown_cash_brl"])
            share = decimal(row["unknown_share_of_abs_amount_pct"])
            if not Decimal(0) <= share <= Decimal(100):
                raise ValueError("Participação desconhecida fora de 0–100%")
            if available == "false":
                if any(row[field].strip() for field in ("primary_paid_exercise_brl", "primary_rap_paid_brl", "primary_cash_brl")):
                    raise ValueError("Primário sem classificação deve permanecer ausente")
                excluded.append({"month": row["month"], "reason": "primary_classification_unavailable"})
                continue
            if month < month_number("2010-01") or int(row["primary_source_rows"]) <= 0:
                raise ValueError("Período primário ou contagem de linhas fora do escopo autorizado")
            paid, rap, cash = [decimal(row[field]) for field in ("primary_paid_exercise_brl", "primary_rap_paid_brl", "primary_cash_brl")]
            financial = decimal(row["financial_cash_brl"])
            if paid + rap != cash or cash + financial + unclassified != total:
                raise ValueError("Identidade Pago+RAP ou primário+financeiro+desconhecido falhou")
            if row["coverage"] == PARTIAL:
                excluded.append({"month": row["month"], "reason": "partial_month"})
                continue
            if month_end(month) > as_of:
                raise ValueError("Mês civil ainda não encerrado marcado como passado")
            eligible[month] = {"cash_brl": cash, "coverage": row["coverage"], "unknown_cash_brl": unclassified,
                               "unknown_share_of_abs_amount_pct": float(share)}
            if unclassified or share:
                unknown.append({"month": row["month"], "cash_brl": str(unclassified), "share_abs_pct": float(share)})
        except (ValueError, TypeError, InvalidOperation) as exc:
            raise ValueError(f"Siga, linha {line}: {exc}") from exc
    if not eligible:
        raise ValueError("Nenhum mês Siga elegível com classificação primária")
    return eligible, {"file": str(Path(path).resolve()), "sha256": sha256(raw), "manifest_file": str(Path(manifest_path).resolve()),
                      "manifest_sha256": sha256(meta_raw), "raw_capture_sha256": meta.get("raw_capture_sha256"),
                      "captured_at_utc": meta["captured_at_utc"], "source_url": meta.get("source_url"),
                      "universe": meta.get("universe"), "universe_metadata": meta.get("universe_metadata"),
                      "native_export_acquired": meta.get("native_export_acquired"), "unit": "BRL_inferred", "source_rows_monthly": len(seen),
                      "eligible_months": len(eligible), "first": month_label(min(eligible)), "last": month_label(max(eligible)),
                      "excluded_months": excluded, "unknown_amounts_in_eligible_months": unknown,
                      "max_unknown_share_abs_pct": max(row["unknown_share_of_abs_amount_pct"] for row in eligible.values()),
                      "explicit_exploratory_authorizations": {"inferred_brl": True, "month_close_status_unavailable": True}}


def rolling_x(siga, bcb):
    result = {}
    for month in sorted(siga):
        if any(key not in siga for key in range(month - 11, month + 1)):
            continue
        gdp = bcb.get(month, {}).get("gdp_12m_brl_million")
        if gdp is None:
            continue
        if gdp <= 0:
            raise ValueError("PIB4382 deve ser positivo")
        cash_million = float(sum(siga[key]["cash_brl"] for key in range(month - 11, month + 1)) / Decimal(1000000))
        result[month] = {"x": 100 * cash_million / gdp, "cash_12m_brl_mn": cash_million, "gdp": gdp,
                         "coverage": siga[month]["coverage"]}
    return result


def prepare_sample(x, bcb, columns):
    rows = []
    for month in sorted(x):
        if month - 1 not in x or any(bcb.get(key, {}).get(column) is None for key in (month - 1, month) for column in columns):
            continue
        rows.append([month, x[month]["x"], x[month - 1]["x"], x[month]["cash_12m_brl_mn"], x[month]["gdp"],
                     x[month - 1]["gdp"], *(bcb[month][column] for column in columns), *(bcb[month - 1][column] for column in columns)])
    if not rows:
        raise ValueError("Nenhuma amostra comum Siga/BCB com defasagens por calendário")
    return np.asarray(rows, dtype=float)


def design(data, offset, name):
    values = {"intercept": np.ones(len(data)), "siga_x": data[:, 1], "siga_x_lag1": data[:, 2], "target_lag1": data[:, 8 + offset]}
    return np.column_stack([values[term] for term in TERMS[name]])


def evaluate(actual, predicted):
    actual, predicted = np.asarray(actual), np.asarray(predicted)
    sst = float(np.sum((actual - actual.mean()) ** 2))
    return dict(metrics(actual, predicted), r_squared_descriptive=1 - float(np.sum((actual - predicted) ** 2)) / sst if sst else None)


def holdout_evaluation(data):
    last = int(data[-1, 0]); positions = {int(row[0]): i for i, row in enumerate(data)}
    months = range(last - 23, last + 1)
    if any(month not in positions for month in months):
        raise ValueError("Holdout exige 24 meses finais contínuos e comuns")
    output = []
    for month in months:
        train, index = data[:, 0] < month, positions[month]
        if int(train.sum()) < 60:
            raise ValueError("Treino exige 60 observações anteriores")
        for offset, target in enumerate(TARGETS):
            y = data[:, 6 + offset]
            for name, availability in AVAILABILITY.items():
                if name == "persistence":
                    pred = float(data[index, 8 + offset])
                else:
                    matrix = design(data, offset, name); beta, _, _ = ols(matrix[train], y[train], data[train, 0])
                    pred = float(matrix[index] @ beta)
                output.append({"month": month_label(month), "target": target, "model": name, "availability": availability,
                               "actual": float(y[index]), "predicted": pred, "error": float(y[index] - pred),
                               "train_n": int(train.sum()) if name in TERMS else None,
                               "train_first": month_label(int(data[train, 0].min())) if name in TERMS else None,
                               "train_last": month_label(int(data[train, 0].max())) if name in TERMS else None})
    scores = {"first": month_label(last - 23), "last": month_label(last), "months": 24, "targets": {}}
    for target in TARGETS:
        baseline = sum(row["error"] ** 2 for row in output if row["target"] == target and row["model"] == "persistence")
        scores["targets"][target] = {}
        for name in AVAILABILITY:
            subset = [row for row in output if row["target"] == target and row["model"] == name]
            scores["targets"][target][name] = dict(evaluate([r["actual"] for r in subset], [r["predicted"] for r in subset]),
                availability=AVAILABILITY[name], skill_vs_persistence=1 - sum(r["error"] ** 2 for r in subset) / baseline if baseline else None)
    return output, scores


def forecasts(data, x, betas, as_of):
    last = data[-1]; month = int(last[0]) + 1; output = []
    for offset, target in enumerate(TARGETS):
        values = {"intercept": 1.0, "target_lag1": float(last[6 + offset]), "siga_x_lag1": float(last[1])}
        if month in x:
            values["siga_x"] = x[month]["x"]
        for name, availability in AVAILABILITY.items():
            if name in ("siga_only", "ar1_siga") and month not in x:
                continue
            prediction = values["target_lag1"] if name == "persistence" else float(np.array([values[t] for t in TERMS[name]]) @ betas[target, name])
            current = name in ("siga_only", "ar1_siga")
            output.append({"month": month_label(month), "target": target, "model": name, "availability": availability,
                           "as_of": as_of, "last_observed_bcb_month": month_label(month - 1), "predicted_balance_12m_pct_gdp": prediction,
                           "target_lag1_used": values["target_lag1"] if name != "siga_only" else None, "siga_x_used": values["siga_x"] if current else values["siga_x_lag1"] if name == "ar1_siga_lagged" else None,
                           "siga_predictor_month": month_label(month if current else month - 1) if name != "persistence" and name != "ar1" else None,
                           "prediction_unit": "percent_gdp_accumulated_12m", "source_siga_unit": "BRL_inferred",
                           "month_close_status": "unavailable", "real_time_backtest_validated": False})
    return output


def run(args):
    destination = Path(args.out)
    if destination.exists():
        raise ValueError("--out deve indicar diretório novo; não sobrescrever resultados")
    as_of = iso_date(args.as_of)
    if as_of > datetime.now(timezone.utc).date():
        raise ValueError("Corte não pode estar no futuro")
    siga, source = load_siga(args.siga, args.manifest, as_of, args.allow_inferred_brl, args.allow_unconfirmed_month_close)
    bcb_hash = sha256(Path(args.bcb).read_bytes()); bcb, columns = load_bcb(args.bcb, as_of, "rolling12_pct_gdp")
    if sha256(Path(args.bcb).read_bytes()) != bcb_hash:
        raise ValueError("BCB mudou durante a leitura")
    x = rolling_x(siga, bcb); data = prepare_sample(x, bcb, columns)
    latest = [max(m for m, row in bcb.items() if row.get(column) is not None) for column in columns]
    if len(set([int(data[-1, 0]), *latest])) != 1:
        raise ValueError("Amostra Siga não alcança o último mês dos dois alvos BCB")
    holdout, validation = holdout_evaluation(data)
    coefficients, fitted, models, betas = [], [], {}, {}
    for offset, target in enumerate(TARGETS):
        y = data[:, 6 + offset]; models[target] = {}
        for name, availability in AVAILABILITY.items():
            if name == "persistence":
                prediction = data[:, 8 + offset]
            else:
                matrix = design(data, offset, name); beta, se, residual = ols(matrix, y, data[:, 0], 11)
                betas[target, name] = beta; prediction = y - residual
                coefficients.extend({"target": target, "model": name, "availability": availability, "term": term,
                                     "coefficient": float(b), "standard_error_hac11": float(s), "n": len(data)}
                                    for term, b, s in zip(TERMS[name], beta, se))
            models[target][name] = dict(evaluate(y, prediction), availability=availability)
            fitted.extend({"month": month_label(int(row[0])), "target": target, "model": name,
                           "actual": float(actual), "fitted": float(pred), "residual": float(actual - pred)}
                          for row, actual, pred in zip(data, y, prediction))
    next_values = forecasts(data, x, betas, args.as_of)
    release_date = iso_date(args.expected_release_date) if args.expected_release_date else None
    sample = [dict(zip(SAMPLE_FIELDS, [month_label(int(row[0])), *map(float, row[1:])])) for row in data]
    summary = {"analysis": "Siga Brasil direto, primário orçamentário amplo EOF/F-S; exercício exploratório", "as_of": args.as_of,
               "generated_at_utc": datetime.now(timezone.utc).isoformat(), "siga_used": True, "rtn_used": False, "ipea_used": False,
               "regressor": "100 * soma12m(Pago+RP Pago primário amplo F/S, EOF1/2/3/6/7/8/9) / 1000000 / PIB4382_R$milhões",
               "regressor_sign": "positive_outlays", "balance_sign": "surplus_positive", "target_unit": "percent_gdp_accumulated_12m",
               "target_sgs": {"primary": 5783, "nominal": 5717}, "gdp_sgs": 4382, "availability": AVAILABILITY,
               "model_terms": {name: list(terms) for name, terms in TERMS.items()}, "covariance": "HAC Bartlett11, correção n/(n-p)",
               "sample": {"n": len(data), "first": sample[0]["month"], "last": sample[-1]["month"], "same_observations_for_all_models": True},
               "inputs": {"siga": source, "bcb": {"file": str(Path(args.bcb).resolve()), "sha256": bcb_hash}},
               "implementation_sha256": {"estimate_siga_direct.py": sha256(Path(__file__).read_bytes()),
                                           "regress_simple.py": sha256((SCRIPT_DIR / "regress_simple.py").read_bytes())},
               "models": models, "holdout": validation, "forecast_month": next_values[0]["month"],
               "publication_context": {"scheduled_bcb_release_date": release_date.isoformat() if release_date else None,
                                       "calendar_url": CALENDAR_URL if release_date else None,
                                       "as_of_precedes_scheduled_release": as_of < release_date if release_date else None,
                                       "historical_vintages_reconstructed": False},
               "limitations": ["Captura de grade pública por acessibilidade, não exportação nativa; unidadeBRL e preços correntes inferidos pela escala.",
                               "Uso exploratório autorizado explicitamente; nenhum mês foi declarado fechado pelo sistema nesta consulta.",
                               "Meses civis passados podem ser revisados; novembro parcial foi excluído; ausência primária2001–09 não virou zero.",
                               "EOF é classificação atual da execução, não necessariamente RP original da lei; conjuntos históricos e RAP são preservados.",
                               "Despesa primária orçamentária ampla inclui perímetros não conciliados com RTN, como repartição; não representa saldo fiscal.",
                               "Sem receita Siga, sem juntar séries Ipea/RTN e sem alterar hipóteses anuais.",
                               "Holdout retrospectivo com dados revisados: treinos usam y anteriores, mas x contemporâneo não prova disponibilidade histórica.",
                               "Modelos contemporâneos têm informação adicional à persistência; comparar seus erros não isola ganho de antecedência.",
                               "AlvosBCB já são12m/%PIB; somente fluxosSiga são somados. Divisão por1000000 converte BRL em R$milhões.",
                               "X defasado utiliza PIB do mês defasado; nowcast contemporâneo utiliza PIB4382 do próprio mês disponível na captura.",
                               "HAC11 não elimina revisões, mudanças de classificação, denominador comum, sobreposição nem informação limitada em24meses.",
                               "Sem intervalos, probabilidades ou calibração real-time; publicação de outubro é agendada, não um vintage histórico reconstruído."]}
    serialized = json.dumps(summary, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    destination.mkdir(parents=True, exist_ok=False)
    (destination / "summary.json").write_text(serialized, encoding="utf-8")
    for filename, rows in (("coefficients.csv", coefficients), ("sample.csv", sample), ("fitted.csv", fitted), ("holdout.csv", holdout), ("forecasts.csv", next_values)):
        write_csv(destination / filename, rows)
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--siga", default=str(ROOT / "data/siga_direct/multiyear_2026-11-23/monthly.csv"))
    parser.add_argument("--manifest", default=str(ROOT / "data/siga_direct/multiyear_2026-11-23/manifest.json"))
    parser.add_argument("--bcb", default=str(ROOT / "data/bcb/bcb_monthly.csv"))
    parser.add_argument("--allow-inferred-brl", action="store_true")
    parser.add_argument("--allow-unconfirmed-month-close", action="store_true")
    parser.add_argument("--as-of", default=datetime.now(timezone.utc).date().isoformat())
    parser.add_argument("--expected-release-date", help="Data agendada verificada no calendário oficial BCB; não valida vintages")
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    try:
        summary = run(args)
    except (OSError, ValueError, TypeError, KeyError, InvalidOperation) as exc:
        parser.exit(1, f"Erro: {exc}\n")
    print(json.dumps({"sample": summary["sample"], "forecast_month": summary["forecast_month"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
