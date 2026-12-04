#!/usr/bin/env python3
"""Refresh the archived BCB SGS series used by the parafiscal credit monitor."""
from __future__ import annotations
import csv
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "fiscal_impulse/data"
SERIES = {"20604": "bcb_sgs_20604_stock.csv", "20694": "bcb_sgs_20694_concessions.csv"}


def main() -> None:
    for code, filename in SERIES.items():
        url = f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados?formato=json"
        req = urllib.request.Request(url, headers={"User-Agent": "Brazil Fiscal Impulse Tracker"})
        with urllib.request.urlopen(req, timeout=60) as response:
            payload = json.load(response)
        if not isinstance(payload, list) or not payload:
            raise ValueError(f"BCB SGS {code} returned no observations")
        rows, seen = [], set()
        for item in payload:
            day, month, year = item["data"].split("/")
            key = f"{year}-{month}-{day}"
            if key in seen:
                raise ValueError(f"Duplicate date {key} in BCB SGS {code}")
            seen.add(key)
            rows.append((key, float(item["valor"])))
        rows.sort()
        target = DATA / filename
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(".csv.tmp")
        with tmp.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["date", "value_brl_mn"])
            w.writerows(rows)
        tmp.replace(target)
        print(f"BCB SGS {code}: {len(rows)} observations, {rows[0][0]} to {rows[-1][0]}")


if __name__ == "__main__":
    main()

