#!/usr/bin/env python3
"""Normaliza a captura pública de receita Siga 2026; não estima saldo fiscal.

Somente biblioteca padrão. Decimal preserva sinais, zeros e ausências.
A unidade monetária permanece inferida, sem equivalência contábil com o RTN.
"""
import argparse
import calendar
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
RAW_NAME = "siga_revenue_2026_ui_capture.json"
FIELDS = ("source_row", "Data Atualização Dados", "Esfera (Cod/Desc)",
          "ID Primário (Cod/Desc)", "Receita Arrecadada Bruta",
          "Receita Arrecadada Dedução", "Receita Arrecadada Líquida", "Mês/Ano (12/2020)")
AMOUNTS = ("gross", "deduction_signed", "net")
GROUPS = ("primary", "financial", "unclassified", "all")
MILLION = Decimal(1000000)


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def amount(value):
    if value is None or value == "":
        return None
    if not isinstance(value, str) or not re.fullmatch(r"[+-]?\d+(?:\.\d+)?", value):
        raise ValueError(f"Formato monetário inesperado: {value!r}")
    parsed = Decimal(value)
    if not parsed.is_finite():
        raise ValueError("Valor monetário não finito")
    return parsed


def total(values):
    values = list(values)
    return sum(values, Decimal(0)) if values and all(v is not None for v in values) else None


def identity(values):
    return None if any(v is None for v in values) else values[0] + values[1] - values[2]


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")


def load_capture(path):
    raw = Path(path).read_bytes()
    capture = json.loads(raw)
    if capture.get("columns") != list(FIELDS) or capture.get("universe") != "LOA2026 - Receita Execução.unx":
        raise ValueError("Objetos ou universo divergem da consulta documentada de receita 2026")
    if capture.get("query_filters") != [] or capture.get("universe_revision") != 3:
        raise ValueError("Revisão ou filtros divergentes; revisar a especificação antes de normalizar")
    entries = capture["rows"]
    if len(entries) != capture["query_reported_rows"] or len(entries) != capture["captured_rows"]:
        raise ValueError("A captura não contém todas as linhas informadas pela consulta")
    captured = datetime.fromisoformat(capture["captured_at_utc"].replace("Z", "+00:00"))
    executed = datetime.strptime(capture["query_executed_at_displayed"], "%m/%d/%Y %I:%M:%S %p").replace(
        tzinfo=ZoneInfo(capture["query_executed_timezone"]))
    if captured.utcoffset() is None or executed > captured:
        raise ValueError("Horários da consulta/captura inconsistentes")
    rows, keys, source_rows, updates = [], set(), set(), set()
    for entry in entries:
        if len(entry) != len(FIELDS):
            raise ValueError("Número incorreto de campos na linha capturada")
        source_row, update_raw, sphere, primary_id, gross, deduction, net, month_raw = entry
        if not isinstance(source_row, int) or source_row in source_rows:
            raise ValueError("Número de linha inválido ou repetido")
        source_rows.add(source_row)
        update = datetime.strptime(update_raw, "%d/%m/%Y").date()
        month = datetime.strptime(month_raw, "%m/%Y").date()
        if month.year != 2026 or month > update or update > captured.date():
            raise ValueError("Mês, atualização ou corte da captura inconsistentes")
        updates.add(update)
        sphere_code, id_code = sphere.split(" - ", 1)[0], primary_id.split(" - ", 1)[0]
        key = (month, sphere, primary_id)
        if key in keys:
            raise ValueError("Combinação mês/esfera/ID primário duplicada")
        keys.add(key)
        values = [amount(v) for v in (gross, deduction, net)]
        error = identity(values)
        if error is not None and error != 0:
            raise ValueError(f"Bruta + Dedução != Líquida na linha {source_row}: {error}")
        group = "primary" if sphere_code in ("F", "S") and id_code == "P" else (
            "financial" if sphere_code in ("F", "S") and id_code == "F" else "unclassified")
        row = {"source_row": source_row, "month": month.strftime("%Y-%m"),
               "source_month_label": month_raw, "data_update_date": update.isoformat(),
               "sphere_label": sphere, "sphere_code": sphere_code,
               "primary_id_label": primary_id, "primary_id_code": id_code,
               "group": group, "unit": "BRL_inferred"}
        row.update({f"{name}_displayed": value for name, value in zip(AMOUNTS, (gross, deduction, net))})
        row.update({f"{name}_brl_inferred": value for name, value in zip(AMOUNTS, values)})
        row.update(identity_checked=error is not None, identity_gap_brl_inferred=error)
        rows.append(row)
    if source_rows != set(range(1, len(entries) + 1)) or len(updates) != 1:
        raise ValueError("Linhas incompletas ou mais de uma data de atualização nesta captura")
    months = sorted({row["month"] for row in rows})
    if months != [f"2026-{m:02d}" for m in range(1, int(months[-1][-2:]) + 1)]:
        raise ValueError("Lacuna no calendário mensal observado")
    return capture, raw, rows, updates.pop(), executed.astimezone(timezone.utc).isoformat()


def aggregate(rows, update):
    by_month = defaultdict(list)
    for row in rows:
        by_month[row["month"]].append(row)
    monthly = []
    for month, entries in sorted(by_month.items()):
        year, number = map(int, month.split("-"))
        month_end = date(year, number, calendar.monthrange(year, number)[1])
        row = {"month": month, "data_update_date": update.isoformat(),
               "coverage": "partial_at_data_update" if month_end > update else "past_month_closure_unverified",
               "closing_status": "not_captured", "unit": "BRL_inferred", "source_rows": len(entries)}
        for group in GROUPS:
            subset = entries if group == "all" else [r for r in entries if r["group"] == group]
            row[f"{group}_rows"] = len(subset)
            for name in AMOUNTS:
                row[f"{group}_{name}_brl_inferred"] = total(r[f"{name}_brl_inferred"] for r in subset)
            error = identity([row[f"{group}_{name}_brl_inferred"] for name in AMOUNTS])
            if error is not None and error != 0:
                raise ValueError(f"Identidade agregada falhou: {month}/{group}")
        for group in ("primary", "financial"):
            subset = [r for r in entries if r["group"] == group]
            row[f"{group}_both_spheres_observed"] = {r["sphere_code"] for r in subset} == {"F", "S"}
        monthly.append(row)
    return monthly


def compare_rtn(monthly, path, manifest_path):
    raw, metadata_raw = Path(path).read_bytes(), Path(manifest_path).read_bytes()
    metadata = json.loads(metadata_raw)
    expected = {"source_type": "official_rtn", "scope": "central_government", "unit": "BRL_million",
                "price_basis": "current", "frequency": "monthly", "accounting_basis": "above_the_line"}
    if any(metadata.get(key) != value for key, value in expected.items()) or metadata.get("data_sha256") != sha256(raw):
        raise ValueError("Unidade, perímetro ou hash do RTN incompatível com a comparação")
    with Path(path).open(encoding="utf-8", newline="") as handle:
        source_rows = list(csv.DictReader(handle))
    rtn = {row["month"]: row for row in source_rows}
    if len(rtn) != len(source_rows):
        raise ValueError("Meses repetidos no RTN")
    comparison = []
    for row in monthly:
        other = rtn.get(row["month"])
        siga = row["primary_net_brl_inferred"]
        siga = siga / MILLION if siga is not None else None
        result = {"month": row["month"], "siga_coverage": row["coverage"], "siga_unit_status": "BRL_inferred",
                  "siga_primary_net_brl_mn_inferred": siga, "rtn_available": other is not None}
        for field in ("gross_revenue", "revenue_sharing", "net_revenue"):
            result[f"rtn_{field}_brl_mn"] = Decimal(other[f"{field}_brl_mn"]) if other else None
        for label in ("gross", "net"):
            value = result[f"rtn_{label}_revenue_brl_mn"]
            result[f"siga_net_minus_rtn_{label}_brl_mn_inferred"] = siga - value if siga is not None and value is not None else None
            result[f"siga_net_to_rtn_{label}_ratio_inferred"] = siga / value if siga is not None and value not in (None, 0) else None
        comparison.append(result)
    return comparison, {"csv_file": Path(path).name, "sha256": sha256(raw),
                        "manifest_file": Path(manifest_path).name, "manifest_sha256": sha256(metadata_raw),
                        "source_url": metadata["source_url"], "source_sheet": metadata["source_sheet"],
                        "unit": "BRL_million", "scope": metadata["scope"]}


def run(args):
    capture, raw, rows, update, query_utc = load_capture(args.capture)
    monthly = aggregate(rows, update)
    comparison, rtn_source = compare_rtn(monthly, args.rtn, args.rtn_manifest or Path(args.rtn).with_name("source_manifest.json"))
    matched = [row for row in comparison if row["rtn_available"] and row["siga_primary_net_brl_mn_inferred"] is not None]
    diagnostics = {"row_count": len(rows), "unique_month_sphere_id_combinations": len(rows),
                   "monthly_rows": len(monthly), "first_month": monthly[0]["month"], "last_month": monthly[-1]["month"],
                   "source_rows_by_group": dict(Counter(row["group"] for row in rows)),
                   "identity_checked_rows": sum(row["identity_checked"] for row in rows),
                   "identity_max_abs_gap_brl_inferred": max((abs(row["identity_gap_brl_inferred"]) for row in rows if row["identity_checked"]), default=None),
                   "missing_monetary_cells": sum(row[f"{name}_brl_inferred"] is None for row in rows for name in AMOUNTS),
                   "zero_monetary_cells": sum(row[f"{name}_brl_inferred"] == 0 for row in rows for name in AMOUNTS),
                   "negative_monetary_cells": sum(row[f"{name}_brl_inferred"] is not None and row[f"{name}_brl_inferred"] < 0 for row in rows for name in AMOUNTS),
                   "positive_deduction_rows": [row["source_row"] for row in rows if row["deduction_signed_brl_inferred"] is not None and row["deduction_signed_brl_inferred"] > 0],
                   "rtn_matched_months": len(matched), "rtn_unavailable_months": [row["month"] for row in comparison if not row["rtn_available"]],
                   "comparison_vs_rtn_gross": {"min_difference_brl_mn_inferred": min((r["siga_net_minus_rtn_gross_brl_mn_inferred"] for r in matched), default=None),
                                               "max_difference_brl_mn_inferred": max((r["siga_net_minus_rtn_gross_brl_mn_inferred"] for r in matched), default=None)},
                   "status": "passed" if all(row["identity_checked"] for row in rows) else "incomplete_missing_values"}
    out = Path(args.out)
    files = {"rows.csv": rows, "monthly.csv": monthly, "rtn_comparison.csv": comparison}
    if any((out / name).exists() for name in [*files, "diagnostics.json", "manifest.json"]):
        raise FileExistsError("Saídas existentes; use uma pasta de reprodução nova")
    if (out / RAW_NAME).exists() and (out / RAW_NAME).read_bytes() != raw:
        raise ValueError("Captura já existente com bytes diferentes")
    out.mkdir(parents=True, exist_ok=True)
    if not (out / RAW_NAME).exists():
        (out / RAW_NAME).write_bytes(raw)
    for name, entries in files.items():
        write_csv(out / name, entries)
    write_json(out / "diagnostics.json", diagnostics)
    metadata = {"source_type": "direct_siga_public_ui_capture", "source_citation": "SIGA Brasil (Senado Federal | Consultoria de Orçamentos | Prodasen)",
                "source_url": capture["source_url"], "universe": capture["universe"], "universe_folder": capture["universe_folder"],
                "universe_revision": capture["universe_revision"], "query_filters": capture["query_filters"],
                "query_columns": capture["columns"][1:], "capture_columns": capture["columns"],
                "capture_row_index": "source_row is the capture row number, not an eighth queried Siga object.",
                "query_executed_at_displayed": capture["query_executed_at_displayed"], "query_executed_timezone": capture["query_executed_timezone"],
                "query_executed_at_utc": query_utc, "captured_at_utc": capture["captured_at_utc"], "data_update_date": update.isoformat(),
                "extraction_method": capture["extraction_method"], "raw_file": RAW_NAME, "raw_sha256": sha256(raw),
                "query_reported_rows": capture["query_reported_rows"], "captured_rows": len(rows), "all_reported_rows_captured": True,
                "unit": "BRL_inferred", "unit_confirmed_by_object_metadata": False,
                "price_basis": "nominal_inferred", "frequency": "monthly",
                "observation_start": monthly[0]["month"], "observation_end": monthly[-1]["month"], "monthly_rows": len(monthly),
                "primary_filter": {"sphere_codes": ["F", "S"], "primary_id_code": "P"},
                "financial_filter": {"sphere_codes": ["F", "S"], "primary_id_code": "F"},
                "unclassified_policy": "All remaining rows retained; numeric ID 2 is not reinterpreted as P.",
                "aggregation": "Sum captured rows by month/group with Decimal; no rows or any missing operand yields a blank, not zero.",
                "deduction_convention": "Signed source value; gross + deduction = net. Positive deductions are preserved.",
                "identity_tolerance_brl_inferred": "0", "closing_status_captured": False,
                "partial_months": [row["month"] for row in monthly if row["coverage"] == "partial_at_data_update"],
                "revenue_sharing_identified": False, "intra_budget_exclusions_applied": False,
                "ready_for_strict_primary_balance_contract": False, "rtn_comparison_source": rtn_source,
                "limitations": ["Visible UI strings, not an original downloaded CSV/XLSX; raw capture is preserved byte for byte.",
                                "Currency/scale and nominal price basis remain inferred; no explicit metadata for the monetary objects was captured.",
                                "Data update date is not certification of final accounting closure; November is partial and is not extrapolated.",
                                "This is one retrieval snapshot of the available history, not historical monthly publication vintages.",
                                "Net Siga collection is net of its signed deductions; it is not identified as net of RTN revenue sharing.",
                                "Large gross/deduction offsets and positive deductions are retained without an unsupported explanation.",
                                "The RTN comparison conditionally divides inferred BRL by 1,000,000; it is a perimeter diagnostic, not an accounting reconciliation.",
                                "No exact fiscal balance, forecast, splice, or combination with Siga expenditure or RTN expenditure is produced."],
                "implementation_sha256": sha256(Path(__file__).read_bytes()),
                "files": {name: {"sha256": sha256((out / name).read_bytes())} for name in [RAW_NAME, *files, "diagnostics.json"]}}
    write_json(out / "manifest.json", metadata)
    print(json.dumps({"out": str(out), "rows": len(rows), "months": len(monthly), "identities_checked": diagnostics["identity_checked_rows"],
                      "positive_deduction_rows": diagnostics["positive_deduction_rows"], "rtn_matched_months": len(matched),
                      "raw_sha256": sha256(raw)}, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", type=Path, required=True)
    parser.add_argument("--rtn", type=Path, default=ROOT / "data/rtn/2026-09/rtn_monthly.csv")
    parser.add_argument("--rtn-manifest", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        run(args)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"Erro: {exc}\n")


if __name__ == "__main__":
    main()
