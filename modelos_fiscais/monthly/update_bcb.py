#!/usr/bin/env python3
"""Fetch BCB SGS monthly fiscal observations into a dated, auditable CSV.

No assumptions or forecast files are modified. Network required.
Usage: python modelos_fiscais/monthly/update_bcb.py --start 2024-01-01
"""
import argparse
import csv
import datetime as dt
import json
import pathlib
import urllib.parse
import urllib.request

# Only identified series are enabled. Do not silently infer NFSP components
# or gross-debt financing flows from the ratio series.
SERIES = {
    "dbgg_pct_gdp": {"sgs": 13762, "unit": "percent_gdp"},
    "dlsp_pct_gdp": {"sgs": 4513, "unit": "percent_gdp"},
    "dbgg_stock_brl_mn": {"sgs": 13761, "unit": "brl_million"},
}
BASE = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{}/dados"


def fetch(code, start, end):
    params = urllib.parse.urlencode({
        "formato": "json",
        "dataInicial": start.strftime("%d/%m/%Y"),
        "dataFinal": end.strftime("%d/%m/%Y"),
    })
    req = urllib.request.Request(BASE.format(code) + "?" + params,
                                 headers={"User-Agent": "BrazilFiscalTracker/1.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        rows = json.load(response)
    if not isinstance(rows, list):
        raise ValueError(f"SGS {code}: unexpected API response")
    out = {}
    for row in rows:
        day = dt.datetime.strptime(row["data"], "%d/%m/%Y").date()
        month = day.strftime("%Y-%m")
        value = float(row["valor"].replace(",", "."))
        if month in out:
            raise ValueError(f"SGS {code}: duplicate month {month}")
        out[month] = value
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", default="2024-01-01")
    parser.add_argument("--end", default=dt.date.today().isoformat())
    parser.add_argument("--out", default="modelos_fiscais/monthly/data/bcb_monthly.csv")
    args = parser.parse_args()
    start, end = dt.date.fromisoformat(args.start), dt.date.fromisoformat(args.end)
    if start > end:
        parser.error("--start must not be after --end")
    fetched = {name: fetch(info["sgs"], start, end) for name, info in SERIES.items()}
    months = sorted(set().union(*(set(series) for series in fetched.values())))
    target = pathlib.Path(args.out)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["month", *SERIES, "dbgg_stock_brl_bn", "retrieved_utc"])
        stamp = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        for month in months:
            row = [fetched[name].get(month) for name in SERIES]
            stock_mn = fetched["dbgg_stock_brl_mn"].get(month)
            writer.writerow([month, *["" if x is None else x for x in row],
                             "" if stock_mn is None else stock_mn / 1000, stamp])
    print(f"Wrote {len(months)} months to {target}. Missing observations remain blank.")
    print("NOTE: primary, NFSP interest, nominal, DLSP stock and stock-flow bridge not yet mapped.")


if __name__ == "__main__":
    main()
