#!/usr/bin/env python3
"""Acquire annual historical CGU revenue files with bounded streaming and exact daily inventory."""
import pathlib,urllib.request,hashlib,json,zipfile,tempfile,sys
from inventory_cgu_revenue import run
root=pathlib.Path(sys.argv[1]);root.mkdir(parents=True,exist_ok=True)
results=[]
for year in range(2022,2026):
 url=f"https://dadosabertos-download.cgu.gov.br/PortalDaTransparencia/saida/receitas/{year}_Receitas.zip"
 try:
  with tempfile.TemporaryDirectory() as td:
   p=pathlib.Path(td)/"source.zip";sha=hashlib.sha256();n=0
   with urllib.request.urlopen(url,timeout=90) as response,p.open("wb") as f:
    if not response.geturl().startswith("https://dadosabertos-download.cgu.gov.br/"):raise ValueError("Unexpected redirect")
    while chunk:=response.read(1024*1024):
     n+=len(chunk)
     if n>100*1024*1024:raise ValueError("Size limit")
     sha.update(chunk);f.write(chunk)
   with zipfile.ZipFile(p) as z:
    if sum(x.file_size for x in z.infolist())>1024**3:raise ValueError("Expanded size limit")
   out=root/str(year);run(p,out)
   results.append(dict(year=year,status="ok",url=url,bytes=n,sha256=sha.hexdigest()))
 except Exception as e:results.append(dict(year=year,status="failed",url=url,error=str(e)))
(root/"manifest.json").write_text(json.dumps(results,indent=2))
print(json.dumps(results))
