#!/usr/bin/env python3
"""Acquire public fiscal files with bounded downloads, schema inspection and provenance.
No automatic classification or forecast. Python standard library only."""
import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import pathlib
import shutil
import sys
import time
import urllib.request
import urllib.parse
import zipfile
import xml.etree.ElementTree as ET

HOSTS = {"www.tesourotransparente.gov.br", "tesourotransparente.gov.br",
         "thot-arquivos.tesouro.gov.br", "cdn.tesouro.gov.br",
         "portaldatransparencia.gov.br", "dadosabertos-download.cgu.gov.br"}
MAX_BYTES = 256 * 1024**2
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def verify_url(url):
    u = urllib.parse.urlsplit(url)
    if u.scheme != "https" or u.hostname not in HOSTS or u.username or u.password:
        raise ValueError("Redirect or source outside approved official HTTPS hosts")
    return url

class OfficialRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        verify_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def digest(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1024*1024), b""):
            h.update(b)
    return h.hexdigest()

def copy_stream(src, path):
    size = 0
    with path.open("xb") as dst:
        while True:
            block = src.read(1024*1024)
            if not block: break
            size += len(block)
            if size > MAX_BYTES:
                raise ValueError("Download exceeds configured size limit")
            dst.write(block)
    if size == 0: raise ValueError("Empty file")
    return size

def inspect_zip(path, kind):
    with zipfile.ZipFile(path) as z:
        infos = z.infolist()
        if len(infos) > 2000 or sum(x.file_size for x in infos) > 4*1024**3:
            raise ValueError("Unreasonable archive expansion")
        members = [{"name": x.filename, "bytes": x.file_size, "compressed_bytes": x.compress_size}
                   for x in infos]
        if kind == "xlsx":
            if "xl/workbook.xml" not in z.namelist():
                raise ValueError("Not an XLSX workbook")
            root = ET.fromstring(z.read("xl/workbook.xml"))
            sheets = [{"name": x.attrib["name"], "sheet_id": x.attrib.get("sheetId")} for x in root.findall(".//m:sheet", NS)]
            strings = []
            if "xl/sharedStrings.xml" in z.namelist():
                with z.open("xl/sharedStrings.xml") as f:
                    for _, item in ET.iterparse(f, events=("end",)):
                        if item.tag.endswith("}si"):
                            strings.append("".join(x.text or "" for x in item.iter() if x.tag.endswith("}t")))
                            item.clear()
            previews = []
            for name in [x.filename for x in infos if x.filename.startswith("xl/worksheets/sheet") and x.filename.endswith(".xml")]:
                rows = []
                with z.open(name) as f:
                    for _, row in ET.iterparse(f, events=("end",)):
                        if not row.tag.endswith("}row"): continue
                        values = []
                        for cell in row:
                            if not cell.tag.endswith("}c"): continue
                            v = cell.find("m:v", NS)
                            if cell.attrib.get("t") == "s" and v is not None:
                                val = strings[int(v.text)]
                            elif cell.attrib.get("t") == "inlineStr":
                                val = "".join(x.text or "" for x in cell.iter() if x.tag.endswith("}t"))
                            else:
                                val = v.text if v is not None else ""
                            # Inspect header labels, not data values.
                            if cell.attrib.get("t") in ("s", "inlineStr", "str"):
                                values.append({"cell":cell.attrib.get("r"),"text":val[:250]})
                        rows.append({"row": row.attrib.get("r"),"text_cells":values[:120]})
                        if len(rows)>=5: break
                previews.append({"member":name,"first_five_text_rows":rows})
            return {"members":members,"sheets":sheets,"worksheet_schema_preview":previews}
        headers = []
        for x in infos:
            if not x.filename.lower().endswith(".csv"): continue
            with z.open(x) as f:
                # Only header, no taxpayer/payee data.
                raw = f.readline(128*1024)
            if not raw.endswith((b"\n", b"\r")):
                raise ValueError("CSV header exceeds limit or lacks newline")
            try: line = raw.decode("utf-8-sig"); enc = "utf-8-sig"
            except UnicodeDecodeError: line = raw.decode("latin-1"); enc = "latin-1"
            delimiter = ";" if line.count(";") >= line.count(",") else ","
            cols = next(csv.reader(io.StringIO(line), delimiter=delimiter))
            headers.append({"member":x.filename,"encoding_header_only":enc,"delimiter":delimiter,"columns":cols})
        if not headers: raise ValueError("ZIP contains no CSV")
        return {"members":members,"csv_headers":headers}

def acquire(spec, out, local=None):
    result = {"id":spec["id"],"requested_url":spec["url"],"period":spec["period"],
              "catalog":spec["catalog"],"role":spec["role"],"started_at_utc":now()}
    dst = out / (spec["id"] + "." + spec["type"])
    tmp = out / (dst.name + ".part")
    try:
        if local:
            result["transport"] = "user_supplied_local_file"
            with pathlib.Path(local).open("rb") as f: result["bytes"] = copy_stream(f,tmp)
        else:
            verify_url(spec["url"])
            result["transport"] = "direct_official_https"
            req = urllib.request.Request(spec["url"],headers={"User-Agent":"FiscalResearchSourceAcquisition/1.0","Accept":"*/*"})
            opener = urllib.request.build_opener(OfficialRedirect())
            with opener.open(req, timeout=40) as response:
                result["http_status"] = response.status
                result["resolved_url"] = verify_url(response.geturl())
                result["headers"] = {k:response.headers.get(k) for k in ("Content-Type","Content-Length","Last-Modified","ETag")}
                if response.status!=200: raise ValueError("HTTP not 200")
                if "text/html" in (response.headers.get("Content-Type") or "").lower(): raise ValueError("HTML, not a data file")
                result["bytes"] = copy_stream(response,tmp)
                size = response.headers.get("Content-Length")
                if size and int(size) != result["bytes"]: raise ValueError("Content length mismatch")
        result["schema"] = inspect_zip(tmp,spec["type"])
        result["sha256"] = digest(tmp)
        tmp.replace(dst)
        result["file"] = dst.name
        result["status"] = "downloaded_schema_inspected_not_reconciled"
    except Exception as e:
        if tmp.exists(): tmp.unlink()
        result["status"] = "failed"
        result["error_type"] = type(e).__name__
        result["error"] = str(e)[:1000]
    result["finished_at_utc"]=now()
    return result

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--config",required=True,type=pathlib.Path)
    ap.add_argument("--out",required=True,type=pathlib.Path)
    ap.add_argument("--only",action="append",default=[])
    ap.add_argument("--local",action="append",default=[],help="SOURCE_ID=/path/to/original; no network for this source")
    a=ap.parse_args()
    config=json.loads(a.config.read_text())
    local=dict(x.split("=",1) for x in a.local)
    ids={s["id"] for s in config["sources"]}
    if not set(a.only+list(local))<=ids: raise ValueError("Unknown source id")
    a.out.mkdir(parents=True,exist_ok=False)
    results=[]
    selected=[s for s in config["sources"] if not a.only or s["id"] in a.only]
    for i,s in enumerate(selected):
        if i and not local.get(s["id"]): time.sleep(3)
        result=acquire(s,a.out,local.get(s["id"]))
        results.append(result)
        print(json.dumps({k:v for k,v in result.items() if k!="schema"},ensure_ascii=False),flush=True)
    manifest={"created_utc":now(),"config_sha256":digest(a.config),"source_results":results,
              "status":"acquisition_only_no_fiscal_estimate"}
    (a.out/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
    print("SUMMARY",json.dumps([{k:r.get(k) for k in ("id","status","bytes","sha256","error")} for r in results]),flush=True)
    # Explicitly fail if no source succeeded or if any required source failed.
    return int(not any(r["status"].startswith("downloaded") for r in results) or
               any(s["required"] and r["status"]=="failed" for s,r in zip(selected,results)))

if __name__=="__main__":
    sys.exit(main())
