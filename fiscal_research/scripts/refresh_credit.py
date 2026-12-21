"""Refresh official credit snapshots in an isolated CI checkout and record provenance."""
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FI = ROOT / "fiscal_impulse"
OUT = ROOT / "fiscal_research/results"


def main():
    for script in ("update_parafiscal_credit.py", "build_parafiscal_credit_monitor.py"):
        subprocess.run([sys.executable, str(FI / "scripts" / script)], cwd=ROOT, check=True)
    files = {}
    for code, name in (("20604", "bcb_sgs_20604_stock.csv"), ("20694", "bcb_sgs_20694_concessions.csv")):
        path = FI / "data" / name
        files[code] = {"url": f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados?formato=json",
                       "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "credit_refresh_manifest.json").write_text(json.dumps({
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "series": files, "nominal_gdp_vintage": "archived repository snapshot",
        "status": "credit only; no automatic update to fiscal balances or GDP"
    }, indent=2)+"\n")
    subprocess.run([sys.executable, str(ROOT / "fiscal_research/scripts/build.py")], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
