"""Extract published SPE series from the archived workbook without splicing vintages."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

from openpyxl import load_workbook

HERE = Path(__file__).resolve().parents[1]
SOURCE = HERE / "data/spe_2024/series_historicas_rfe_2025_2024.xlsx"
URL = "https://www.gov.br/fazenda/pt-br/assuntos/politica-fiscal/atuacao-spe/resultado-fiscal-estrutural/tabelas-de-dados/series_historicas_rfe_2025_2024.xlsx/@@download/file"
SCOPES = ("union", "regional", "general_government", "state_enterprises", "consolidated_public_sector")
MEASURES = ("observed_pct_actual_gdp", "recurring_pct_actual_gdp", "structural_pct_potential_gdp")


def extract(source=SOURCE, out=SOURCE.parent):
    book = load_workbook(source, read_only=True, data_only=True)
    out.mkdir(parents=True, exist_ok=True)
    for sheet, frequency in (("Resumo_ANUAL", "annual"), ("Resumo_TRIMESTRAL", "quarterly")):
        records = []
        for r in book[sheet].values:
            if not hasattr(r[0], "year") or r[1] is None:
                continue
            year = r[0].year
            period = str(year) if frequency == "annual" else f"{year}Q{(r[0].month-1)//3+1}"
            row = {"period": period}
            for i, scope in enumerate(SCOPES):
                for j, measure in enumerate(MEASURES):
                    row[f"{scope}_{measure}"] = r[2+i*3+j]
            records.append(row)
        if not records or len({r["period"] for r in records}) != len(records):
            raise ValueError("Empty or duplicate periods")
        with (out / f"{frequency}.csv").open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(records)
    manifest = dict(source_url=URL, sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                    edition="SPE historical workbook 2024 edition", source_sheets=["Resumo_ANUAL","Resumo_TRIMESTRAL"],
                    note="Published vintage; annual ends 2024, quarterly ends 2025Q2. Preserve separately from 2025 bulletin.")
    (out / "manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")


if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--source",type=Path,default=SOURCE)
    p.add_argument("--out",type=Path,default=SOURCE.parent)
    a=p.parse_args()
    extract(a.source,a.out)
