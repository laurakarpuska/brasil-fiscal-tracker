"""Acquire and validate a new official monthly vintage in a new directory."""
import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from merge_monthly import merge

ROOT = Path(__file__).resolve().parents[2]
CATALOG = "https://www.tesourotransparente.gov.br/ckan/api/3/action/package_show?id=resultado-do-tesouro-nacional"


def get(url):
    with urllib.request.urlopen(url, timeout=180) as response:
        return response.read(), response.url, response.status, dict(response.headers)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="New directory for derived vintage")
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError("Output directory already exists")
    with tempfile.TemporaryDirectory() as temp:
        tmp = Path(temp)
        proc = subprocess.run([sys.executable, str(ROOT / "siga_short_term/scripts/download_bcb.py"),
            "--out", str(tmp / "bcb")], capture_output=True, text=True)
        manifest = json.loads((tmp / "bcb/manifest.json").read_text())
        if proc.returncode:
            checks = manifest.get("identity_checks", [])
            if manifest.get("status") != "identity_check_failed" or not checks:
                raise RuntimeError(proc.stderr or proc.stdout[-2000:])
            failures = [f for check in checks for f in check.get("failures", [])]
            if not failures or any(f["month"] >= "2010-01" for f in failures):
                raise ValueError("Modern BCB accounting checks failed")
        catalog, _, _, _ = get(CATALOG)
        resources = json.loads(catalog)["result"]["resources"]
        candidates = [r for r in resources if r.get("format", "").upper() == "XLSX"
                      and "Série Histórica - Mensal" in r.get("name", "")]
        if len(candidates) != 1:
            raise ValueError("Expected one official monthly RTN workbook")
        url = candidates[0]["url"]
        data, resolved, status, headers = get(url)
        if status != 200 or data[:2] != b"PK":
            raise ValueError("Invalid RTN workbook response")
        workbook = tmp / "rtn.xlsx"
        workbook.write_bytes(data)
        provenance = dict(url=url, resolved_url=resolved, http_status=status,
            source_page="https://www.tesourotransparente.gov.br/ckan/dataset/resultado-do-tesouro-nacional",
            retrieved_at_utc=datetime.now(timezone.utc).isoformat(),
            sha256=hashlib.sha256(data).hexdigest(), headers={"last-modified": headers.get("Last-Modified")})
        (tmp / "provenance.json").write_text(json.dumps(provenance))
        subprocess.run([sys.executable, str(ROOT / "siga_short_term/scripts/extract_rtn.py"),
            "--xlsx", str(workbook), "--provenance", str(tmp / "provenance.json"),
            "--bcb", str(tmp / "bcb/bcb_monthly.csv"), "--out", str(tmp / "rtn")], check=True)
        result = merge(tmp / "rtn/rtn_monthly.csv", tmp / "rtn/reconciliation_monthly.csv",
                       tmp / "bcb/bcb_monthly.csv", args.out)
        result.update(retrieved_at_utc=provenance["retrieved_at_utc"], rtn=provenance,
            rtn_validation=json.loads((tmp / "rtn/rtn_validation.json").read_text()),
            bcb_series=[{k: s.get(k) for k in ("code", "source_url", "sha256", "last_month", "http_status")}
                        for s in manifest["series"]],
            bcb_validation_status=manifest["status"],
            bcb_validation_note="Historical discrepancies before 2010 retained in source; modern checks passed")
        (args.out / "manifest.json").write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n")
        print(json.dumps({k:result[k] for k in ("first", "last", "rows", "sha256")}, indent=2))


if __name__ == "__main__":
    main()
