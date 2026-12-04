#!/usr/bin/env python3
"""Extract annual Union subsidy totals from the official OSU workbook.

The workbook reports nominal values in R$ thousand and percentage-of-GDP tables.
The output keeps the workbook vintage and distinguishes tax, financial and credit
subsidies. It does not convert this footprint into a causal demand impulse.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

from openpyxl import load_workbook

ROWS = {
    "financial_subsidies": 4,
    "credit_subsidies": 38,
    "tax_expenditures": 66,
}


def number(value):
    if value is None or value == "":
        return None
    return float(value)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("fontes/oficiais/subsidios/OSU_2025_anexo_oficial.xlsx"))
    parser.add_argument("--output", type=Path, default=Path("fiscal_impulse/data/osu_subsidies_annual.csv"))
    args = parser.parse_args()
    book = load_workbook(args.input, data_only=True, read_only=True)
    tab1, tab4, tab8 = book["Tab_1"], book["Tab_4"], book["Tab_8"]
    years = [int(tab1.cell(3, col).value) for col in range(4, 27)]
    records = []
    for i, year in enumerate(years):
        col1 = 4 + i
        col8 = 5 + i
        source_thousand = {name: number(tab1.cell(row, col1).value) for name, row in ROWS.items()}
        gdp_thousand = number(tab8.cell(5, col8).value)
        if gdp_thousand is None or gdp_thousand <= 0:
            raise ValueError(f"Missing/nonpositive OSU GDP for {year}")
        row = {
            "year": year,
            "gdp_brl_mn": gdp_thousand / 1000,
        }
        for name, value in source_thousand.items():
            row[f"{name}_brl_mn"] = None if value is None else value / 1000
            ratio = None if value is None else 100 * value / gdp_thousand
            row[f"{name}_pct_gdp"] = ratio
            published = number(tab4.cell(ROWS[name], col1).value)
            if ratio is not None and published is not None and abs(ratio - published) > 1e-6:
                raise AssertionError(f"Tab_1 / Tab_4 mismatch: {year} {name}: {ratio} vs {published}")
        row["support_footprint_brl_mn"] = (
            None if any(row[f"{n}_brl_mn"] is None for n in ROWS)
            else sum(row[f"{n}_brl_mn"] for n in ROWS)
        )
        row["support_footprint_pct_gdp"] = (
            None if any(row[f"{n}_pct_gdp"] is None for n in ROWS)
            else sum(row[f"{n}_pct_gdp"] for n in ROWS)
        )
        records.append(row)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fields = list(records[0])
    with args.output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in records:
            writer.writerow({k: "" if v is None else (str(v) if k == "year" else f"{v:.8f}") for k, v in row.items()})
    print(f"Wrote {len(records)} annual observations: {records[0]['year']}–{records[-1]['year']}")
    print(f"2025 support footprint: {records[-1]['support_footprint_pct_gdp']:.4f}% GDP")


if __name__ == "__main__":
    main()

