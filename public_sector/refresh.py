"""Independent BCB fiscal release monitor. Original SGS financing signs archived."""
from __future__ import annotations
import argparse,csv,hashlib,json,math,shutil,tempfile,time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from pathlib import Path
from urllib.request import Request,urlopen
import xlsxwriter as xl
from xlsxwriter.utility import xl_col_to_name as letter
from openpyxl import load_workbook
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
SERIES={4649:'Consolidated primary',4639:'Central primary (BCB)',4642:'Regional primary',4643:'States primary',4644:'Municipal primary',4645:'SOE primary',4616:'Nominal interest',4583:'Consolidated nominal',4478:'DLSP',13761:'DBGG',4382:'GDP 12m',4513:'DLSP published % GDP',13762:'DBGG published % GDP'}
CODES=list(SERIES); FLOW=set(CODES[:8]); STOCK={4478,13761,4382}; RATE={4513,13762}
BASE='https://api.bcb.gov.br/dados/serie/bcdata.sgs.{}/dados?formato=json&dataInicial=01/01/1997&dataFinal={}'
BOOK='Brazil_Public_Sector_Debt_Tracker.xlsx'
def get(code,asof):
 url=BASE.format(code,datetime.fromisoformat(asof).strftime('%d/%m/%Y'))
 for n in range(3):
  try:
   with urlopen(Request(url,headers={'User-Agent':'Fiscal tracker'}),timeout=45) as f:return json.load(f)
  except Exception:
   if n==2:raise
   time.sleep(2**n)
def acquire(asof):
 with ThreadPoolExecutor(max_workers=4) as pool:return dict(zip(map(str,CODES),pool.map(lambda c:get(c,asof),CODES)))
def convert(raw,asof):
 d={}
 for c in CODES:
  seq=raw[str(c)]; out={}
  if not seq:raise ValueError(f'Empty SGS {c}')
  for item in seq:
   m=datetime.strptime(item['data'],'%d/%m/%Y').strftime('%Y-%m');v=float(item['valor'])
   if m in out or not math.isfinite(v) or m>asof[:7]:raise ValueError(f'Invalid SGS {c} {m}')
   out[m]=v
  d[c]=out
 return d
def previous(m,n=1):
 y,t=map(int,m.split('-'));i=y*12+t-1-n;return f'{i//12:04d}-{i%12+1:02d}'
def months(first,last):
 y,t=map(int,first.split('-'));a=y*12+t-1;y,t=map(int,last.split('-'));b=y*12+t-1
 return [f'{i//12:04d}-{i%12+1:02d}' for i in range(a,b+1)]
def validate(d):
 fiscal=[c for c in CODES if c!=4382]; cutoffs={str(c):max(d[c]) for c in CODES}
 if len({cutoffs[str(c)] for c in fiscal})!=1:raise ValueError(f'Partial BCB release, retry: {cutoffs}')
 end=cutoffs['4649']
 if cutoffs['4382']<end:raise ValueError('GDP not yet available for fiscal release')
 for c in CODES:
  if set(d[c])!=set(months(min(d[c]),max(d[c]))):raise ValueError(f'SGS {c} gaps')
 for m in months('2002-01',end):
  if abs(d[4649][m]-sum(d[c][m] for c in (4639,4642,4645)))>.05:raise ValueError(f'Primary identity {m}')
  if abs(d[4642][m]-d[4643][m]-d[4644][m])>.05:raise ValueError(f'Regional identity {m}')
  if abs(d[4583][m]-d[4649][m]-d[4616][m])>.1:raise ValueError(f'Nominal identity {m}')
  if d[4382][m]<=0:raise ValueError(f'GDP {m}')
 return end,cutoffs
def clean(c,x):
 return -x if c in (4649,4639,4642,4643,4644,4645,4583) else x/100 if c in RATE else x
def v(d,c,m):
 x=d[c].get(m);return clean(c,x) if x is not None else None
def agg(d,c,m,n):
 if c not in FLOW:return v(d,c,m)
 a=[v(d,c,previous(m,i)) for i in range(n)]
 return sum(a) if None not in a else None
def ratio(d,c,m,n):
 x=agg(d,c,m,n);g=v(d,4382,m)
 return x if c in RATE else x/g if x is not None and g and c!=4382 else x if c==4382 else None
def digest(d):
 return hashlib.sha256(json.dumps(d,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def bridge(d,m,n):
 p=previous(m,n);g=v(d,4382,m);g0=v(d,4382,p);dl=v(d,4478,m);dl0=v(d,4478,p);db=v(d,13761,m);db0=v(d,13761,p)
 prim=agg(d,4649,m,n);intr=agg(d,4616,m,n)
 a=[None]*8
 if None not in (g,g0,dl,dl0,prim,intr):
  a[:5]=[dl/g-dl0/g0,-prim/g,intr/g,(dl-dl0+prim-intr)/g,dl0*(1/g-1/g0)]
  if abs(a[0]-sum(a[1:5]))>1e-12:raise ValueError('DLSP bridge')
 if None not in (g,g0,db,db0):
  a[5:]=[db/g-db0/g0,(db-db0)/g,db0*(1/g-1/g0)]
  if abs(a[5]-sum(a[6:]))>1e-12:raise ValueError('DBGG bridge')
 return a
def build(path,d,end,asof,old=None):
 w=xl.Workbook(str(path));w.set_properties({'title':'Brazil Public Sector & Debt Tracker','comments':'Official BCB SGS; frozen scenarios are not house forecasts'})
 title=w.add_format({'bold':True,'font_size':14,'font_color':'#123453','font_name':'Calibri'})
 hdr=w.add_format({'bold':True,'bg_color':'#173B5D','font_color':'white','text_wrap':True,'valign':'vcenter','font_name':'Calibri','font_size':10})
 num=w.add_format({'num_format':'#,##0.0;[Red](#,##0.0);–','font_size':10,'font_name':'Calibri'})
 pct=w.add_format({'num_format':'0.00%;[Red](0.00%);–','font_size':10,'font_name':'Calibri'})
 rawfmt=w.add_format({'num_format':'#,##0.00;[Red](#,##0.00);–','font_color':'#285DA8','font_size':10})
 note=w.add_format({'font_color':'#536777','text_wrap':True,'font_size':10})
 textfmt=w.add_format({'font_size':10,'font_name':'Calibri'})
 sheets={}
 def sheet(name,headers,subtitle):
  s=w.add_worksheet(name);sheets[name]=s;s.hide_gridlines(2);s.set_column(0,0,2);s.set_column(1,1,19);s.set_column(2,len(headers),17);s.write(1,1,name,title);s.merge_range(2,1,2,max(3,len(headers)),subtitle,note);s.set_row(2,30);s.write_row(7,1,headers,hdr);s.set_row(7,42);s.freeze_panes(8,2);return s
 def write(s,r,c,x,fmt=num):
  if x is not None:s.write(r,c,x,fmt)
 def formula(s,r,c,f,x,fmt=num):
  s.write_formula(r,c,f,fmt,'' if x is None else x)
 names=[SERIES[c] for c in CODES]
 periods=months('1997-01',max('2027-12',end));idx={m:i+8 for i,m in enumerate(periods)}
 dash=sheet('Dashboard',['Measure','Latest','12m / stock','% GDP','Previous release','Change pp'],'Official BCB below-the-line; positive balance = surplus. R$ million unless stated.')
 monthly=sheet('Monthly',['Period',*names],'Flows R$ million; debt and GDP stocks; published ratio columns retained independently.')
 rolling=sheet('Rolling 12m',['Period',*names],'Twelve complete months only; stocks at end period; no zeros for missing months.')
 ratios=sheet('% of GDP',['Period',*names],'Rolling flows / same-month SGS 4382; stocks / GDP; published ratios separate.')
 annual=sheet('Calendar year',['Year',*names],'December rolling values; incomplete years intentionally blank. See Dashboard for most recent month.')
 forecast=sheet('Forecast variance',['Vintage','Period','Metric','Scope','Scenario','Forecast %','Actual %','Error pp','Source'],'Archived forecasts/conditional scenarios only. RTN rows are not scored against BCB.')
 debt=sheet('Debt dynamics',['Period','Window months','DLSP change','Primary contribution','Interest contribution','Other stock-flow residual','GDP effect','DBGG change','Gross stock change','GDP effect (gross)'],'Exact ratio bridge in percentage points; DLSP residual is not attributed to FX. DBGG is a different perimeter.')
 source=sheet('Source data',['Period',*names],'SGS original signs / native units. Published percentages are stored as percentage numbers (e.g. 83.28).')
 checks=sheet('Checks',['Period','Primary reconciliation R$m','Regional reconciliation R$m','Nominal reconciliation R$m','Net debt bridge pp','Gross debt bridge pp'],'Zero within source rounding; pre-comparable observations blank.')
 info=sheet('Methodology',['Series','SGS code','Unit','API metadata'],'Source cutoff '+end+' | downloaded '+asof+' | raw values and release archives retained.')
 for i,c in enumerate(CODES,8):
  info.write(i,1,SERIES[c],textfmt);info.write(i,2,c);info.write(i,3,'percent' if c in RATE else 'R$ million');info.write_url(i,4,f'https://www3.bcb.gov.br/sgspub/detalhes?ids={c}',string='BCB metadata')
 info.set_column(1,1,32);info.set_column(4,4,25)
 for m,r in idx.items():
  for s in (monthly,rolling,ratios,source,checks):s.write(r,1,m,textfmt)
  for j,c in enumerate(CODES,2):
   L=letter(j);er=r+1;raw=d[c].get(m);write(source,r,j,raw,rawfmt)
   x=v(d,c,m);mult='-1*' if c in (4649,4639,4642,4643,4644,4645,4583) else ''
   ref=f"'Source data'!{L}{er}";formula(monthly,r,j,f'=IF(ISNUMBER({ref}),{mult}{ref}'+('/100' if c in RATE else '')+',"")',x,pct if c in RATE else num)
   ref=f'Monthly!{L}{er}';a=agg(d,c,m,12)
   if c in FLOW and r>=19:
    span=f'Monthly!{L}{er-11}:{L}{er}';f=f'=IF(COUNT({span})=12,SUM({span}),"")'
   elif c in FLOW:f='=""'
   else:f=f'=IF(ISNUMBER({ref}),{ref},"")'
   formula(rolling,r,j,f,a,pct if c in RATE else num)
   ref=f"'Rolling 12m'!{L}{er}";gd=f"'Rolling 12m'!{letter(CODES.index(4382)+2)}{er}"
   f=f'=IF(ISNUMBER({ref}),{ref},"")' if c in RATE or c==4382 else f'=IF(AND(ISNUMBER({ref}),ISNUMBER({gd}),{gd}>0),{ref}/{gd},"")'
   formula(ratios,r,j,f,ratio(d,c,m,12),num if c==4382 else pct)
  if '2002-01'<=m<=end:
   for j,(a,bs) in enumerate([(4649,[4639,4642,4645]),(4642,[4643,4644]),(4583,[4649,4616])],2):
    vals=[v(d,c,m) for c in [a,*bs]];res=vals[0]-sum(vals[1:]) if a!=4583 else vals[0]-vals[1]+vals[2]
    write(checks,r,j,res)
 for y in range(1997,int(periods[-1][:4])+1):
  r=y-1997+8;m=f'{y}-12';annual.write(r,1,y);er=idx[m]+1
  for j,c in enumerate(CODES,2):
   ref=f"'Rolling 12m'!{letter(j)}{er}";formula(annual,r,j,f'=IF(ISNUMBER({ref}),{ref},"")',agg(d,c,m,12),pct if c in RATE else num)
 for i,c in enumerate([4649,4639,4642,4643,4644,4645,4616,4583,4478,13761],8):
  dash.write(i,1,SERIES[c],textfmt);j=CODES.index(c)+2;L=letter(j);er=idx[end]+1
  for col,tab,x,fmt in [(2,'Monthly',v(d,c,end),num),(3,'Rolling 12m',agg(d,c,end,12),num),(4,'% of GDP',ratio(d,c,end,12),pct)]:
   ref=f"'{tab}'!{L}{er}";formula(dash,i,col,f'=IF(ISNUMBER({ref}),{ref},"")',x,fmt)
  prior=previous(end);a=ratio(d,c,prior,12);b=ratio(d,c,end,12);write(dash,i,5,a,pct);write(dash,i,6,(b-a) if a is not None and b is not None else None,pct)
 dash.set_column(1,1,34);dash.write(4,1,'Reference month');dash.write(4,2,end);dash.write(5,1,'Retrieved');dash.write(5,2,asof)
 fmap={SERIES[c]:c for c in CODES}
 with (HERE/'frozen_forecasts.csv').open() as f:
  for i,z in enumerate(csv.DictReader(f),8):
   m=z['period'];metric=z['metric'];a=float(z['forecast'])/100;forecast.write_row(i,1,[z['vintage'],m,metric,z['scope'],z['status']],textfmt);write(forecast,i,6,a,pct)
   if metric in fmap and m<=end:
    c=fmap[metric];x=ratio(d,c,m,12);ref=f"'% of GDP'!{letter(CODES.index(c)+2)}{idx[m]+1}"
    formula(forecast,i,7,f'=IF(ISNUMBER({ref}),{ref},"")',x,pct);formula(forecast,i,8,f'=IF(ISNUMBER(H{i+1}),H{i+1}-G{i+1},"")',x-a if x is not None else None,pct)
   forecast.write(i,9,z['source'],textfmt)
 forecast.set_column(3,5,34);forecast.set_column(9,9,70)
 for i,m in enumerate(periods):
  for k,n in enumerate((1,12)):
   r=8+i*2+k;debt.write(r,1,m);debt.write(r,2,n);a=bridge(d,m,n)
   # Formulas are exact direct stock/flow and denominator decompositions, with independent cached Python values.
   if previous(m,n) in idx:
    er=idx[m]+1;pr=idx[previous(m,n)]+1
    def cell(c,r):return f'Monthly!{letter(CODES.index(c)+2)}{r}'
    g,g0=cell(4382,er),cell(4382,pr);dl,dl0=cell(4478,er),cell(4478,pr);db,db0=cell(13761,er),cell(13761,pr)
    t='Monthly' if n==1 else "'Rolling 12m'";p=f'{t}!{letter(2)}{er}';j=f'{t}!{letter(CODES.index(4616)+2)}{er}'
    fs=[f'{dl}/{g}-{dl0}/{g0}',f'-{p}/{g}',f'{j}/{g}',f'({dl}-{dl0}+{p}-{j})/{g}',f'{dl0}*(1/{g}-1/{g0})',f'{db}/{g}-{db0}/{g0}',f'({db}-{db0})/{g}',f'{db0}*(1/{g}-1/{g0})']
    for c,(expr,x) in enumerate(zip(fs,a),3):
     req=[g,g0,dl,dl0,p,j] if c<8 else [g,g0,db,db0]
     formula(debt,r,c,'=IF(AND('+','.join('ISNUMBER('+q+')' for q in req)+'),'+expr+',"")',x,pct)
   if k==1 and a[0] is not None:write(checks,idx[m],5,a[0]-sum(a[1:5]),pct)
   if k==1 and a[5] is not None:write(checks,idx[m],6,a[5]-sum(a[6:]),pct)
 for s in (monthly,rolling,ratios,source):s.autofilter(7,1,7+len(periods),len(CODES)+1)
 w.close()
def validate_book(path,d,end):
 w=load_workbook(path,data_only=True);cols={c:2+i for i,c in enumerate(CODES)}
 for s,mode in [('Monthly',0),('Rolling 12m',1),('% of GDP',2)]:
  for r in w[s].iter_rows(min_row=9,values_only=True):
   m=r[1]
   for c,j in cols.items():
    a=r[j];b=(v(d,c,m) if mode==0 else agg(d,c,m,12) if mode==1 else ratio(d,c,m,12))
    if b is None:
     if a not in (None,''):raise ValueError(f'Unexpected value {s} {m} {c}: {a}')
    elif not isinstance(a,(int,float)) or not math.isclose(a,b,abs_tol=1e-7,rel_tol=1e-12):raise ValueError(f'Workbook mismatch {s} {m} {c}')
 for r in w['Calendar year'].iter_rows(min_row=9,values_only=True):
  m=f'{int(r[1])}-12'
  for c,j in cols.items():
   a=r[j];b=agg(d,c,m,12)
   if b is None and a not in (None,''):raise ValueError(f'Unexpected annual {m} {c}')
   if b is not None and (not isinstance(a,(int,float)) or not math.isclose(a,b,abs_tol=1e-7,rel_tol=1e-12)):raise ValueError(f'Annual {m} {c}')
 for r in w['Debt dynamics'].iter_rows(min_row=9,values_only=True):
  m,n=r[1:3];expected=bridge(d,m,n)
  for a,b in zip(r[3:11],expected):
   if b is None and a not in (None,''):raise ValueError(f'Incomplete debt bridge {m}')
   if b is not None and (not isinstance(a,(int,float)) or not math.isclose(a,b,abs_tol=1e-9)):raise ValueError(f'Debt bridge {m}')
 for s in w:
  for row in s:
   if any(c.data_type=='e' for c in row):raise ValueError(f'Excel error {s.title}')
 w.close()
def run(args):
 raw=json.loads(args.snapshot.read_text()) if args.snapshot else acquire(args.asof)
 d=convert(raw,args.asof);end,coverage=validate(d);sha=digest(d)
 dest=HERE/'releases'/f'{end}_{sha[:12]}';state=HERE/'state.json'
 prior=json.loads(state.read_text()) if state.exists() else {}
 if prior.get('month','')>end:raise ValueError('BCB rollback')
 if prior.get('sha256')==sha and not args.force:
  print('No new BCB observation or revision');return
 with tempfile.TemporaryDirectory() as td:
  t=Path(td);xlsx=t/BOOK;build(xlsx,d,end,args.asof);validate_book(xlsx,d,end)
  manifest={'month':end,'asof':args.asof,'sha256':sha,'coverage':coverage,'validation':'PASS','raw_unit':'R$ million; ratios percentage points','source':'BCB SGS','house_forecasts':'UNCHANGED','forecast_baselines':'Frozen, not promoted','debt_bridge':'DLSP stock-flow residual; DBGG gross stock change and denominator only'}
  print(json.dumps(manifest,indent=2));print('Latest',[(SERIES[c],v(d,c,end),ratio(d,c,end,12)) for c in CODES])
  if args.dry_run:return
  if not dest.exists():
   before={}
   if prior.get('sha256'):
    oldpath=HERE/'releases'/f"{prior['month']}_{prior['sha256'][:12]}"/'raw_sgs.json'
    before=convert(json.loads(oldpath.read_text()),prior['asof'])
   dest.mkdir(parents=True);(dest/'raw_sgs.json').write_text(json.dumps(raw,separators=(',',':'))+'\n');(dest/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
   with (dest/'revisions.csv').open('w',newline='') as f:
    writer=csv.writer(f);writer.writerow(['series','period','previous_raw','current_raw','revision_type'])
    for c in CODES:
     for m,x in sorted(d[c].items()):
      y=before.get(c,{}).get(m)
      if y!=x:writer.writerow([c,m,y,x,'historical revision' if y is not None else 'new observation' if before else 'initial backfill'])
  shutil.copy2(xlsx,HERE/BOOK)
  state.write_text(json.dumps(manifest,indent=2)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--asof',default=datetime.now(timezone.utc).date().isoformat());p.add_argument('--snapshot',type=Path);p.add_argument('--dry-run',action='store_true');p.add_argument('--force',action='store_true');a=p.parse_args();run(a)
