#!/usr/bin/env python3
"""Extract the published Ipea TD1485 Annex 2; no transcription or imputation."""
import argparse
import csv
import hashlib
import json
import re
import subprocess
from decimal import Decimal
from pathlib import Path

import pdfplumber

FIELDS = "consal consint consout dfbcf dcapout trfamserv trfamout trprivsub trprivsfl trgovleg trgovvol trgovprog fininv finjur finamor demais".split()
FINANCIAL = {"fininv", "finjur", "finamor"}
MAIN = FIELDS[:12]
NUMBER = re.compile(r"^-?\d+(?:\.\d{3})*,\d{2}$")


def extract_rows(text):
    rows = []
    originals = []
    for line in text.splitlines():
        tokens = line.split()
        if tokens and re.fullmatch(r"200[2-9]", tokens[0]):
            if len(tokens) != 18 or not all(NUMBER.fullmatch(value) for value in tokens[2:]):
                raise ValueError(f"Malformed table row: {line}")
            year, month = map(int, tokens[:2])
            if not 1 <= month <= 12:
                raise ValueError(f"Invalid month: {line}")
            values = [Decimal(value.replace(".", "").replace(",", ".")) for value in tokens[2:]]
            rows.append(dict(month=f"{year:04d}-{month:02d}", **dict(zip(FIELDS, values))))
            originals.append(line.strip())
    return rows, originals


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", required=True, type=Path, help="EconStor copy of Ipea TD1485; physical pages39–40")
    parser.add_argument("--out", required=True, type=Path, help="New directory, never overwritten")
    args = parser.parse_args(argv)
    PDF, ROOT = args.pdf, args.out
    if ROOT.exists():
        parser.error("--out must point to a new directory")
    if hashlib.sha256(PDF.read_bytes()).hexdigest() != "2860095aa3e79db73c0f9dee32f357ed396946da29cd8c7291cf713d061552a4":
        parser.error("PDF differs from the verified edition; inspect page numbering and content before adapting")
    poppler = subprocess.run(["pdftotext", "-f", "39", "-l", "40", "-layout", str(PDF), "-"],
                             check=True, capture_output=True, text=True).stdout
    rows, originals = extract_rows(poppler)
    with pdfplumber.open(PDF) as document:
        independent = "\n".join(page.extract_text(x_tolerance=1, y_tolerance=3) for page in document.pages[38:40])
    other, _ = extract_rows(independent)
    if rows != other:
        raise ValueError("Independent PDF extractions differ")
    expected = [f"{year}-{month:02d}" for year in range(2002, 2010) for month in range(1, 13)]
    if [row["month"] for row in rows] != expected or len(rows) != 96:
        raise ValueError("Expected 96 unique consecutive months, Jan2002–Dec2009")
    if not all(value.is_finite() for row in rows for key, value in row.items() if key != "month"):
        raise ValueError("Non-finite table value")
    aggregates = []
    for row in rows:
        main = sum(row[field] for field in MAIN)
        residual = row["demais"]
        financial = sum(row[field] for field in FINANCIAL)
        total = sum(row[field] for field in FIELDS)
        if main + residual + financial != total:
            raise ValueError("Component aggregation failed")
        aggregates.append({"month": row["month"], "nonfinancial_classes_1_5_brl_mn": main,
                           "residual_class_7_brl_mn": residual,
                           "nonfinancial_classes_1_5_plus_7_brl_mn": main + residual,
                           "financial_class_6_brl_mn": financial, "total_reported_brl_mn": total})
    annual = []
    for year in range(2002, 2010):
        subset = [row for row in aggregates if row["month"].startswith(str(year))]
        annual.append(dict(year=year, **{field: str(sum(row[field] for row in subset)) for field in aggregates[0] if field != "month"}))
    checks = {"status": "passed", "pdf_sha256": hashlib.sha256(PDF.read_bytes()).hexdigest(),
              "rows": 96, "numeric_source_cells": 1536, "first": expected[0], "last": expected[-1],
              "original_table_pdf_pages": [39, 40], "printed_table_pages": [36, 37],
              "independent_extractors": ["Poppler pdftotext -layout", "pdfplumber pdfminer layout"],
              "extractors_match_all_cells": True, "months_unique_contiguous": True,
              "numbers_missing": 0, "table_values_precision_brl_mn": "0.01",
              "negative_cells_preserved": [{"month": row["month"], "component": field, "value": str(row[field])}
                                            for row in rows for field in FIELDS if row[field] < 0],
              "aggregate_identity": "classes_1_5 + class_7 + class_6 = sum(all_16_components), exact Decimal arithmetic",
              "annual_nominal_sums_derived_not_independent_controls": annual}
    ROOT.mkdir(parents=True, exist_ok=False)
    (ROOT / "source_rows_pt.txt").write_text("\n".join(originals) + "\n", encoding="utf-8")
    write_csv(ROOT / "components_monthly.csv", rows)
    write_csv(ROOT / "aggregates_monthly.csv", aggregates)
    (ROOT / "extraction_checks.json").write_text(json.dumps(checks, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"rows": len(rows), "source_cells": 96 * 16, "first": str(aggregates[0]), "last": str(aggregates[-1]),
                      "independent_extractors_match": rows == other, "negative_cells": checks["negative_cells_preserved"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
