#!/usr/bin/env python3
"""Import official MTE monthly formal-worker unemployment insurance aggregates."""
from __future__ import annotations

import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "admin_inputs"
URL = (
    "https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/acoes-e-programas/"
    "programas-projetos-acoes-obras-e-atividades/estatisticas-trabalho/seguro-desemprego/"
    "3-serie-historica-do-seguro-desemprego-2000-a-2025-atualizado-em-14-05-2025.xlsx"
)


def brazil_series(raw: bytes, sheet: str, output: str) -> pd.DataFrame:
    frame = pd.read_excel(io.BytesIO(raw), sheet_name=sheet, header=None, engine="openpyxl")
    header_row = next(i for i in range(min(12, len(frame))) if frame.iloc[i].astype(str).str.contains(r"\d{4}/\d{2}", regex=True).any())
    months = frame.iloc[header_row].astype(str).str.extract(r"(\d{4}/\d{2})", expand=False)
    brazil_row = next(i for i in range(header_row + 1, len(frame)) if str(frame.iloc[i, 1]).strip().upper() == "BRASIL")
    values = pd.to_numeric(frame.iloc[brazil_row, :], errors="coerce")
    rows = []
    for column, month in months.items():
        if pd.notna(month) and pd.notna(values.iloc[column]):
            rows.append({"month": month.replace("/", "-"), output: float(values.iloc[column])})
    return pd.DataFrame(rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    request = Request(URL, headers={"User-Agent": "BrazilExpenditureSimulator/1.0 (research replication)"})
    with urlopen(request, timeout=60) as response:
        raw = response.read()
    value = brazil_series(raw, "Tabela 4", "ui_formal_value_brl")
    parcels = brazil_series(raw, "Tabela 3", "ui_formal_parcels_paid")
    merged = value.merge(parcels, on="month", how="outer", validate="one_to_one").sort_values("month")
    merged.to_csv(OUT / "mte_unemployment_insurance_monthly.csv", index=False, float_format="%.2f")
    manifest = {
        "source": "Ministry of Labour and Employment, Formal Unemployment Insurance historical tables 3 and 4",
        "url": URL,
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "raw_sha256": hashlib.sha256(raw).hexdigest(),
        "raw_bytes": len(raw),
        "rows": len(merged),
        "first_month": merged.month.iloc[0],
        "last_month": merged.month.iloc[-1],
        "measurement": "formal-worker monthly benefit installments paid and BRL paid; table 4 is payment by month",
        "coverage_limit": "latest workbook observation is 2025-04; not a full unemployment-insurance universe or Treasury cash-account split",
    }
    (OUT / "mte_unemployment_insurance_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(manifest, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
