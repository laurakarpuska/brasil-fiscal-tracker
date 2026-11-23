#!/usr/bin/env python3
"""Audit the IFI transcription; this does not validate a Siga extraction."""
from __future__ import annotations
from collections import defaultdict
from decimal import Decimal
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "reference" / "ifi_raf118_combustiveis_2026-11-17.json"
OUT = ROOT / "data" / "reference" / "ifi_reference_checks.json"

def main():
    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    fields = ("autorizado", "pago", "disponivel")
    totals = {key: Decimal("0") for key in fields}
    actions = defaultdict(lambda: {key: Decimal("0") for key in fields})
    seen = set()
    for row in data["table5_rows"]:
        key = (row["mp_credito"], row["acao"])
        if key in seen:
            raise ValueError(f"Duplicate reference row: {key}")
        seen.add(key)
        values = {field: Decimal(row[field]) for field in fields}
        if values["autorizado"] - values["pago"] != values["disponivel"]:
            raise ValueError(f"Reference arithmetic mismatch: {key}")
        for field, value in values.items():
            totals[field] += value
            actions[row["acao"]][field] += value
    published = {key: Decimal(value) for key, value in data["published_table5_totals"].items()}
    if totals != published:
        raise ValueError(f"Detailed rows do not match published totals: {totals} != {published}")
    checks = {row["metric"]: Decimal(row["value"]) for row in data["independently_reported_checks"]}
    paid_by_period = (checks["pagamentos_subvencoes_2026_jan_set_ob"]
                      + checks["pagamentos_subvencoes_outubro"]
                      + checks["pagamentos_subvencoes_novembro_parcial"])
    if paid_by_period != totals["pago"]:
        raise ValueError("Reported payment periods do not sum to the table total.")
    def as_text(values):
        return {key: format(value, ".2f") for key, value in values.items()}
    report = {
        "status": "transcription_arithmetic_verified",
        "source_file": SOURCE.name,
        "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "reference_date": data["provenance"]["data_through"],
        "unit": "BRL_billion",
        "detail_rows": len(seen),
        "source_row_identities_match": True,
        "source_detail_matches_published_totals": True,
        "reported_payment_periods_match_total": True,
        "totals": as_text(totals),
        "by_action": {action: as_text(values) for action, values in sorted(actions.items())},
        "ob_minus_rtn_jan_sep_2026": format(
            checks["pagamentos_subvencoes_2026_jan_set_ob"] -
            checks["pagamentos_subvencoes_2026_jan_set_rtn"], ".2f"),
        "siga_extraction_reproduced": False,
        "forecast_produced": False,
        "notes": [
            "Published rounded amounts were preserved. Totals are not more precise than the source.",
            "OB versus RTN difference is a reconciliation item, not a fitted correction.",
            "Authorized but unpaid is not total accrued or overdue liabilities.",
            "November reference is partial through 2026-11-17."
        ]
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
