#!/usr/bin/env python3
"""Import monthly IPCA variation from Banco Central do Brasil SGS 433."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "source_inputs"
URL = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados?formato=json&dataInicial=01/01/2008&dataFinal=31/12/2025"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    req = Request(URL, headers={"User-Agent": "BrazilExpenditureSimulator/1.0 (research replication)"})
    with urlopen(req, timeout=30) as response:
        raw = response.read()
    frame = pd.DataFrame(json.loads(raw))
    frame["month"] = pd.to_datetime(frame["data"], dayfirst=True).dt.to_period("M").astype(str)
    frame["ipca_mom_pct"] = pd.to_numeric(frame["valor"], errors="raise")
    frame[["month", "ipca_mom_pct"]].to_csv(OUT / "ipca_monthly.csv", index=False, float_format="%.4f")
    manifest = {
        "source": "Banco Central do Brasil, SGS 433 (IPCA monthly change)",
        "url": URL,
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "raw_sha256": hashlib.sha256(raw).hexdigest(),
        "rows": len(frame),
        "first_month": frame.month.iloc[0],
        "last_month": frame.month.iloc[-1],
        "unit": "percent month over month",
    }
    (OUT / "ipca_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(manifest, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
