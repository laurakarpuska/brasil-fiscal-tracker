#!/usr/bin/env python3
"""Build exact signed revenue inventory from archived CGU ZIP; no assumed tax mapping."""
import argparse,csv,io,zipfile,json,pathlib,hashlib,datetime as dt
from collections import defaultdict
from decimal import Decimal
def run(src,out):
    out.mkdir(parents=True,exist_ok=False)
    totals=defaultdict(int); inventory=defaultdict(lambda:[0,0,0]); n=0; total=0
    with zipfile.ZipFile(src) as z:
        members=[x for x in z.namelist() if x.lower().endswith(".csv")]
        if len(members)!=1: raise ValueError("Expected one CSV")
        with io.TextIOWrapper(z.open(members[0]),encoding="latin-1",newline="") as f:
            for row in csv.DictReader(f,delimiter=";"):
                date=dt.datetime.strptime(row["DATA LANÇAMENTO"],"%d/%m/%Y").date().isoformat()
                key=tuple(row[k] for k in ("CATEGORIA ECONÔMICA","ORIGEM RECEITA","ESPÉCIE RECEITA","DETALHAMENTO"))
                value=Decimal(row["VALOR REALIZADO"].replace(",","."))
                if value*100!=int(value*100): raise ValueError("Fractional cent")
                cents=int(value*100); totals[(date,*key)]+=cents
                v=inventory[key];v[0]+=cents;v[1]+=abs(cents);v[2]+=1
                n+=1;total+=cents
    assert sum(totals.values())==sum(v[0] for v in inventory.values())==total
    fields=["category","origin","species","detail"]
    for name,header,rows in [("daily.csv",["date",*fields,"signed_cents"],[(*k,v) for k,v in sorted(totals.items())]),("inventory.csv",[*fields,"signed_cents","absolute_cents","rows"],[(*k,*v) for k,v in sorted(inventory.items())])]:
        with (out/name).open("x",encoding="utf-8",newline="") as f:
            w=csv.writer(f);w.writerow(header);w.writerows(rows)
    result={"status":"inventory_only_not_primary_classification","source_sha256":hashlib.sha256(src.read_bytes()).hexdigest(),"rows":n,"keys":len(inventory),"daily_keys":len(totals),"signed_cents":total,"last_launch":max(k[0] for k in totals)}
    (out/"summary.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("source",type=pathlib.Path);p.add_argument("output",type=pathlib.Path);a=p.parse_args();run(a.source,a.output)
