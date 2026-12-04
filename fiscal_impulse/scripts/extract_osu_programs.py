#!/usr/bin/env python3
"""Extract OSU credit-benefit estimates by programme, preserving missing statuses."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook

DEFAULT_INPUT = Path("fontes/oficiais/subsidios/OSU_2025_anexo_oficial.xlsx")
DEFAULT_OUTPUT = Path("fiscal_impulse/data/osu_credit_programs_annual.csv")
DEFAULT_MANIFEST = Path("fiscal_impulse/results/osu_credit_programs_extraction_manifest.json")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    args = parser.parse_args()

    wb = load_workbook(args.input, data_only=True, read_only=True)
    ws = wb["Tab_1"]
    total_row = 38
    rows = []
    complete_total_checks = []
    for col in range(4, 27):
        year = int(ws.cell(3, col).value)
        source_vintage = "current_new_method" if year == 2025 else "published_OSU_value"
        numeric_program_sum = 0.0
        complete = True
        for row_number in range(39, 66):
            program = str(ws.cell(row_number, 2).value).strip()
            raw = ws.cell(row_number, col).value
            if isinstance(raw, (int, float)):
                status = "reported"
                value_thousand = float(raw)
                value_mn = value_thousand / 1000
                numeric_program_sum += value_thousand
            elif raw is None:
                status, value_thousand, value_mn = "blank", None, None
                complete = False
            elif str(raw).strip().lower() == "n.d.":
                status, value_thousand, value_mn = "not_disclosed", None, None
                complete = False
            else:
                status, value_thousand, value_mn = "other_text", None, None
                complete = False
            rows.append({
                "year": year,
                "program": program,
                "source_tab_row": row_number,
                "source_method_vintage": source_vintage,
                "source_value_status": status,
                "reported_value_brl_thousand": value_thousand,
                "reported_value_brl_mn": value_mn,
                "source": "OSU 2025 official workbook, Tab_1",
            })
        total = ws.cell(total_row, col).value
        if complete:
            if not isinstance(total, (int, float)):
                raise AssertionError(f"{year}: Tab_1 aggregate is not numeric")
            error = numeric_program_sum - float(total)
            if abs(error) > 0.01:
                raise AssertionError(f"{year}: programme rows differ from Tab_1 total by {error:g} R$ thousand")
            complete_total_checks.append({"year": year, "component_sum_brl_thousand": numeric_program_sum, "published_total_brl_thousand": float(total), "difference_brl_thousand": error})

    args.output.parent.mkdir(parents=True, exist_ok=True)
    fields = list(rows[0])
    with args.output.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: "" if value is None else (f"{value:.8f}" if isinstance(value, float) else value) for key, value in row.items()})

    status_counts = Counter(row["source_value_status"] for row in rows)
    try:
        source_path = args.input.resolve().relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        source_path = str(args.input.resolve())
    manifest = {
        "source_file": source_path,
        "source_sha256": sha256_file(args.input),
        "source_sheet": "Tab_1",
        "source_programme_rows": "39:65",
        "source_total_row": 38,
        "source_year_columns": "D:Z",
        "output_file": args.output.as_posix(),
        "output_rows": len(rows),
        "year_min": min(row["year"] for row in rows),
        "year_max": max(row["year"] for row in rows),
        "programme_count": len({row["program"] for row in rows}),
        "source_value_status_counts": dict(sorted(status_counts.items())),
        "complete_year_total_checks": complete_total_checks,
        "missing_value_rule": "Blank, n.d., and other text values are preserved as separate statuses and never imputed as zero.",
        "vintage_rule": "The 2025 workbook values use the current method; 2020-24 published values retain the previous method and are separately bridged in OSU 2025 Appendix C, Table 5.",
    }
    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    args.manifest.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} programme-year rows for {manifest['year_min']}–{manifest['year_max']}.")
    print(f"Preserved status counts: {dict(status_counts)}.")
    print(f"Validated complete component totals for {len(complete_total_checks)} years.")


if __name__ == "__main__":
    main()

