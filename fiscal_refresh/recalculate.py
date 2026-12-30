"""Calculate in a disposable LibreOffice copy, then transfer cached results.

Keep the original Excel workbook's formulas/styles/chart objects/links as
written by the template updater. Do not publish LibreOffice's rewritten layout.
Openpyxl is used for reading cell values and identifying formula cells.
"""
import argparse
import math
import os
import shutil
import subprocess
import tempfile
from datetime import datetime, date, time, timedelta
from pathlib import Path
from zipfile import ZipFile
from lxml import etree
from openpyxl import load_workbook
from openpyxl.utils.datetime import to_excel

NS="http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG="http://schemas.openxmlformats.org/package/2006/relationships"
q=lambda x:f"{{{NS}}}{x}"


def cache_results(path, calculated):
    path=Path(path);calculated=Path(calculated)
    formulas=load_workbook(path,read_only=True,data_only=False)
    values=load_workbook(calculated,read_only=True,data_only=True)
    if formulas.sheetnames!=values.sheetnames:raise ValueError("Recalculation changed sheet names")
    caches={}
    for name in formulas.sheetnames:
        cache={}
        for a,b in zip(formulas[name].iter_rows(),values[name].iter_rows()):
            for original,value in zip(a,b):
                if original.data_type=="f":
                    if value.data_type=="e":
                        raise ValueError(f"Formula error after recalculation: {name}!{original.coordinate}: {value.value}")
                    cache[original.coordinate]=value.value
        caches[name]=cache
    formulas.close()
    epoch=values.epoch
    values.close()
    target=path.with_suffix(".cached.xlsx")
    with ZipFile(path) as zin,ZipFile(target,"w") as out:
        wroot=etree.fromstring(zin.read("xl/workbook.xml"))
        links=etree.fromstring(zin.read("xl/_rels/workbook.xml.rels"))
        targets={x.get("Id"):x.get("Target") for x in links.findall(f"{{{PKG}}}Relationship")}
        sheet_paths={}
        for s in wroot.find(q("sheets")):
            t=targets[s.get(f"{{{REL}}}id")]
            t=t.lstrip("/") if t.startswith("/") else "xl/"+t
            sheet_paths[t]=s.get("name")
        count=0
        for info in zin.infolist():
            raw=zin.read(info.filename)
            if info.filename in sheet_paths:
                name=sheet_paths[info.filename]
                cached=caches[name];root=etree.fromstring(raw)
                seen=set()
                for cell in root.iter(q("c")):
                    if cell.find(q("f")) is None:continue
                    coord=cell.get("r")
                    if coord not in cached:
                        raise ValueError(f"Missing recalculation result for {name}!{coord}")
                    seen.add(coord);value=cached[coord];count+=1
                    for existing in cell.findall(q("v"))+cell.findall(q("is")):cell.remove(existing)
                    v=etree.Element(q("v"))
                    if isinstance(value,bool):
                        cell.set("t","b");v.text="1" if value else "0"
                    elif isinstance(value,(datetime,date,time,timedelta)):
                        cell.set("t","n");v.text=str(to_excel(value,epoch))
                    elif isinstance(value,(float,int)):
                        if not math.isfinite(value):raise ValueError(f"Nonfinite {name}!{coord}")
                        cell.set("t","n");v.text=str(value)
                    else:
                        cell.set("t","str")
                        v.text="" if value is None else str(value)
                    cell.insert(list(cell).index(cell.find(q("f")))+1,v)
                if seen!=set(cached):raise ValueError(f"Formula addresses differ in {name}")
                raw=etree.tostring(root,encoding="UTF-8",xml_declaration=True)
            out.writestr(info,raw)
    target.replace(path)
    print(f"{path.name}: refreshed {count:,} formula caches, preserving workbook structure")


def recalculate(path):
    path=Path(path).resolve()
    office=shutil.which("soffice") or shutil.which("libreoffice")
    if not office:raise RuntimeError("LibreOffice required to recalculate before publication")
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);profile=(d/"profile").as_uri()
        result=subprocess.run([office,f"-env:UserInstallation={profile}","--headless",
                               "--convert-to","xlsx","--outdir",str(d),str(path)],
                              capture_output=True,text=True,timeout=240)
        copy_path=d/path.name
        if result.returncode or not copy_path.exists():
            raise RuntimeError(f"LibreOffice failed ({result.returncode}): {result.stdout} {result.stderr}")
        cache_results(path,copy_path)


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("xlsx",type=Path,nargs="+")
    for x in p.parse_args().xlsx:recalculate(x)
