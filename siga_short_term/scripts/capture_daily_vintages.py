#!/usr/bin/env python3
"""Capture actual CGU vintages, deduplicating identical source bytes."""
import datetime as dt, json, pathlib, tempfile, shutil, sys, os
from zoneinfo import ZoneInfo
from acquire_fiscal_sources import acquire, digest
root=pathlib.Path(__file__).resolve().parents[1]/"data"/"daily_vintages"
def main():
    now=dt.datetime.now(dt.timezone.utc)
    local=now.astimezone(ZoneInfo("America/Sao_Paulo"))
    day=local.date()
    prev=day.replace(day=1)-dt.timedelta(days=1)
    stamp=now.strftime("%Y%m%dT%H%M%S%fZ")
    run=os.environ.get("GITHUB_RUN_ID","local")+"-"+os.environ.get("GITHUB_RUN_ATTEMPT","1")
    dest=root/"observations"/day.isoformat()/(stamp+"-"+run)
    dest.mkdir(parents=True,exist_ok=False)
    specs=[]
    for m in sorted({day.strftime("%Y%m"),prev.strftime("%Y%m")}):
        specs.append(dict(id="expense_"+m,type="zip",period=m[:4]+"-"+m[4:],url="https://dadosabertos-download.cgu.gov.br/PortalDaTransparencia/saida/despesas-execucao/"+m+"_Despesas.zip",catalog="https://portaldatransparencia.gov.br/download-de-dados/despesas-execucao",role="Monthly execution snapshot"))
    for y in sorted({day.year,prev.year}):
        specs.append(dict(id="revenue_"+str(y),type="zip",period=str(y),url="https://dadosabertos-download.cgu.gov.br/PortalDaTransparencia/saida/receitas/"+str(y)+"_Receitas.zip",catalog="https://portaldatransparencia.gov.br/download-de-dados/receitas",role="Annual revenue snapshot"))
    results=[]
    with tempfile.TemporaryDirectory() as tmp:
        tmp=pathlib.Path(tmp)
        for spec in specs:
            res=acquire(spec,tmp)
            if res["status"].startswith("downloaded"):
                src=tmp/res["file"]
                if src.stat().st_size>=95*1024**2:
                    res["status"]="failed_archive_size_limit"
                else:
                    blob=root/"objects"/res["sha256"][:2]/(res["sha256"]+".zip")
                    blob.parent.mkdir(parents=True,exist_ok=True)
                    if blob.exists():
                        if digest(blob)!=res["sha256"]: raise RuntimeError("Existing object corrupt")
                    else: shutil.copyfile(src,blob)
                    res["object"]=str(blob.relative_to(root))
            results.append(res)
            print(spec["id"],res["status"],res.get("sha256"),flush=True)
    manifest={"observed_at_utc":now.isoformat(),"local_date":day.isoformat(),"run":run,"status":"acquisition_only_no_forecast","source_results":results}
    (dest/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
    return int(any(not x.get("object") for x in results))
if __name__=="__main__":sys.exit(main())
