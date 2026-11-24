"""Probe historical official CGU archives; retain undated records and source hashes."""
import csv,io,zipfile,urllib.request,pathlib,json,hashlib,datetime,collections,sys
from decimal import Decimal
root=pathlib.Path(sys.argv[1]);root.mkdir(parents=True,exist_ok=True)
manifest=[]
for year in range(2010,2023):
 url=f"https://dadosabertos-download.cgu.gov.br/PortalDaTransparencia/saida/receitas/{year}_Receitas.zip"
 try:
  with urllib.request.urlopen(url,timeout=60) as f:
   if not f.geturl().startswith("https://dadosabertos-download.cgu.gov.br/"):raise ValueError("unexpected redirect")
   raw=f.read(50*1024*1024+1)
  if len(raw)>50*1024*1024:raise ValueError("size limit")
  totals=collections.defaultdict(int);missing=collections.defaultdict(lambda:[0,0,0]);n=0
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   names=[i for i in z.infolist() if i.filename.lower().endswith(".csv")]
   if len(names)!=1 or names[0].file_size>1024**3:raise ValueError("unexpected archive")
   with io.TextIOWrapper(z.open(names[0]),encoding="latin-1",newline="") as f:
    reader=csv.DictReader(f,delimiter=";")
    for row in reader:
     key=tuple(row[k] for k in ("CATEGORIA ECONÔMICA","ORIGEM RECEITA","ESPÉCIE RECEITA","DETALHAMENTO"))
     v=Decimal(row["VALOR REALIZADO"].replace(",","."))*100
     if v!=int(v):raise ValueError("fractional cent")
     v=int(v);n+=1
     try:d=datetime.datetime.strptime(row["DATA LANÇAMENTO"],"%d/%m/%Y").date().isoformat()
     except ValueError:
      q=missing[key];q[0]+=v;q[1]+=abs(v);q[2]+=1;continue
     totals[(d,*key)]+=v
  out=root/str(year);out.mkdir(exist_ok=False)
  (out/"source.zip").write_bytes(raw)
  for name,header,rows in [("daily.csv",["date","category","origin","species","detail","signed_cents"],[(*k,v) for k,v in sorted(totals.items())]),("undated.csv",["category","origin","species","detail","signed_cents","absolute_cents","rows"],[(*k,*v) for k,v in sorted(missing.items())])]:
   with (out/name).open("w",newline="") as f:
    w=csv.writer(f);w.writerow(header);w.writerows(rows)
  manifest.append(dict(year=year,status="ok",url=url,sha256=hashlib.sha256(raw).hexdigest(),rows=n,undated_rows=sum(v[2] for v in missing.values()),undated_absolute_cents=sum(v[1] for v in missing.values()),dated_signed_cents=sum(totals.values()),first=min((k[0] for k in totals),default=None),last=max((k[0] for k in totals),default=None)))
 except Exception as e:manifest.append(dict(year=year,status="failed",url=url,error=str(e)))
 (root/"manifest.json").write_text(json.dumps(manifest,indent=2))
 print(manifest[-1],flush=True)
