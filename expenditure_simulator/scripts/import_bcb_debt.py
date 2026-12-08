#!/usr/bin/env python3
"""Download BCB SGS 13762 (general-government gross debt / GDP) and archive it."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "source_inputs"
URL = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.13762/dados?formato=json&dataInicial=01/12/2006&dataFinal=31/10/2026"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    request = Request(URL, headers={"User-Agent": "BrazilExpenditureSimulator/1.0 (research replication)"})
    with urlopen(request, timeout=30) as response:
        raw = response.read()
    payload = json.loads(raw)
    frame = pd.DataFrame(payload)
    frame["month"] = pd.to_datetime(frame["data"], dayfirst=True).dt.to_period("M").astype(str)
    frame["dbgg_pct_gdp"] = pd.to_numeric(frame["valor"], errors="raise")
    frame[["month", "dbgg_pct_gdp"]].to_csv(OUT / "dbgg_ratio_monthly.csv", index=False, float_format="%.4f")
    manifest = {
        "source": "Banco Central do Brasil, SGS 13762",
        "url": URL,
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "raw_sha256": hashlib.sha256(raw).hexdigest(),
        "raw_bytes": len(raw),
        "rows": len(frame),
        "latest_month": frame.month.iloc[-1],
        "latest_dbgg_pct_gdp": float(frame.dbgg_pct_gdp.iloc[-1]),
        "definition": "General-government gross debt at month-end as percent of GDP; official BCB series.",
    }
    (OUT / "dbgg_ratio_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(manifest, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
