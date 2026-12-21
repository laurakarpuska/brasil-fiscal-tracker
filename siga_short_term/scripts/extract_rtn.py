#!/usr/bin/env python3
"""Extract nominal monthly RTN tables from an official XLSX, using only stdlib.

Preserves published numeric XML values, blanks and signs. Does not download,
recalculate, relabel RTN as Siga, or overwrite an existing extraction.
"""
import argparse
import csv
import hashlib
import json
import posixpath
import re
import zipfile
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree as ET

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
TOLERANCE = Decimal("0.000001")  # BRL 1; numeric precision, not economic tolerance.
BCB_TOLERANCE = Decimal("0.02")
CORE = {
    "gross_revenue_brl_mn": "1. RECEITA TOTAL",
    "revenue_sharing_brl_mn": "2. TRANSF. POR REPARTIÇÃO DE RECEITA",
    "net_revenue_brl_mn": "3. RECEITA LÍQUIDA",
    "primary_expenditure_brl_mn": "4. DESPESA TOTAL",
    "primary_balance_above_line_brl_mn": "5. RESULTADO PRIMÁRIO GOVERNO CENTRAL - ACIMA DA LINHA",
}
RECONCILIATION = {
    "methodological_adjustments_brl_mn": "6. AJUSTES METODOLÓGICOS",
    "methodological_itaipu_brl_mn": "6.1 Ajuste Metodológico Itaipu",
    "methodological_cash_accrual_brl_mn": "6.2 Ajuste Metodológico Caixa - Competência",
    "methodological_pis_pasep_brl_mn": "6.3 Ajuste Metodológico Recursos Não Sacados",
    "methodological_lc194_brl_mn": "6.4 Ajuste Metodológico Compensações",
    "statistical_discrepancy_brl_mn": "7. DISCREPÂNCIA ESTATÍSTICA",
    "primary_balance_below_line_brl_mn": "8. RESULTADO PRIMÁRIO DO GOVERNO CENTRAL - ABAIXO DA LINHA",
    "nominal_interest_signed_brl_mn": "9. JUROS NOMINAIS",
    "nominal_balance_brl_mn": "10. RESULTADO NOMINAL DO GOVERNO CENTRAL",
}
COMPONENTS = {
    "rfb_administered_revenue_brl_mn": "1.1 -  Receita Administrada pela RFB",
    "tax_incentives_signed_brl_mn": "1.2 -  Incentivos Fiscais",
    "rgps_net_collection_brl_mn": "1.3 -  Arrecadação Líquida para o RGPS",
    "non_rfb_revenue_brl_mn": "1.4 -  Receitas Não Administradas pela RFB",
    "rgps_benefits_brl_mn": "4.1  Benefícios Previdenciários",
    "personnel_brl_mn": "4.2  Pessoal e Encargos Sociais",
    "other_mandatory_expenditure_brl_mn": "4.3  Outras Despesas Obrigatórias",
    "executive_expenditure_subject_to_programming_brl_mn": "4.4  Despesas do Poder Executivo Sujeitas à Programação Financeira",
}
PAID = {"revenue_sharing_paid_brl_mn": "1. TRANSF. POR REPARTIÇÃO DE RECEITA",
        "primary_expenditure_paid_brl_mn": "2. DESPESA TOTAL"}


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def column_number(label):
    number = 0
    for letter in label:
        number = number * 26 + ord(letter) - 64
    return number


class Workbook:
    def __init__(self, path):
        self.archive = zipfile.ZipFile(path)
        book = ET.fromstring(self.archive.read("xl/workbook.xml"))
        properties = book.find("m:workbookPr", NS)
        self.epoch = datetime(1904, 1, 1) if properties is not None and properties.get("date1904") in ("1", "true") else datetime(1899, 12, 30)
        relationships = ET.fromstring(self.archive.read("xl/_rels/workbook.xml.rels"))
        targets = {rel.get("Id"): rel.get("Target") for rel in relationships}
        self.sheets = {}
        for sheet in book.find("m:sheets", NS):
            target = targets[sheet.get("{" + NS["r"] + "}id")]
            self.sheets[sheet.get("name")] = target.lstrip("/") if target.startswith("/") else posixpath.normpath("xl/" + target)
        self.strings = []
        if "xl/sharedStrings.xml" in self.archive.namelist():
            strings = ET.fromstring(self.archive.read("xl/sharedStrings.xml"))
            self.strings = ["".join(t.text or "" for t in item.findall(".//m:t", NS)) for item in strings]

    def sheet(self, name):
        xml = ET.fromstring(self.archive.read(self.sheets[name]))
        cells = {}
        formulas = 0
        for cell in xml.findall(".//m:sheetData/m:row/m:c", NS):
            key, kind = cell.get("r"), cell.get("t")
            value = cell.find("m:v", NS)
            formulas += cell.find("m:f", NS) is not None
            if kind == "inlineStr":
                parsed = "".join(t.text or "" for t in cell.findall(".//m:t", NS))
            elif value is None or value.text is None:
                parsed = None
            elif kind == "s":
                parsed = self.strings[int(value.text)]
            elif kind in ("e", "str", "b", "d"):
                parsed = value.text
            else:
                parsed = Decimal(value.text)
            cells[key] = parsed
        return cells, formulas


def find_row(cells, prefix):
    found = [int(ref[1:]) for ref, value in cells.items()
             if re.fullmatch(r"A\d+", ref) and isinstance(value, str) and value.strip().startswith(prefix)]
    if len(found) != 1:
        raise ValueError(f"Expected one row for {prefix!r}, found {found}")
    return found[0]


def monthly_sheet(book, name, fields):
    cells, formulas = book.sheet(name)
    if "Valores Correntes" not in str(cells.get("A3")) or "R$ Milhões" not in str(cells.get("A3")):
        raise ValueError(f"Sheet {name}: nominal BRL million unit is not confirmed")
    if "Mensal" not in str(cells.get("A2")):
        raise ValueError(f"Sheet {name}: monthly frequency is not confirmed")
    columns = []
    for ref, value in cells.items():
        match = re.fullmatch(r"([A-Z]+)5", ref)
        if match and match[1] != "A" and value is not None:
            if not isinstance(value, Decimal) or value != int(value):
                raise ValueError(f"Unexpected date header {name}!{ref}: {value}")
            stamp = book.epoch + timedelta(days=int(value))
            if stamp.day != 1 or stamp.date() > date.today():
                raise ValueError(f"Invalid/future month header {name}!{ref}")
            columns.append((column_number(match[1]), match[1], stamp.strftime("%Y-%m")))
    columns.sort()
    months = [month for _, _, month in columns]
    serials = [int(month[:4]) * 12 + int(month[5:]) - 1 for month in months]
    if not serials or serials != list(range(serials[0], serials[-1] + 1)):
        raise ValueError(f"Sheet {name}: months are missing, repeated, or out of order")
    rows = {key: find_row(cells, prefix) for key, prefix in fields.items()}
    output = []
    for _, column, month in columns:
        item = {"month": month}
        for key, row in rows.items():
            value = cells.get(f"{column}{row}")
            if value is not None and (not isinstance(value, Decimal) or not value.is_finite()):
                raise ValueError(f"Non-numeric value at {name}!{column}{row}: {value!r}")
            item[key] = value
        output.append(item)
    locations = {key: {"sheet": name, "label_cell": f"A{row}", "label": cells[f"A{row}"],
                       "value_range": f"{columns[0][1]}{row}:{columns[-1][1]}{row}"} for key, row in rows.items()}
    notes = [{"cell": ref, "text": value} for ref, value in cells.items()
             if re.fullmatch(r"A\d+", ref) and isinstance(value, str)
             and (value.startswith("Obs.") or re.match(r"^\d+/", value))]
    return output, {"sheet": name, "title": cells["A2"], "unit_cell": "A3", "unit_text": cells["A3"],
                    "date_range": f"{columns[0][1]}5:{columns[-1][1]}5", "fields": locations,
                    "source_notes": notes, "formula_cells_in_sheet": formulas}


def identity(name, errors):
    if not errors:
        return {"name": name, "checked_months": 0, "status": "not_checked"}
    maximum = max(abs(value) for _, value in errors)
    failing = [{"month": month, "gap_brl_mn": str(value)} for month, value in errors if abs(value) > TOLERANCE]
    if failing:
        raise ValueError(f"Identity {name} failed: {failing[:5]}")
    return {"name": name, "status": "passed", "checked_months": len(errors), "max_abs_gap_brl_mn": str(maximum)}


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def compare_bcb(reconciliation, path):
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        bcb = {row["month"]: row for row in csv.DictReader(handle)}
    mapping = {"primary_balance_below_line_brl_mn": ("gc_primary_balance_brl_million", 1),
               "nominal_balance_brl_mn": ("gc_nominal_balance_brl_million", 1),
               "nominal_interest_signed_brl_mn": ("gc_interest_brl_million", -1)}
    comparisons, report = [], {}
    for key, (bcb_key, sign) in mapping.items():
        gaps = []
        for row in reconciliation:
            raw = bcb.get(row["month"], {}).get(bcb_key)
            if row[key] is None or raw in (None, ""):
                continue
            other = Decimal(raw) * sign
            gap = row[key] - other
            gaps.append((row["month"], gap))
            comparisons.append({"month": row["month"], "variable": key, "rtn_value_brl_mn": row[key],
                                "bcb_value_aligned_sign_brl_mn": other, "rtn_minus_bcb_brl_mn": gap,
                                "exceeds_comparison_tolerance": abs(gap) > BCB_TOLERANCE})
        report[key] = {"bcb_column": bcb_key, "bcb_sign_multiplier": sign, "matched_months": len(gaps),
                       "max_abs_gap_brl_mn": str(max(abs(g) for _, g in gaps)) if gaps else None,
                       "flagged": [{"month": m, "gap_brl_mn": str(g)} for m, g in gaps if abs(g) > BCB_TOLERANCE]}
    return comparisons, {"source_file": Path(path).name, "sha256": sha256(path),
                         "tolerance_brl_mn": str(BCB_TOLERANCE), "series": report,
                         "policy": "Differences are reported, never overwritten or forced to zero."}


def run(args):
    source = Path(args.xlsx)
    provenance = json.loads(Path(args.provenance).read_text(encoding="utf-8"))
    digest = sha256(source)
    if provenance.get("sha256") != digest or provenance.get("http_status") != 200:
        raise ValueError("Source SHA-256 or successful acquisition provenance is not confirmed")
    if not provenance.get("resolved_url", "").startswith(("https://www.tesourotransparente.gov.br/", "https://cdn.tesouro.gov.br/")):
        raise ValueError("Provenance must identify the official Tesouro source")
    book = Workbook(source)
    core, core_info = monthly_sheet(book, "1.1", CORE)
    detail, detail_info = monthly_sheet(book, "1.2", CORE)
    rec, rec_info = monthly_sheet(book, "1.1", RECONCILIATION)
    components, component_info = monthly_sheet(book, "1.1", COMPONENTS)
    paid, paid_info = monthly_sheet(book, "1.5", PAID)
    if any(row[key] is None for row in core for key in CORE):
        raise ValueError("Headline RTN data contain missing values; blanks are not zeros")
    if core != detail:
        raise ValueError("Nominal monthly headline values differ between sheets 1.1 and 1.2")
    checks = []
    checks.append(identity("gross_revenue - revenue_sharing = net_revenue",
                           [(r["month"], r["gross_revenue_brl_mn"] - r["revenue_sharing_brl_mn"] - r["net_revenue_brl_mn"]) for r in core]))
    checks.append(identity("net_revenue - primary_expenditure = primary_balance_above_line",
                           [(r["month"], r["net_revenue_brl_mn"] - r["primary_expenditure_brl_mn"] - r["primary_balance_above_line_brl_mn"]) for r in core]))
    bridge_gaps, nominal_gaps, adjustment_gaps = [], [], []
    by_month = {row["month"]: row for row in core}
    for row in rec:
        month = row["month"]
        above = by_month[month]["primary_balance_above_line_brl_mn"]
        bridge_keys = ["methodological_adjustments_brl_mn", "statistical_discrepancy_brl_mn", "primary_balance_below_line_brl_mn"]
        if all(row[k] is not None for k in bridge_keys):
            bridge_gaps.append((month, above + row[bridge_keys[0]] + row[bridge_keys[1]] - row[bridge_keys[2]]))
        nominal_keys = ["primary_balance_below_line_brl_mn", "nominal_interest_signed_brl_mn", "nominal_balance_brl_mn"]
        if all(row[k] is not None for k in nominal_keys):
            nominal_gaps.append((month, row[nominal_keys[0]] + row[nominal_keys[1]] - row[nominal_keys[2]]))
        adjustment_keys = [key for key in RECONCILIATION if key.startswith("methodological_") and key != "methodological_adjustments_brl_mn"]
        if row["methodological_adjustments_brl_mn"] is not None and all(row[k] is not None for k in adjustment_keys):
            adjustment_gaps.append((month, sum(row[k] for k in adjustment_keys) - row["methodological_adjustments_brl_mn"]))
        row["primary_balance_above_line_brl_mn"] = above
    checks += [identity("above + methodological_adjustments + discrepancy = below", bridge_gaps),
               identity("below + signed_interest = nominal", nominal_gaps),
               identity("methodological_components = methodological_total", adjustment_gaps)]
    for row in paid:
        effective = by_month.get(row["month"])
        if effective is None:
            raise ValueError("Paid table contains a month absent from the RTN headline table")
        row["revenue_sharing_effective_minus_paid_brl_mn"] = None if row["revenue_sharing_paid_brl_mn"] is None else effective["revenue_sharing_brl_mn"] - row["revenue_sharing_paid_brl_mn"]
        row["primary_expenditure_effective_minus_paid_brl_mn"] = None if row["primary_expenditure_paid_brl_mn"] is None else effective["primary_expenditure_brl_mn"] - row["primary_expenditure_paid_brl_mn"]
    comparisons, bcb_report = compare_bcb(rec, args.bcb) if args.bcb else ([], {"status": "not_supplied"})
    files = {"rtn_monthly.csv": core, "reconciliation_monthly.csv": rec,
             "rtn_components_monthly.csv": components, "rtn_value_paid_monthly.csv": paid}
    if comparisons:
        files["rtn_bcb_comparison.csv"] = comparisons
    out = Path(args.out)
    names = list(files) + [args.manifest_name, "rtn_validation.json"]
    if any((out / name).exists() for name in names):
        raise FileExistsError("Extraction outputs already exist; use a new output directory")
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in files.items():
        write_csv(out / name, rows)
    validation = {"status": "passed", "identities": checks, "monthly_rows": len(core),
                  "headline_cells_compared_to_sheet_1_2": len(core) * len(CORE),
                  "headline_tables_match_exactly": True, "months_unique_contiguous": True,
                  "headline_missing_values": 0, "bcb_comparison": bcb_report,
                  "value_paid_table": {"row_count": len(paid), "first": paid[0]["month"], "last": paid[-1]["month"]}}
    (out / "rtn_validation.json").write_text(json.dumps(validation, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    metadata = {"source_type": "official_rtn", "scope": "central_government", "frequency": "monthly",
                "unit": "BRL_million", "price_basis": "current", "accounting_basis": "above_the_line",
                "balance_sign": "surplus_positive", "source_sheet": "1.1", "columns": ["month", *CORE],
                "observation_start": core[0]["month"], "observation_end": core[-1]["month"], "row_count": len(core),
                "source_url": provenance["url"], "resolved_source_url": provenance["resolved_url"],
                "source_page_url": provenance["source_page"], "source_sha256": digest,
                "retrieved_at_utc": provenance["retrieved_at_utc"], "source_last_modified": provenance.get("headers", {}).get("last-modified"),
                "source_file": source.name, "data_file": "rtn_monthly.csv", "data_sha256": sha256(out / "rtn_monthly.csv"),
                "identity_tolerance_brl_mn": float(TOLERANCE),
                "scope_label": "Tesouro Nacional, Previdência Social e Banco Central; estatística fiscal RTN",
                "extraction": "Published XLSX XML numeric cells parsed with Decimal; no recomputation, interpolation or zero-filling",
                "source_cells": core_info, "crosscheck_source_cells": detail_info,
                "reconciliation_source_cells": rec_info, "components_source_cells": component_info,
                "value_paid_source_cells": paid_info,
                "limitations": ["RTN/Tesouro is distinct from Siga; no Ipea/Siga series was concatenated.",
                                "Gross revenue means RTN total revenue before revenue sharing, not before every tax refund/adjustment.",
                                "Primary expenditure is RTN total expenditure; includes its methodological/net-lending adjustments and excludes nominal interest.",
                                "The value-paid table is a separate Treasury/Siafi statistic, distinct from effective payment and from a direct Siga extraction.",
                                "Methodological adjustments, discrepancy, below-line balance and interest are reconciliation data, not contemporaneous explanatory regressors.",
                                "Signed nominal interest is negative for net interest expenditure, opposite to the BCB positive expense convention.",
                                "Source says data are subject to alteration; this file is one release snapshot, not historical monthly release vintages.",
                                "Published component zeros are preserved and do not establish economic absence before a component became separately identifiable."],
                "files": {name: {"sha256": sha256(out / name), "row_count": len(rows)} for name, rows in files.items()}}
    (out / args.manifest_name).write_text(json.dumps(metadata, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"out": str(out.resolve()), "rows": len(core), "start": core[0]["month"], "end": core[-1]["month"], "identities": checks}, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xlsx", required=True)
    parser.add_argument("--provenance", required=True, help="Acquisition JSON with source URLs, retrieval time, HTTP status and SHA-256")
    parser.add_argument("--bcb", help="Optional monthly BCB CSV for a non-destructive comparison")
    parser.add_argument("--out", required=True)
    parser.add_argument("--manifest-name", choices=("source_manifest.json", "rtn_metadata.json"),
                        default="source_manifest.json", help="Output manifest basename (default: source_manifest.json)")
    args = parser.parse_args()
    try:
        run(args)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        parser.exit(1, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
