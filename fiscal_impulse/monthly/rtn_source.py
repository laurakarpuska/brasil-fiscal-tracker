"""Shared, strict RTN table 1.2 extraction for the structural tracker."""
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlparse

from openpyxl import load_workbook

CATALOG="https://www.tesourotransparente.gov.br/ckan/api/3/action/package_show?id=resultado-do-tesouro-nacional"

# Published RTN data columns; manual classification and formula columns are
# deliberately absent. The six-to-eight below-line bridge can lag the RTN.
MAP={"E":"3","AJ":"4.3.19","AK":"4.3.03","AP":"1.4.2","AQ":"1",
     "AR":"1.1","AS":"1.2","AT":"1.3","AU":"1.4","AV":"2","AW":"4","AX":"5",
     "AY":"6","AZ":"7","BA":"8","BB":"1.4.1","BC":"1.4.8","BD":"4.1",
     "BE":"4.2","BF":"4.3","BG":"4.4.1","BH":"4.4.2","BI":"1.1.03",
     "BJ":"4.3.15","BK":"4.3.07","CS":"4.4"}
OPTIONAL={"AY","AZ","BA"}


def get(url):
    with urlopen(Request(url,headers={"User-Agent":"BrazilFiscalTracker/2.0"}),timeout=90) as f:
        return f.read()


def discover(catalog=None):
    cat=json.loads(get(CATALOG)) if catalog is None else catalog
    resources=cat["result"]["resources"]
    candidates=[x for x in resources if "série histórica - mensal" in x.get("name","").casefold()
                and urlparse(x.get("url","")).scheme=="https"
                and urlparse(x.get("url","")).hostname in {"www.tesourotransparente.gov.br","tesourotransparente.gov.br","cdn.tesouro.gov.br"}]
    if not candidates:raise ValueError("No official RTN monthly historical workbook in CKAN")
    return max(candidates,key=lambda x:(x.get("last_modified") or "",x.get("created") or ""))


def download(destination,resource=None):
    resource=resource or discover()
    raw=get(resource["url"])
    if not raw.startswith(b"PK"):raise ValueError("RTN response is not XLSX")
    Path(destination).write_bytes(raw)
    return {"source":resource["url"],"source_modified":resource.get("last_modified"),
            "workbook_sha256":hashlib.sha256(raw).hexdigest()}


def read_table(path):
    w=load_workbook(path,read_only=True,data_only=True)
    rows=list(w["1.2"].values);w.close()
    header=next(r for r in rows if sum(isinstance(x,datetime) for x in r)>12)
    codes={}
    for r in rows:
        if isinstance(r[0],str):
            match=re.match(r"^(\d+(?:\.\d+)*)\.?\s",r[0].strip())
            if match:
                key=match[1]
                if key in codes:raise ValueError(f"Duplicate RTN rubric {key}")
                codes[key]=r
    if set(MAP.values())-codes.keys():
        raise ValueError(f"RTN layout changed; missing rubrics {set(MAP.values())-codes.keys()}")
    def number(code,i):
        x=codes[code][i]
        if isinstance(x,(int,float)) and not isinstance(x,bool):return float(x)
        if x in ("-","–"):return 0.0
        if x is None:return None
        raise ValueError(f"Non-numeric RTN observation {code}, {header[i]}: {x!r}")
    result={};ytd=None
    for i,t in enumerate(header):
        if not isinstance(t,datetime) or t.year<1997:continue
        if number("1",i) is None:continue
        # The gross total also distinguishes unwritten future placeholders.
        if not number("1",i):continue
        m=t.strftime("%Y-%m")
        row={col:number(code,i) for col,code in MAP.items()}
        if t.month==1:ytd=0.
        ytd=ytd+row["BK"] if ytd is not None and row["BK"] is not None else None
        row["F"]=ytd
        if m in result:raise ValueError(f"Duplicate RTN month {m}")
        result[m]=row
    if not result:raise ValueError("Empty RTN historical series")
    last=max(result);r=result[last]
    missing=[k for k,v in r.items() if v is None and k not in OPTIONAL]
    if missing:raise ValueError(f"Incomplete official RTN {last}: {missing}")
    for m,r in result.items():
        def check(keys,delta,label):
            if all(r[k] is not None for k in keys):
                if abs(delta())>0.1:raise ValueError(f"RTN {m} {label} does not reconcile")
        check(("E","AQ","AV"),lambda:r["E"]-r["AQ"]+r["AV"],"net revenue")
        check(("AX","E","AW"),lambda:r["AX"]-r["E"]+r["AW"],"primary")
        check(("AW","BD","BE","BF","CS"),lambda:r["AW"]-sum(r[k] for k in ("BD","BE","BF","CS")),"expense")
        # Early programmed spending did not have a mandatory/discretionary split.
        if m>="2016-01":
            check(("CS","BG","BH"),lambda:r["CS"]-r["BG"]-r["BH"],"programmed spending")
        check(("BA","AX","AY","AZ"),lambda:r["BA"]-sum(r[k] for k in ("AX","AY","AZ")),"below-line bridge")
    return result
