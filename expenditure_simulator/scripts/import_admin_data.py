#!/usr/bin/env python3
"""Import small, public administrative aggregates used in the simulator.

The script stores only monthly benefit-count aggregates and municipal Bolsa
Família totals. It never downloads individual beneficiary records.
"""
from __future__ import annotations

import hashlib
import io
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "admin_inputs"
AEPS_URL = (
    "https://www.gov.br/previdencia/pt-br/assuntos/previdencia-social/arquivos/"
    "copy_of_aeps-2025/secao-i-beneficios/subsecao-b-beneficios-emitidos/"
    "beneficios-emitidos/b-7-quantidade-mensal-de-beneficios-emitidos-segundo-"
    "os-grupos-de-especies-2017-2019"
)
MDS_BASE = (
    "https://www.gov.br/mds/pt-br/acoes-e-programas/bolsa-familia/"
    "paginas/bolsa-em-numeros/relatorios"
)
UFS = "ac al ap am ba ce df es go ma mg ms mt pa pb pe pi pr rj rn ro rr rs sc se sp to".split()
MONTHS = {2023: ("dezembro", "12"), 2024: ("dezembro", "12"), 2025: ("dezembro", "12")}


def fetch(url: str, tries: int = 4) -> bytes:
    error = None
    for attempt in range(tries):
        try:
            req = Request(url, headers={"User-Agent": "BrazilExpenditureSimulator/1.0 (research replication)"})
            with urlopen(req, timeout=45) as response:
                return response.read()
        except Exception as exc:  # retry transient gov.br errors
            error = exc
            time.sleep(0.5 * (attempt + 1))
    raise RuntimeError(f"could not retrieve {url}: {error}")


def parse_aeps() -> tuple[pd.DataFrame, dict]:
    raw = fetch(AEPS_URL)
    tables = pd.read_html(io.BytesIO(raw))
    monthly = {}
    for table in tables:
        if table.shape[0] < 25:
            continue
        labels = table.iloc[:, 0].astype(str).str.strip()
        for label, output in [("BENEFÍCIOS DO RGPS", "rgps_benefits_issued"),
                              ("Amparos Assistenciais", "bpc_assistance_benefits_issued")]:
            matches = table.index[labels.eq(label)].tolist()
            if not matches:
                continue
            row = table.loc[matches[0]]
            for col in table.columns[1:]:
                month = str(col[-1] if isinstance(col, tuple) else col).strip()
                value = str(row[col]).strip().replace(".", "").replace(",", ".")
                if month and value not in {"nan", "", "—", "-"}:
                    monthly.setdefault(month, {})[output] = int(float(value))
    order = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
             "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]
    rows = []
    for month_no, month in enumerate(order, 1):
        if month not in monthly:
            continue
        rows.append({"month": f"2025-{month_no:02d}", **monthly[month]})
    if len(rows) != 12:
        raise ValueError(f"AEPS parser expected 12 monthly rows, got {len(rows)}")
    return pd.DataFrame(rows), {"url": AEPS_URL, "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}


def one_uf(year: int, month_name: str, month_number: str, uf: str):
    url = f"{MDS_BASE}/{year}/{month_name}/relatorio_pbf_{month_number}_{year}_{uf}.xlsx/@@download/file"
    report_month = month_name
    try:
        raw = fetch(url)
    except RuntimeError:
        # The official December 2025 archive has no AL workbook; use its
        # immediately preceding official monthly report and disclose the mismatch.
        if (year, month_name, uf) != (2025, "dezembro", "al"):
            raise
        report_month = "novembro"
        url = f"{MDS_BASE}/2025/novembro/relatorio_pbf_11_2025_al.xlsx/@@download/file"
        raw = fetch(url)
    frame = pd.read_excel(io.BytesIO(raw), header=None, engine="openpyxl")
    header_idx = None
    for i in range(min(len(frame), 20)):
        row = frame.iloc[i].astype(str).str.strip()
        has_families = row.str.startswith("Famílias Atendidas").any()
        has_transfer = row.str.startswith("Total de Recursos Transferidos").any()
        if has_families and has_transfer:
            header_idx = i
            break
    if header_idx is None:
        raise ValueError(f"MDS sheet headers not found: {url}")
    header = frame.iloc[header_idx].astype(str).str.strip().tolist()
    family_candidates = ["Famílias Atendidas em pagamento", "Famílias Atendidas"]
    family_col = next((header.index(x) for x in family_candidates if x in header), None)
    transfer_col = next((i for i, x in enumerate(header) if x.startswith("Total de Recursos Transferidos")), None)
    if family_col is None or transfer_col is None:
        raise ValueError(f"MDS fields not found in {url}: {header}")
    # 2025 templates add a leading geographic code column; identify IBGE by label.
    ibge_col = 2
    for row_no in range(max(0, header_idx - 2), header_idx):
        row = frame.iloc[row_no].astype(str).str.strip().str.upper().tolist()
        if "IBGE" in row:
            ibge_col = row.index("IBGE")
            break
    data = frame.iloc[header_idx + 1:].copy()
    ibge = pd.to_numeric(data.iloc[:, ibge_col], errors="coerce")
    families = pd.to_numeric(data.iloc[:, family_col], errors="coerce")
    transfers = pd.to_numeric(data.iloc[:, transfer_col], errors="coerce")
    # Municipality rows have a seven-digit IBGE code; this excludes totals/notes.
    valid = ibge.between(1_000_000, 9_999_999) & families.notna() & transfers.notna()
    return {
        "year": year,
        "report_month": report_month,
        "uf": uf.upper(),
        "municipalities": int(valid.sum()),
        "families": float(families[valid].sum()),
        "transfer_brl": float(transfers[valid].sum()),
        "url": url,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "bytes": len(raw),
    }


def parse_bolsa() -> tuple[pd.DataFrame, list[dict]]:
    jobs = [(year, month, month_number, uf) for year, (month, month_number) in MONTHS.items() for uf in UFS]
    results = []
    failures = []
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(one_uf, *job): job for job in jobs}
        for future in as_completed(futures):
            try:
                results.append(future.result())
            except Exception as exc:
                failures.append({"job": futures[future], "error": str(exc)})
    if failures:
        raise RuntimeError(f"MDS import incomplete ({len(failures)}/{len(jobs)} failures): {failures[:3]}")
    detail = pd.DataFrame(results).sort_values(["year", "uf"])
    national = detail.groupby("year", as_index=False).agg(
        municipalities=("municipalities", "sum"),
        families=("families", "sum"),
        transfer_brl=("transfer_brl", "sum"),
        source_files=("uf", "count"),
    )
    national["transfer_brl_per_family"] = national.transfer_brl / national.families
    national["month"] = "December"
    cols = ["year", "month", "municipalities", "families", "transfer_brl", "transfer_brl_per_family", "source_files"]
    return national[cols], detail.to_dict(orient="records")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    aeps, aeps_source = parse_aeps()
    aeps.to_csv(OUT / "inss_aeps_benefits_issued_2025.csv", index=False)
    bolsa, bolsa_detail = parse_bolsa()
    bolsa.to_csv(OUT / "bolsa_familia_december_admin.csv", index=False)
    manifest = {
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "privacy": "Only public aggregate tables are stored; no beneficiary-level records are imported.",
        "inss_aeps": aeps_source,
        "bolsa_familia_source_page": "https://www.gov.br/mds/pt-br/acoes-e-programas/bolsa-familia/paginas/bolsa-em-numeros/relatorios",
        "bolsa_familia_snapshots": "December 2023, 2024, and 2025; sum of municipal reports for all 27 UFs. The official AL December 2025 workbook was unavailable, so AL uses November 2025 and this is flagged in the detail manifest.",
        "bolsa_familia_uf_sources": bolsa_detail,
        "interpretation": "AEPS is benefit stocks issued; MDS is a month-end administrative payment snapshot. They are not interchangeable with Treasury cash expenditure.",
    }
    (OUT / "admin_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    print(f"AEPS: {len(aeps)} monthly rows; RGPS Dec={int(aeps.iloc[-1].rgps_benefits_issued):,}; BPC Dec={int(aeps.iloc[-1].bpc_assistance_benefits_issued):,}")
    print("Bolsa Família:")
    print(bolsa.to_string(index=False))


if __name__ == "__main__":
    main()
