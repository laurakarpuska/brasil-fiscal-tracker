"""Monthly refresh. Install once: pip install openpyxl
Run beside Brasil_Impulso_Fiscal_12m.xlsx: python update_fiscal.py
Optional: python update_fiscal.py --rtn path/to/seriehistorica.xlsx
Manual adjustments (Monthly J:M, AB:AH, AM and Methodology) are never overwritten.
Official data refreshed; exceptional items are classified manually, not extrapolated.
"""
import argparse
import csv
import io
import json
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from urllib.request import Request, urlopen

from openpyxl import load_workbook
from openpyxl.workbook.properties import CalcProperties
from openpyxl.utils.datetime import from_excel

FILE = Path(__file__).with_name("Brasil_Impulso_Fiscal_12m.xlsx")
CKAN = "https://www.tesourotransparente.gov.br/ckan/"
DATASET = "ab56485b-9c40-4efb-8563-9ce3e1973c4b"
RTN_RESOURCE = "527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6"
ANP = "https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/pg/royalties-uniao/"


def get(url):
    with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=75) as response:
        return response.read()


def bcb(code, sign=1):
    start = datetime.today().year - 1
    url = f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados?formato=json&dataInicial=01/01/{start}"
    return {datetime.strptime(r["data"], "%d/%m/%Y").strftime("%Y-%m"): sign * float(r["valor"])
            for r in json.loads(get(url)) if r.get("valor") not in ("", None)}


def rtn(local=None):
    if local:
        content = Path(local).read_bytes()
    else:
        try:
            resource = json.loads(get(f"{CKAN}api/3/action/resource_show?id={RTN_RESOURCE}"))["result"]
            content = get(resource["url"])
        except Exception:
            resources = json.loads(get(f"{CKAN}api/3/action/package_show?id={DATASET}"))["result"]["resources"]
            resource = next(r for r in resources if r["id"] == RTN_RESOURCE)
            content = get(resource["url"])
    book = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
    rows = list(book["1.1"].values)
    dates = rows[4]
    revenue = next(r for r in rows if re.match(r"^3\.\s*RECEITA LÍQUIDA", str(r[0]), re.I))
    extra = next(r for r in rows if re.match(r"^4\.3\.0?7\s+Créditos Extraordinários", str(r[0]), re.I))
    detail_rows = {
        "dividends": next(r for r in rows if re.match(r"^1\.4\.2\s+Dividendos", str(r[0]), re.I)),
        "campaign": next(r for r in rows if re.match(r"^4\.3\.19\s+Financiamento", str(r[0]), re.I)),
        "support": next(r for r in rows if re.match(r"^4\.3\.03\s+Apoio", str(r[0]), re.I))
    }
    details = {name: {date.strftime("%Y-%m"): value
                       for date, value in zip(dates[1:], row[1:])
                       if isinstance(date, datetime) and isinstance(value, (int, float))}
               for name, row in detail_rows.items()}
    net, ytd = {}, {}
    total = None
    for date, rev, expense in zip(dates[1:], revenue[1:], extra[1:]):
        if not isinstance(date, datetime):
            continue
        key = date.strftime("%Y-%m")
        if isinstance(rev, (int, float)):
            net[key] = rev
        if date.month == 1:
            total = 0
        total = total + expense if total is not None and isinstance(expense, (int, float)) else None
        if total is not None:
            ytd[key] = total
    book.close()
    return net, ytd, details


def brent():
    url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=MCOILBRENTEU"
    return {r[0][:7]: float(r[1]) for r in list(csv.reader(io.StringIO(get(url).decode())))[1:]
            if len(r) == 2 and r[1] not in ("", ".")}


def royalties(year):
    url = f"{ANP}royalties-uniao-{year}.csv/@@download/file"
    records = csv.DictReader(io.StringIO(get(url).decode("latin-1")), delimiter=";")
    result = defaultdict(float)
    for row in records:
        row = {k.lower().strip(): v for k, v in row.items()}
        date = from_excel(float(row["caixa"].replace(",", ".")))
        values = [row[c] for c in ("comando da marinha", "mct", "fundo social")]
        if all(v not in ("", None) for v in values):
            result[date.strftime("%Y-%m")] += sum(float(v.replace(",", ".")) for v in values) / 1e6
    return result


def update(path=FILE, local_rtn=None):
    book = load_workbook(path)
    sheet = book["Monthly"]
    index = {sheet.cell(r, 2).value.strftime("%Y-%m"): r for r in range(9, sheet.max_row + 1)
             if isinstance(sheet.cell(r, 2).value, datetime)}
    # Legacy updater; use ../refresh for source vintages, coverage gates and conditional output.
    # Refresh only the latest 24 months, and only published numeric observations.
    current = max(k for k, r in index.items() if isinstance(sheet.cell(r, 3).value, (int, float)))
    cutoff = f"{int(current[:4])-1}-01"
    changes = 0
    failures = []

    def put(column, series):
        nonlocal changes
        if not series:
            raise ValueError("No observations returned")
        count = 0
        for key, value in series.items():
            if key >= cutoff and key in index:
                cell = sheet.cell(index[key], column)
                if cell.value != value:
                    cell.value = value
                    changes += 1
                    count += 1
        print(f"Column {column}: latest {max(series)}, {count} changes")

    def attempt(name, action):
        try:
            action()
        except Exception as exc:
            failures.append(f"{name}: {exc}")
            print(f"{name}: unavailable ({exc}); no workbook will be saved.")

    for column, code, sign in [(3, 4639, -1), (4, 4382, 1), (7, 7415, 1)]:
        attempt(f"BCB {code}", lambda c=column, n=code, s=sign: put(c, bcb(n, s)))
    def refresh_rtn():
        net, extra, details = rtn(local_rtn)
        put(5, net)
        put(6, extra)
        for column, name in [(36, "campaign"), (37, "support"), (42, "dividends")]:
            put(column, details[name])
    attempt("RTN", refresh_rtn)
    attempt("Brent", lambda: put(8, brent()))
    oil = {}
    for year in range(int(cutoff[:4])-1, datetime.today().year + 1):
        attempt(f"ANP {year}", lambda y=year: oil.update({y: royalties(y)}))
    # Cash month may occur in the following year. Combine adjacent files only
    # when both downloaded; otherwise keep the previously entered value.
    combined = defaultdict(float)
    for year, series in oil.items():
        for key, amount in series.items():
            cash_year = int(key[:4])
            if cash_year in oil and cash_year-1 in oil:
                combined[key] += amount
    if combined:
        put(9, combined)

    if failures:
        raise RuntimeError('Refresh blocked; original workbook unchanged: ' + '; '.join(failures))
    if changes:
        book.calculation = CalcProperties(calcMode="auto", fullCalcOnLoad=True, forceFullCalc=True)
        temp = path.with_name(path.stem + ".tmp.xlsx")
        book.save(temp)
        temp.replace(path)
    print(f"{changes} cells changed. Open Excel to recalculate. Review Monthly J:M, AB:AH and AM for new exceptional items; Methodology records the assumptions. Blank inputs mean the full measure remains pending.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--rtn", help="Optional local official RTN XLSX if the download is unavailable")
    parser.add_argument("--file", type=Path, default=FILE, help="Optional workbook path")
    args = parser.parse_args()
    update(args.file, args.rtn)
