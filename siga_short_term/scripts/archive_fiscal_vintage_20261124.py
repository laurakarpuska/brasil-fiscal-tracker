#!/usr/bin/env python3
"""Freeze one previously acquired vintage and build fiscal source diagnostics.
Uses only Python stdlib. No source download and no forecast."""
import argparse,csv,datetime as dt,hashlib,io,json,pathlib,re,shutil,zipfile
from collections import defaultdict,Counter
from decimal import Decimal as D
from xml.etree import ElementTree as ET
NS={"m":"http://schemas.openxmlformats.org/spreadsheetml/2006/main","r":"http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
EXPECTED={
"cgu_expense_2026_10.zip":"3b76a04403cd3b9b9a28537862f634657b7ef4d459151ec099e06db6aae7e9a0",
"cgu_expense_2026_11.zip":"9c96a4bc3264e96c6c7fd0b3f457c6a2f67299e34bca39d83bb3e72f7eb9d772",
"cgu_revenue_2026.zip":"51a77095ed83bd2eb3592ecdccccf5d4bac1f75983c0a6a0e4ceeffe601417be",
"stn_rtn_2026_09.xlsx":"8eb4abf01278d083b17d3bd4d381173416bd11965394d22afdd63294207aaab4"}
def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1048576),b""):h.update(b)
    return h.hexdigest()
def write_csv(p,header,rows):
    with p.open("x",encoding="utf-8",newline="") as f:
        w=csv.writer(f);w.writerow(header);w.writerows(rows)
def money(s):
    if not re.fullmatch(r"-?\d+(?:,\d{1,2})?",s):raise ValueError("Invalid BRL value "+repr(s))
    return D(s.replace(",","."))
def expense(p,out):
    group=defaultdict(lambda:[D(0),D(0),0]);months=Counter();rows=0
    with zipfile.ZipFile(p) as z:
        members=[n for n in z.namelist() if n.lower().endswith(".csv")]
        assert len(members)==1
        with io.TextIOWrapper(z.open(members[0]),encoding="latin-1") as f:
            for row in csv.DictReader(f,delimiter=";"):
                rows+=1;m=row["Ano e mês do lançamento"];months[m]+=1
                g=group[(m,row["Código Grupo de Despesa"])]
                g[0]+=money(row["Valor Pago (R$)"]);g[1]+=money(row["Valor Restos a Pagar Pagos (R$)"]);g[2]+=1
    write_csv(out,["month","gnd","paid_brl","rap_paid_brl","paid_plus_rap_brl","source_rows"],[(m,g,a,b,a+b,n) for (m,g),(a,b,n) in sorted(group.items())])
    return {"rows":rows,"months":dict(months),"gnd_groups":len(group),"limitations":"No EOF, original RAP year, source or sphere fields; GND alone is not a primary classifier."}
def revenue(p,out):
    group=defaultdict(lambda:[D(0),0]);dates=[];years=Counter();negative=0
    with zipfile.ZipFile(p) as z:
        members=[n for n in z.namelist() if n.lower().endswith(".csv")]
        assert len(members)==1
        with io.TextIOWrapper(z.open(members[0]),encoding="latin-1") as f:
            for row in csv.DictReader(f,delimiter=";"):
                day=dt.datetime.strptime(row["DATA LANÇAMENTO"],"%d/%m/%Y").date();dates.append(day)
                years[row["ANO EXERCÍCIO"]]+=1;v=money(row["VALOR REALIZADO"]);negative+=v<0
                key=(day.isoformat(),row["CATEGORIA ECONÔMICA"],row["ORIGEM RECEITA"],row["ESPÉCIE RECEITA"])
                group[key][0]+=v;group[key][1]+=1
    write_csv(out,["launch_date","economic_category","origin","species","realized_brl","source_rows"],[(*k,*v) for k,v in sorted(group.items())])
    return {"rows":len(dates),"first_launch":min(dates).isoformat(),"last_launch":max(dates).isoformat(),"exercise":dict(years),"negative_realized_rows":negative,"limitations":"DATA LANÇAMENTO not yet verified as effective cash date; realized revenue includes financing and intra-budget flows. No EOF/primary indicator; no gross/deductions decomposition."}
def extract_rtn(p,out):
    with zipfile.ZipFile(p) as z:
        book=ET.fromstring(z.read("xl/workbook.xml"))
        rel=ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        links={x.attrib["Id"]:x.attrib["Target"] for x in rel}
        sheet=next(x for x in book.findall(".//m:sheet",NS) if x.attrib["name"]=="1.2")
        target=links[sheet.attrib["{"+NS["r"]+"}id"]]
        target=target.lstrip("/") if target.startswith("/") else "xl/"+target
        ss=ET.fromstring(z.read("xl/sharedStrings.xml"))
        strings=["".join(t.text or "" for t in item.findall(".//m:t",NS)) for item in ss]
        root=ET.fromstring(z.read(target))
        cells={c.attrib["r"]:(strings[int(v.text)] if c.attrib.get("t")=="s" else v.text) for c in root.findall(".//m:c",NS) if (v:=c.find("m:v",NS)) is not None}
    cols=[re.sub("5$","",k) for k in cells if re.fullmatch("[A-Z]+5",k) and k!="A5"]
    groups={"r_irpj":[17],"r_irpf":[16],"r_irrf":[18],"r_csll":[26],"r_pis_cofins":[24,25],"r_ipi":[9],"r_iof":[23],"r_trade":[8],"r_rfb_other":[27,28,29,30],"r_rgps":[31],"r_royalties":[47],"r_dividends":[36],"r_concessions":[35],"r_non_rfb_other":[46,48,49,50,51]}
    # Check row labels on each edition; never blindly reuse the row numbers for another edition.
    expected={6:"1. RECEITA TOTAL",7:"1.1",8:"1.1.01",9:"1.1.02",16:"1.1.03.1",17:"1.1.03.2",18:"1.1.03.3",23:"1.1.04",24:"1.1.05",25:"1.1.06",26:"1.1.07",27:"1.1.08",28:"1.1.09",29:"1.1.10",30:"1.2",31:"1.3",34:"1.4",35:"1.4.1",36:"1.4.2",46:"1.4.3",47:"1.4.4",48:"1.4.5",49:"1.4.6",50:"1.4.7",51:"1.4.8"}
    for i,prefix in expected.items():
        assert cells["A"+str(i)].startswith(prefix),(i,cells["A"+str(i)])
    months=[];rows=[];max_error=D(0)
    for col in cols:
        day=dt.date(1899,12,30)+dt.timedelta(days=int(D(cells[col+"5"])));month=day.strftime("%Y-%m")
        months.append(month)
        val=lambda i:D(cells[col+str(i)])
        vals={k:sum((val(i) for i in v),D(0)) for k,v in groups.items()}
        rfb=sum(list(vals.values())[:9],D(0));non=sum(list(vals.values())[10:],D(0))
        total=sum(vals.values(),D(0))
        errors=[rfb-val(7)-val(30),non-val(34),total-val(6)]
        max_error=max(max_error,*map(abs,errors))
        if any(abs(e)>D("0.000001") for e in errors):raise ValueError("RTN hierarchy mismatch "+month)
        rows.append([month,*vals.values(),val(6)])
    assert len(months)==357 and months[0]=="1997-01" and months[-1]=="2026-09"
    assert all((int(b[:4])*12+int(b[5:]))-(int(a[:4])*12+int(a[5:]))==1 for a,b in zip(months,months[1:]))
    write_csv(out,["month",*groups,"revenue_total_rtn_brl_mn"],rows)
    return {"months":len(months),"first":months[0],"last":months[-1],"rubrics":len(groups),"identities":len(months)*3,"max_error_brl_mn":str(max_error),"source_sheet":"1.2","group_rows":groups,"labels":{str(i):cells["A"+str(i)] for i in expected},"limitations":"r_trade is separately reported import tax; any export taxes embedded in other RFB remain there; r_rfb_other includes signed incentives. No allocation of aggregates by assumed shares."}
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--input",type=pathlib.Path,required=True);ap.add_argument("--out",type=pathlib.Path,required=True);a=ap.parse_args()
    a.out.mkdir(parents=True,exist_ok=False);raw=a.out/"raw";raw.mkdir()
    manifest=json.loads((a.input/"manifest.json").read_text())
    for name,expected in EXPECTED.items():
        p=a.input/name
        assert sha(p)==expected,(name,"hash mismatch")
        s=next(r for r in manifest["source_results"] if r.get("file")==name)
        assert s["sha256"]==expected and s["status"].startswith("downloaded")
        shutil.copyfile(p,raw/name)
    shutil.copyfile(a.input/"manifest.json",a.out/"acquisition_manifest.json")
    result={"source_workflow_run_id":45403745950,"status":"source_diagnostics_and_rtn_reference_not_forecast","expense_october":expense(raw/"cgu_expense_2026_10.zip",a.out/"expense_2026_10_gnd.csv"),"expense_november":expense(raw/"cgu_expense_2026_11.zip",a.out/"expense_2026_11_gnd.csv"),"revenue_cgu":revenue(raw/"cgu_revenue_2026.zip",a.out/"revenue_cgu_2026_daily_by_category.csv"),"revenue_rtn":extract_rtn(raw/"stn_rtn_2026_09.xlsx",a.out/"revenue_rtn_14_rubrics.csv")}
    result["files"]={str(p.relative_to(a.out)):sha(p) for p in sorted(a.out.rglob("*")) if p.is_file()}
    (a.out/"diagnostics.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="files"},ensure_ascii=False))
if __name__=="__main__":main()
