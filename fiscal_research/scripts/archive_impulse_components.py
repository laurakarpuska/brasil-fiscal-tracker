"""Archive components from a verified RTN extraction made by extract_rtn.py."""
import argparse
import hashlib
import json
from pathlib import Path

import build as base


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extraction-dir", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    source, out = args.extraction_dir, args.out
    if out.exists():
        raise FileExistsError("Choose a new output directory")
    manifest = json.loads((source / "source_manifest.json").read_text())
    for name in ("rtn_components_monthly.csv", "rtn_monthly.csv"):
        if digest(source / name) != manifest["files"][name]["sha256"]:
            raise ValueError(f"Extraction hash mismatch: {name}")
    out.mkdir(parents=True)
    name = "rtn_components_monthly.csv"
    (out / name).write_bytes((source / name).read_bytes())
    rows = [{k: r[k] for k in ("month", "revenue_sharing_brl_mn")}
            for r in base.read(source / "rtn_monthly.csv")]
    base.write(out / "rtn_transfers_monthly.csv", rows)
    result = dict(source_url=manifest["resolved_source_url"],
        source_sha256=manifest["source_sha256"], retrieved_at_utc=manifest["retrieved_at_utc"],
        sheet="1.1", units="nominal BRL million",
        extractor="siga_short_term/scripts/extract_rtn.py",
        component_mapping="COMPONENTS; transfer from CORE revenue_sharing_brl_mn",
        files={p.name: digest(p) for p in sorted(out.glob("*.csv"))},
        notes="Snapshot of published rows. Zero values retained; historical classification may change.")
    (out / "manifest.json").write_text(json.dumps(result, indent=2, ensure_ascii=False)+"\n")


if __name__ == "__main__":
    main()
