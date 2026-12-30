"""Monthly refresh. Install once: pip install openpyxl
Run beside Brasil_Impulso_Fiscal_12m.xlsx: python update_fiscal.py
Optional: python update_fiscal.py --rtn path/to/seriehistorica.xlsx
Manual adjustments (Monthly J:M, AB:AH, AM and Methodology) are never overwritten.
Official data refreshed; exceptional items are classified manually, not extrapolated.
"""
import argparse
import tempfile
import sys
import csv
import io
import json
import math
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from urllib.request import Request, urlopen

from lxml import html
from openpyxl import load_workbook
from openpyxl.workbook.properties import CalcProperties
from openpyxl.utils.datetime import from_excel

FILE = Path(__file__).with_name("Brasil_Impulso_Fiscal_12m.xlsx")
REVIEW = FILE.parents[1] / "refresh"
sys.path.append(str(REVIEW))
import followup
FEEDS = json.loads((REVIEW/"config/followup_urls.json").read_text())
CKAN = "https://www.tesourotransparente.gov.br/ckan/"
DATASET = "ab56485b-9c40-4efb-8563-9ce3e1973c4b"
from rtn_source import discover, download, read_table
ANP = "https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/pg/royalties-uniao/"


def get(url):
    with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=75) as response:
        return response.read()


def bcb(code, sign=1, start=None):
    start = start or datetime.today().year - 1
    url = f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados?formato=json&dataInicial=01/01/{start}"
    return {datetime.strptime(r["data"], "%d/%m/%Y").strftime("%Y-%m"): sign * float(r["valor"])
            for r in json.loads(get(url)) if r.get("valor") not in ("", None)}


def rtn(local=None):
    """Local releases use the same strict table 1.2 parser as scheduled runs."""
    if local:
        return read_table(local)
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "official.xlsx"
        download(path, discover())
        return read_table(path)


def eia_monthly(raw):
    # The signed input is the monthly spot table. Keep blank months missing.
    data={}
    for row in html.fromstring(raw).xpath("//tr"):
        values=[c.text_content().strip() for c in row.xpath("./td")]
        if len(values)!=13 or not re.fullmatch(r"[0-9]{4}",values[0]):
            continue
        for index,amount in enumerate(values[1:],1):
            if not re.fullmatch(r"[0-9]+(?:[.][0-9]+)?",amount):
                continue
            key=f"{values[0]}-{index:02}"
            if key in data or float(amount)<=0:
                raise ValueError("Invalid monthly Brent observation "+key)
            data[key]=float(amount)
    if not data:
        raise ValueError("EIA Brent table unavailable")
    return data


def brent():
    return eia_monthly(get(FEEDS["eia_brent.html"]))


def selected_union_2026(raw):
    # This ANP table is organized by cash month. Do not add carryover a second time.
    values=followup.rows(io.BytesIO(raw))
    if len(values)!=12 or any(not math.isfinite(t[6]) or t[6]<=0 or t[-1]>=.02 for t in values):
        raise ValueError("ANP cash and beneficiary totals do not reconcile")
    return {t[0]:t[6] for t in values}


def royalties(year):
    url = f"{ANP}royalties-uniao-{year}.csv/@@download/file"
    records = csv.DictReader(io.StringIO(get(url).decode("latin-1")), delimiter=";")
    result = defaultdict(float)
    for row in records:
        row = {k.lower().strip(): v for k, v in row.items()}
        if not (row["caixa"] or "").strip():
            continue  # Blank cash date is an unreported transfer, never zero.
        date = from_excel(float(row["caixa"].replace(",", ".")))
        values = [row[c] for c in ("comando da marinha", "mct", "fundo social")]
        if any(not (v or "").strip() for v in values):
            raise ValueError("Missing ANP amount on a reported cash date")
        result[date.strftime("%Y-%m")] += sum(float(v.replace(",", ".")) for v in values) / 1e6
    return result


def fetch_ancillary(cutoff):
    """Fetch sources once; missing publications are explicit, not zeros."""
    series, warnings = {}, []
    year = int(cutoff[:4])
    def attempt(key, action):
        try:
            series[key] = {k: v for k,v in action().items() if k <= cutoff}
            if not series[key]:
                warnings.append(f"{key}: no observations through {cutoff}")
        except Exception as exc:
            warnings.append(f"{key}: unavailable ({exc})")
            series[key] = {}
    for column, code, sign in [("C", 4639, -1), ("D", 4382, 1), ("G", 7415, 1)]:
        attempt(column, lambda n=code,s=sign: bcb(n,s,year-1))
    # Historical oil inputs start in January 2014 in the reviewed workbook.
    attempt("H",lambda: {k:v for k,v in brent().items() if k>="2014-01"})
    if not series["H"] or max(series["H"])<cutoff:
        try:
            raw=get("https://fred.stlouisfed.org/graph/fredgraph.csv?id=MCOILBRENTEU")
            for row in list(csv.reader(io.StringIO(raw.decode())))[1:]:
                if len(row)==2 and "2014-01"<=row[0][:7]<=cutoff and row[1] not in ("", "."):
                    series["H"].setdefault(row[0][:7],float(row[1]))
        except Exception as exc:
            warnings.append(f"Brent backup unavailable ({exc})")
    # The verified annual ANP cash table covers all 2026 distributions,
    # including payments from the preceding production year. Older years stay frozen.
    attempt("I",lambda: selected_union_2026(get(FEEDS["anp_royalties_2026.xlsx"])))
    if year>2026:
        try:
            combined=defaultdict(float)
            for y in (year-1,year):
                for key,value in royalties(y).items():
                    if key[:4]==str(year) and key<=cutoff:
                        combined[key]+=value
            series["I"].update(combined)
        except Exception as exc:
            warnings.append(f"ANP {year} carryover or current cash unavailable ({exc})")
    return series,warnings


def update(path=FILE, local_rtn=None, *, official=None, ancillary=None):
    """Refresh only official source cells. Preserve assumptions, formulas and review inputs."""
    official = official if official is not None else rtn(local_rtn)
    cutoff = max(official)
    ancillary,warnings = ancillary if ancillary is not None else fetch_ancillary(cutoff)
    path=Path(path)
    book=load_workbook(path)
    sheet=book["Monthly"]
    index={sheet.cell(r,2).value.strftime("%Y-%m"):r for r in range(9,sheet.max_row+1)
           if isinstance(sheet.cell(r,2).value,datetime)}
    if cutoff not in index:raise ValueError(f"RTN {cutoff} outside workbook horizon")
    change=0
    def put(col,key,value):
        nonlocal change
        if value is None or key not in index:return
        cell=sheet[f"{col}{index[key]}"]
        original=cell.value
        if isinstance(original,(float,int)) and isinstance(value,(float,int)) and math.isclose(original,value,rel_tol=1e-14,abs_tol=1e-9):return
        if original != value:
            cell.value=value;change+=1
    # RTN historical revisions: consider all published numeric values; no
    # unidentified below-line adjustments or non-recurring classifications.
    for key,row in official.items():
        for col,value in row.items():put(col,key,value)
    # Below-line, GDP and companion series come directly from their own sources.
    # Never use RTN's above-line primary as a substitute for BCB 4639.
    for col,observations in ancillary.items():
        if col not in {"C","D","G","H","I"}:raise ValueError(f"Unexpected source column {col}")
        for key,value in observations.items():
            if key<=cutoff:put(col,key,value)
    coverage={}
    for col,name in [("C","bcb_primary"),("D","bcb_gdp"),("G","bndes"),("H","brent"),("I","royalties")]:
        valid=[k for k,r in index.items() if k<=cutoff and isinstance(sheet[f"{col}{r}"].value,(int,float))]
        coverage[name]=max(valid,default=None)
    if change:
        book.calculation=CalcProperties(calcMode="autoNoTable",fullCalcOnLoad=True,forceFullCalc=True,iterate=True,iterateCount=100,iterateDelta=0.001)
        temp=path.with_name(path.stem+".tmp.xlsx")
        book.save(temp);temp.replace(path)
    print(f"RTN {cutoff}: {change} official source cells changed; classification still subject to review.")
    for warning in warnings:print("REVIEW:",warning)
    return {"changes":change,"source_coverage":coverage,"warnings":warnings}


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--rtn",type=Path,help="Optional local official RTN XLSX")
    parser.add_argument("--file",type=Path,default=FILE)
    args=parser.parse_args()
    update(args.file,args.rtn)
    print("Open/save in Excel to recalculate, or use fiscal_refresh/run.py for headless recalculation and validation.")
