#!/usr/bin/env python3
"""Import AEPS RGPS/BPC benefit counts and issued values for driver diagnostics.

The historical supplement provides annual totals and December benefit stocks
through 2023. AEPS 2024/2025 table archives provide monthly counts and issued
values. The output keeps those measurement differences explicit.
"""
from __future__ import annotations

import hashlib
import io
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "admin_inputs"
URLS = {
    "historical": "https://www.gov.br/previdencia/pt-br/assuntos/previdencia-social/arquivos/aeps_supl_historico_2023.zip",
    "2024": "https://www.gov.br/previdencia/pt-br/assuntos/previdencia-social/arquivos/aeps_2024.zip",
    "2025": "https://www.gov.br/previdencia/pt-br/assuntos/previdencia-social/arquivos/aeps_2025-1.zip",
}
MONTHS = {"janeiro": 1, "fevereiro": 2, "março": 3, "marco": 3, "abril": 4,
          "maio": 5, "junho": 6, "julho": 7, "agosto": 8, "setembro": 9,
          "outubro": 10, "novembro": 11, "dezembro": 12}


def fetch(url: str, attempts: int = 6) -> bytes:
    error = None
    for attempt in range(attempts):
        try:
            req = Request(url, headers={"User-Agent": "BrazilExpenditureSimulator/1.0 (research replication)"})
            with urlopen(req, timeout=90) as response:
                return response.read()
        except Exception as exc:
            error = exc
            time.sleep(1 + attempt)
    raise RuntimeError(f"failed to download {url}: {error}")


def find_row(frame: pd.DataFrame, label: str) -> pd.Series:
    labels = frame.iloc[:, 0].astype(str).str.normalize("NFKD").str.encode("ascii", errors="ignore").str.decode("ascii").str.upper().str.strip()
    if label == "rgps":
        candidates = labels[labels.eq("BENEFICIOS DO RGPS")]
    else:
        candidates = labels[labels.str.startswith("AMPAROS ASSISTENCIAIS")]
    if candidates.empty:
        raise ValueError(f"could not locate {label} row in AEPS table")
    return frame.loc[candidates.index[0]]


def numeric_year_map(frame: pd.DataFrame, row: pd.Series, first_year: int, last_year: int) -> dict[int, float]:
    years = {}
    for col in frame.columns:
        value = pd.to_numeric(pd.Series([frame.iloc[5][col]]), errors="coerce").iloc[0]
        if pd.notna(value) and first_year <= int(value) <= last_year:
            amount = pd.to_numeric(pd.Series([row[col]]), errors="coerce").iloc[0]
            if pd.notna(amount):
                years[int(value)] = float(amount)
    return years


def read_historical_supplement(raw: bytes) -> tuple[dict[int, dict], dict]:
    outer = ZipFile(io.BytesIO(raw))
    inner_name = next(name for name in outer.namelist() if "historico_xlsx.zip" in name.lower())
    inner = ZipFile(io.BytesIO(outer.read(inner_name)))
    quantity = pd.read_excel(io.BytesIO(inner.read("23SH1_10.xlsx")), header=None)
    value = pd.read_excel(io.BytesIO(inner.read("23SH1_12.xlsx")), header=None)
    rows = {}
    for component in ("rgps", "bpc"):
        count_map = numeric_year_map(quantity, find_row(quantity, component), 2005, 2023)
        value_map = numeric_year_map(value, find_row(value, component), 2005, 2023)
        for year in sorted(set(count_map) & set(value_map)):
            rows.setdefault(year, {})[component] = {
                "benefits_year_end": count_map[year],
                "benefits_average_monthly": np.nan,
                "issued_value_brl": value_map[year],
                "count_measure": "December position; historical supplement",
                "value_measure": "annual issued benefits; source table is in R$",
            }
    return rows, {"url": URLS["historical"], "sha256": hashlib.sha256(raw).hexdigest(),
                  "bytes": len(raw), "inner_workbook": inner_name}


def extract_archive_table(raw: bytes, table_number: int) -> tuple[list[pd.DataFrame], str]:
    outer = ZipFile(io.BytesIO(raw))
    pattern = re.compile(rf"(?:^|/)(?:2[45])SB0?{table_number}(?:\.xlsx)$", re.IGNORECASE)
    names = [n for n in outer.namelist() if pattern.search(n)]
    if len(names) != 1:
        raise ValueError(f"expected one AEPS SB{table_number} table, got {names[:5]}")
    workbook = pd.ExcelFile(io.BytesIO(outer.read(names[0])))
    frames = [pd.read_excel(workbook, sheet_name=sheet, header=None) for sheet in workbook.sheet_names]
    return frames, names[0]


def read_monthly_table(frames: list[pd.DataFrame], component: str, year: int, is_value: bool) -> dict:
    monthly = {}
    for frame in frames:
        row = find_row(frame, component)
        months = {}
        for idx in frame.index[:12]:
            values = (frame.loc[idx].astype(str).str.normalize("NFKD").str.encode("ascii", errors="ignore")
                      .str.decode("ascii").str.lower().str.replace(r"\s*\([^)]*\)", "", regex=True).str.strip())
            candidate = {col: MONTHS[val] for col, val in values.items() if val in MONTHS}
            if len(candidate) >= 5:
                months = candidate
                break
        if not months:
            raise ValueError(f"could not identify month columns for AEPS {year}")
        for col, month_number in months.items():
            val = pd.to_numeric(pd.Series([row[col]]), errors="coerce").iloc[0]
            if pd.notna(val):
                monthly[month_number] = float(val) * (1000.0 if is_value else 1.0)
    if len(monthly) != 12:
        raise ValueError(f"AEPS {year} expected 12 non-missing monthly observations, got {len(monthly)}")
    if is_value:
        return {"issued_value_brl": sum(monthly.values()), "value_measure": "sum of monthly issued-value table; R$ thousand converted to R$"}
    return {"benefits_year_end": monthly[12], "benefits_average_monthly": float(np.mean(list(monthly.values()))),
            "count_measure": "December position and arithmetic mean of monthly issued-benefit stocks"}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rows, hist_manifest = read_historical_supplement(fetch(URLS["historical"]))
    source_meta = {"historical_supplement": hist_manifest, "annual_monthly_tables": {}}
    for year in (2024, 2025):
        raw = fetch(URLS[str(year)])
        source_meta["annual_monthly_tables"][str(year)] = {
            "url": URLS[str(year)], "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw), "tables": {}}
        qframe, qname = extract_archive_table(raw, 7)
        vframe, vname = extract_archive_table(raw, 8)
        source_meta["annual_monthly_tables"][str(year)]["tables"] = {"quantity": qname, "value": vname}
        for component in ("rgps", "bpc"):
            rows.setdefault(year, {})[component] = {
                **read_monthly_table(qframe, component, year, is_value=False),
                **read_monthly_table(vframe, component, year, is_value=True),
            }

    output = []
    for year in sorted(rows):
        for component in ("rgps", "bpc"):
            if component not in rows[year]:
                continue
            output.append({"year": year, "component": component, **rows[year][component]})
    frame = pd.DataFrame(output)
    frame.to_csv(OUT / "aeps_annual_driver_history.csv", index=False, float_format="%.6f")
    source_meta.update({"retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
                        "interpretation": "Administrative issued-benefit counts and values are drivers/diagnostics, not interchangeable with Treasury cash spending. Historical counts are December stocks; monthly averages are available for 2024-25 from the imported monthly tables."})
    (OUT / "aeps_driver_history_manifest.json").write_text(json.dumps(source_meta, indent=2, ensure_ascii=False) + "\n")
    print(f"AEPS driver rows: {len(frame)}; years {frame.year.min()}–{frame.year.max()}; groups={frame.component.unique().tolist()}")
    print(frame.groupby("component").tail(3).to_string(index=False))


if __name__ == "__main__":
    main()
