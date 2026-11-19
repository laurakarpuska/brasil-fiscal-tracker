#!/usr/bin/env python3
"""Download and extract the official monthly RTN long-history XLSX.

Usage:
  pip install requests openpyxl
  python governo_central/update_rtn.py
  python governo_central/update_rtn.py --input /path/to/official.xlsx

Creates a LONG, source-faithful monthly dataset; no guessed category mapping.
This is an above-the-line central-government series, not BCB NFSP.
"""
import argparse
import csv
import datetime as dt
import hashlib
import json
import pathlib
import re
import unicodedata
from urllib.parse import urljoin

import requests
from openpyxl import load_workbook

DATASET = "https://www.tesourotransparente.gov.br/ckan/dataset/resultado-do-tesouro-nacional"
CKAN = "https://www.tesourotransparente.gov.br/ckan/api/3/action/package_show"
OUT = pathlib.Path(__file__).resolve().parent / "data"
DATE_RE = re.compile(r"^(?:jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez)[a-z. /-]*\\d{2,4}$", re.I)
MONTHS = {"jan":1,"fev":2,"mar":3,"abr":4,"mai":5,"jun":6,
          "jul":7,"ago":8,"set":9,"out":10,"nov":11,"dez":12}


def normalize(value):
    s = unicodedata.normalize("NFKD", str(value or "")).encode("ascii", "ignore").decode()
    return re.sub(r"\\s+", " ", s).strip().lower()


def month(value):
    if isinstance(value, (dt.date, dt.datetime)):
        return f"{value.year:04d}-{value.month:02d}"
    if isinstance(value, (int, float)):
        # Excel serials are handled by openpyxl when the cell has a date format.
        return None
    s = normalize(value)
    m = re.search(r"(19\\d{2}|20\\d{2})[-/]([01]?\\d)", s)
    if m and 1 <= int(m.group(2)) <= 12:
        return f"{int(m.group(1)):04d}-{int(m.group(2)):02d}"
    m = re.search(r"([01]?\\d)[-/](19\\d{2}|20\\d{2})", s)
    if m and 1 <= int(m.group(1)) <= 12:
        return f"{int(m.group(2)):04d}-{int(m.group(1)):02d}"
    m = re.search(r"(jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez)[a-z]*[ ./-]*(\\d{2,4})", s)
    if m:
        year = int(m.group(2))
        if year < 100: year += 2000 if year < 80 else 1900
        return f"{year:04d}-{MONTHS[m.group(1)] :02d}"
    return None


def get_official_resource():
    r = requests.get(CKAN, params={"id":"resultado-do-tesouro-nacional"}, timeout=60)
    r.raise_for_status()
    payload = r.json()
    if not payload.get("success"):
        raise RuntimeError("CKAN package_show returned success=false")
    resources = payload["result"]["resources"]
    candidates = [x for x in resources if x.get("format","").upper()=="XLSX"
                  and "dicion" not in normalize(x.get("name"))]
    if not candidates:
        raise RuntimeError("No RTN XLSX resource found; inspect official dataset")
    # Prefer named historical workbook, not methodology/dictionary.
    candidates.sort(key=lambda x:("serie" in normalize(x.get("name")),
                                  x.get("last_modified") or x.get("created") or ""),reverse=True)
    return candidates[0]["url"], candidates[0]


def download(url):
    if not url.lower().startswith("https://"):
        raise ValueError("Only HTTPS sources accepted")
    r = requests.get(url, timeout=180)
    r.raise_for_status()
    if r.content[:2] != b"PK":
        raise ValueError("Download is not an XLSX ZIP file")
    return r.content


def extract(path, output):
    book = load_workbook(path, read_only=True, data_only=True)
    records=[]
    inventory=[]
    for ws in book.worksheets:
        # Original workbook contains nominal and IPCA-adjusted variants;
        # preserve each worksheet separately, never silently combine.
        rows=ws.iter_rows(values_only=True)
        preview=[]
        for _ in range(15):
            try: preview.append(next(rows))
            except StopIteration: break
        best=None
        for k, row in enumerate(preview):
            columns=[(i,month(v)) for i,v in enumerate(row)]
            columns=[(i,m) for i,m in columns if m and "1997-01" <= m <= "2100-12"]
            if len(columns)>=6 and (best is None or len(columns)>len(best[1])):
                best=(k,columns)
        if best is None:
            inventory.append({"sheet":ws.title,"status":"skipped_no_month_header"})
            continue
        header,columns=best
        n=0
        for row in preview[header+1:]:
            n+=parse_row(row,ws.title,columns,records)
        for row in rows:
            n+=parse_row(row,ws.title,columns,records)
        inventory.append({"sheet":ws.title,"status":"extracted","monthly_values":n,
                          "first_month":min(m for _,m in columns),"last_month":max(m for _,m in columns)})
    if not records:
        raise RuntimeError("No monthly data extracted. Inspect workbook layout before changing parser.")
    output.mkdir(parents=True,exist_ok=True)
    with (output/"rtn_monthly_long.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=["month","sheet","row_code","row_label",
                                      "value_brl_million","source_row"])
        w.writeheader()
        w.writerows(records)
    return inventory,len(records)


def parse_row(row,sheet,columns,records):
    if not row: return 0
    first=columns[0][0]
    descriptor=[str(x).strip() if x is not None else "" for x in row[:first]]
    if not any(descriptor): return 0
    code=descriptor[0] if len(descriptor)>1 else ""
    label=" | ".join(x for x in descriptor[1:] if x) if len(descriptor)>1 else descriptor[0]
    if not label: return 0
    n=0
    for idx,mon in columns:
        if idx>=len(row):continue
        val=row[idx]
        if isinstance(val,bool) or not isinstance(val,(int,float)):continue
        records.append({"month":mon,"sheet":sheet,"row_code":code,"row_label":label,
                        "value_brl_million":val,"source_row":""})
        n+=1
    return n


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",type=pathlib.Path,help="Use a previously downloaded official RTN XLSX")
    p.add_argument("--out",type=pathlib.Path,default=OUT)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    if args.input:
        source=args.input
        url=None
        meta={"local_input":str(source)}
    else:
        url,meta=get_official_resource()
        data=download(url)
        source=args.out/"rtn_source_latest.xlsx"
        source.write_bytes(data)
    inv,count=extract(source,args.out)
    manifest={"source_dataset":DATASET,"resource_url":url,
              "resource_metadata":meta,"retrieved_utc":dt.datetime.now(dt.timezone.utc).isoformat(),
              "sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
              "source_file":str(source),"extracted_records":count,
              "sheets":inv,
              "warning":"Long raw RTN series only. Rubric harmonization, %GDP and forecast not yet implemented."}
    (args.out/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"RTN: {count} observations extracted. See {args.out}/rtn_monthly_long.csv")


if __name__=="__main__":
    main()
