#!/usr/bin/env python3
"""Download the full available history of the configured monthly BCB series.

Only official SGS HTTP GET requests are used. Each run requires a new output
directory. The output preserves original JSON bytes, signs, units and missing
values, and adds explicitly named surplus-positive balance columns.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import datetime as dt
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
import sys
from urllib import error, parse, request
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "bcb_series.json"


def json_write(path: Path, value: dict | list) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def month_range(start: str, end: str) -> list[str]:
    year, month = map(int, start.split("-"))
    months = []
    while f"{year:04d}-{month:02d}" <= end:
        months.append(f"{year:04d}-{month:02d}")
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return months


def parse_series(raw: bytes, as_of: dt.date) -> dict[str, Decimal]:
    payload = json.loads(raw)
    if not isinstance(payload, list) or not payload:
        raise ValueError("SGS returned an empty or invalid JSON array")
    result = {}
    for index, item in enumerate(payload):
        if not isinstance(item, dict) or "data" not in item or "valor" not in item:
            raise ValueError(f"SGS row {index} lacks data/valor")
        observation = dt.datetime.strptime(item["data"], "%d/%m/%Y").date()
        if observation > as_of:
            raise ValueError(f"Observation {observation} exceeds the requested cutoff {as_of}")
        month = observation.strftime("%Y-%m")
        if month in result:
            raise ValueError(f"More than one observation in {month}; this contract requires a monthly series")
        if not isinstance(item["valor"], str) or not item["valor"].strip():
            raise ValueError(f"Missing numeric value at {month}; missing is not zero")
        try:
            value = Decimal(item["valor"])
        except InvalidOperation as exc:
            raise ValueError(f"Invalid numeric value at {month}") from exc
        if not value.is_finite():
            raise ValueError(f"Non-finite numeric value at {month}")
        result[month] = value
    return dict(sorted(result.items()))


def fetch_series(spec: dict, as_of: dt.date, timeout: float) -> tuple[dict, bytes | None, dict]:
    # Monthly SGS endpoints allow a complete history. The final date makes the
    # requested observation window explicit while keeping the start open.
    url = spec["api_url"] + "&" + parse.urlencode({"dataFinal": as_of.strftime("%d/%m/%Y")})
    stamp = dt.datetime.now(dt.timezone.utc).isoformat()
    provenance = {"source_url": url, "retrieved_at_utc": stamp,
                  "timestamp_basis": "UTC immediately before HTTP request",
                  "method": "urllib.request.urlopen directly from official SGS API"}
    try:
        with request.urlopen(url, timeout=timeout) as response:
            raw = response.read(10_000_001)
            if len(raw) > 10_000_000:
                raise ValueError("SGS response exceeds 10 MB")
            provenance["http_status"] = response.status
        parse_series(raw, as_of)
        return spec, raw, provenance
    except (error.URLError, TimeoutError, OSError, ValueError) as exc:
        provenance.update({"status": "error", "error_type": type(exc).__name__, "error": str(exc)[:500]})
        return spec, None, provenance


def identity_checks(config: dict, values: dict[int, dict[str, Decimal]]) -> list[dict]:
    checks = []
    for scope in ("government_central", "consolidated_public_sector"):
        for aggregation in ("monthly", "rolling_12m_percent_gdp"):
            specs = {s["concept"]: s for s in config["series"] if s["scope"] == scope and s["aggregation"] == aggregation}
            if not all(name in specs and specs[name]["code"] in values for name in ("nominal", "primary", "interest")):
                checks.append({"scope": scope, "aggregation": aggregation, "status": "not_evaluated_missing_series"})
                continue
            n, p, j = [values[specs[name]["code"]] for name in ("nominal", "primary", "interest")]
            months = sorted(n.keys() & p.keys() & j.keys())
            unit = specs["nominal"]["unit"]
            tolerance = Decimal(config["identity_tolerances"][unit])
            gaps = [(month, n[month] - p[month] - j[month]) for month in months]
            failed = [{"month": month, "nominal_minus_primary_minus_interest": format(gap, "f")} for month, gap in gaps if abs(gap) > tolerance]
            max_gap = max((abs(gap) for _, gap in gaps), default=None)
            checks.append({"scope": scope, "aggregation": aggregation, "unit": unit,
                           "identity": "nominal_deficit = primary_deficit + interest",
                           "tolerance_absolute": format(tolerance, "f"), "observations_checked": len(months),
                           "first_month": months[0] if months else None, "last_month": months[-1] if months else None,
                           "max_absolute_gap": format(max_gap, "f") if max_gap is not None else None,
                           "failures": failed, "status": "pass" if months and not failed else "fail"})
    return checks


def build_bundle(config: dict, downloads: list[tuple[dict, bytes | None, dict]], output: Path, as_of: dt.date) -> dict:
    """Build outputs from raw HTTP responses; usable for verified reused bytes.

    A reused response must retain its actual URL and original retrieval time in
    provenance. This function never substitutes its current clock for that time.
    """
    if output.exists():
        raise FileExistsError(f"Output directory already exists: {output}. Choose a new snapshot directory.")
    (output / "raw").mkdir(parents=True)
    values, inventory, errors = {}, [], []
    for spec, raw, provenance in downloads:
        if raw is None:
            errors.append({"code": spec["code"], **provenance})
            continue
        if not provenance.get("source_url") or not provenance.get("retrieved_at_utc"):
            raise ValueError(f"Original source URL and retrieval time required for SGS {spec['code']}")
        source_path = output / "raw" / f"{spec['code']}.json"
        source_path.write_bytes(raw)
        parsed = parse_series(raw, as_of)
        values[spec["code"]] = parsed
        first, last = min(parsed), max(parsed)
        gaps = sorted(set(month_range(first, last)) - parsed.keys())
        meta_start = spec.get("metadata_start_month")
        before_first = [month for month in month_range(meta_start, first) if month < first] if meta_start and meta_start < first else []
        inventory.append({"code": spec["code"], "column": spec["column"], "scope": spec["scope"],
                          "concept": spec["concept"], "aggregation": spec["aggregation"], "unit": spec["unit"],
                          "raw_file": f"raw/{spec['code']}.json", "sha256": hashlib.sha256(raw).hexdigest(),
                          "bytes": len(raw), "source_url": provenance["source_url"],
                          "retrieved_at_utc": provenance["retrieved_at_utc"],
                          "timestamp_basis": provenance.get("timestamp_basis"),
                          "method": provenance.get("method"), "http_status": provenance.get("http_status"),
                          "observation_count": len(parsed), "first_month": first, "last_month": last,
                          "metadata_start_month": meta_start, "metadata_months_before_first_observation": before_first,
                          "internal_missing_months": gaps, "catalog_url": spec.get("catalog_url"),
                          "metadata_url": spec["metadata_url"]})
    checks = identity_checks(config, values)
    missing = [s["code"] for s in config["series"] if s["code"] not in values]
    expected_codes = {s["code"] for s in config["series"]}
    supplied_codes = [s["code"] for s, _, _ in downloads]
    if len(supplied_codes) != len(set(supplied_codes)) or set(supplied_codes) != expected_codes:
        raise ValueError("Downloads must contain each configured series exactly once")
    columns = [{"name": s["column"], "source_code": s["code"], "transformation": "none", "unit": s["unit"]} for s in config["series"]]
    aliases = []
    for spec in config["series"]:
        if spec["concept"] in ("primary", "nominal"):
            name = spec["column"].replace("nfsp_primary", "primary_balance").replace("nfsp_nominal", "nominal_balance")
            aliases.append((spec, name))
            columns.append({"name": name, "source_code": spec["code"], "transformation": "minus original NFSP", "unit": spec["unit"], "positive_value_meaning": "surplus"})
    all_months = sorted({month for series in values.values() for month in series})
    grid = month_range(all_months[0], all_months[-1]) if all_months else []
    # A partial bundle retains raw evidence and its manifest, but does not emit
    # an apparently complete monthly panel when a source download is missing.
    if not missing:
        with (output / "bcb_monthly.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=["month"] + [c["name"] for c in columns])
            writer.writeheader()
            for month in grid:
                row = {"month": month}
                for spec in config["series"]:
                    value = values[spec["code"]].get(month)
                    row[spec["column"]] = format(value, "f") if value is not None else ""
                for spec, name in aliases:
                    value = values[spec["code"]].get(month)
                    row[name] = format(-value, "f") if value is not None else ""
                writer.writerow(row)
    failed_identity = any(check["status"] != "pass" for check in checks)
    status = "complete" if not missing and not failed_identity else "incomplete" if missing else "identity_check_failed"
    checks_since_2001 = identity_checks(config, {
        code: {month: value for month, value in series.items() if month >= "2001-01"}
        for code, series in values.items()
    })
    report = {"status": status,
              "acquisition_status": "complete" if not missing else "incomplete",
              "identity_status": "pass" if not failed_identity else "source_discrepancies_present",
              "as_of_date": as_of.isoformat(),
              "bundle_built_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
              "source": "Banco Central do Brasil, SGS",
              "series_count": len(inventory), "series": inventory, "errors": errors,
              "missing_series": missing, "columns": columns, "sign_convention": config["sign_convention"],
              "identity_checks": checks,
              "identity_checks_since_2001": checks_since_2001,
              "panel": {"file": "bcb_monthly.csv" if not missing else None, "rows": len(grid) if not missing else 0,
                        "first_month": grid[0] if grid else None, "last_month": grid[-1] if grid else None,
                        "missing_policy": "blank; no zero fill, interpolation or extrapolation"},
              "forecast_produced": False,
              "vintage_note": "Current revised history obtained at each series retrieval time. This is not a historical real-time-vintage panel."}
    if not missing:
        report["panel"]["sha256"] = hashlib.sha256((output / "bcb_monthly.csv").read_bytes()).hexdigest()
    json_write(output / "manifest.json", report)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "data" / "bcb", help="New snapshot directory; existing directories are never overwritten")
    parser.add_argument("--as-of", type=dt.date.fromisoformat, default=dt.datetime.now(ZoneInfo("America/Sao_Paulo")).date())
    parser.add_argument("--timeout", type=float, default=30)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("--out already exists; use a new dated snapshot directory")
    if not 1 <= args.timeout <= 60:
        parser.error("--timeout must be between 1 and 60 seconds")
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    with ThreadPoolExecutor(max_workers=3) as pool:
        downloads = list(pool.map(lambda spec: fetch_series(spec, args.as_of, args.timeout), config["series"]))
    try:
        report = build_bundle(config, downloads, args.out, args.as_of)
    except (ValueError, OSError) as exc:
        print(f"BCB collection interrupted: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({"status": report["status"], "series_count": report["series_count"],
                      "panel": report["panel"], "identity_checks": report["identity_checks"]}, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "complete" else 1


if __name__ == "__main__":
    raise SystemExit(main())
