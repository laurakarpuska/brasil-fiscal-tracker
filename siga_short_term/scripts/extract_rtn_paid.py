#!/usr/bin/env python3
"""Preserve all monetary series of RTN table 1.5 without summing hierarchies."""
import argparse
import json
import re
from pathlib import Path

from extract_rtn import Workbook, monthly_sheet, sha256, write_csv


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xlsx", required=True)
    parser.add_argument("--provenance", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    book = Workbook(args.xlsx)
    cells, _ = book.sheet("1.5")
    fields, dictionary = {}, {}
    for reference, label in cells.items():
        if not re.fullmatch(r"A\d+", reference) or not isinstance(label, str):
            continue
        match = re.match(r"^((?:\d+(?:\.\d+)*)|m(?:\.\d+)*)(?:\.\s|\s)", label)
        if not match:
            continue
        code = match[1]
        field = "account_" + code.replace(".", "_")
        if field in fields:
            raise ValueError(f"Repeated account code {code}")
        fields[field] = label.strip()
        dictionary[field] = {"source_account_code": code, "source_label": label, "source_label_cell": reference,
                             "parent_account_code": code.rsplit(".", 1)[0] if "." in code else None,
                             "section": "memorandum" if code.startswith("m") else "revenue_sharing" if code.startswith("1") else "primary_expenditure"}
    data, locations = monthly_sheet(book, "1.5", fields)
    provenance = json.loads(Path(args.provenance).read_text(encoding="utf-8"))
    if sha256(args.xlsx) != provenance.get("sha256"):
        raise ValueError("Original XLSX hash does not match provenance")
    out = Path(args.out)
    target, manifest = out / "rtn_value_paid_components.csv", out / "rtn_value_paid_metadata.json"
    if target.exists() or manifest.exists():
        raise FileExistsError("Paid-table outputs already exist")
    out.mkdir(parents=True, exist_ok=True)
    write_csv(target, data)
    info = {"source_type": "official_treasury_value_paid", "scope": "central_government",
            "frequency": "monthly", "unit": "BRL_million", "price_basis": "current",
            "accounting_basis": "value_paid", "source_sheet": "1.5", "row_count": len(data),
            "observation_start": data[0]["month"], "observation_end": data[-1]["month"],
            "monetary_accounts": len(fields), "source_url": provenance["url"],
            "source_page_url": provenance["source_page"], "source_sha256": sha256(args.xlsx),
            "retrieved_at_utc": provenance["retrieved_at_utc"], "data_file": target.name,
            "data_sha256": sha256(target), "columns": ["month", *fields],
            "missing_cells_preserved": sum(row[field] is None for row in data for field in fields),
            "classification": dictionary, "source_cells": locations,
            "limitations": ["Source is Treasury table 1.5, not a direct Siga export.",
                            "Value paid is distinct from effective payment in RTN tables 1.1/1.2.",
                            "The matrix includes totals, children and memorandum items; summing every column would double-count.",
                            "All source zeros, negative values and blanks are preserved; no interpolation or zero-filling.",
                            "No concatenation with Ipea or RTN effective-payment series was performed."]}
    manifest.write_text(json.dumps(info, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"rows": len(data), "accounts": len(fields), "start": data[0]["month"], "end": data[-1]["month"], "sha256": info["data_sha256"]}))


if __name__ == "__main__":
    main()
