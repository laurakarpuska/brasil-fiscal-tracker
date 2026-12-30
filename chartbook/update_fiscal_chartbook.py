"""Brazil Fiscal Chartbook. Python 3.10+, openpyxl, XlsxWriter.
Downloads official releases; writes auditable Excel calculations with cached values.
Never updates house forecasts or imputes missing observations.
"""
import argparse, csv, datetime as dt, hashlib, json, math, pathlib, shutil, tempfile, sys
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen, Request
from html.parser import HTMLParser
import openpyxl, xlsxwriter
from xlsxwriter.utility import xl_col_to_name as col
P=pathlib.Path
# In the repository and in the self-contained ZIP, use the same canonical registry module.
_registry_dir=P(__file__).resolve().parent.parent/'fiscal_integration'
if _registry_dir.is_dir():sys.path.insert(0,str(_registry_dir))
from fiscal_event_registry import discretionary_view, memo_view, fingerprint, load as load_events, REGISTRY
SGS={4649:'Consolidated primary',4639:'Central primary (BCB)',4642:'Regional primary',4643:'States primary',4644:'Municipal primary',4645:'SOE primary',4616:'Nominal interest',4583:'Consolidated nominal',4478:'Net debt (DLSP)',13761:'Gross debt (DBGG)',4382:'Nominal GDP 12m',4513:'Net debt published % GDP',13762:'Gross debt published % GDP'}
FLOW=list(SGS)[:8]; BAL=[4649,4639,4642,4643,4644,4645,4583]
RTN_URL='https://thot-arquivos.tesouro.gov.br/publicacao-anexo/30134'
BASE='https://api.bcb.gov.br/dados/serie/bcdata.sgs.{}/dados?formato=json&dataInicial=01/01/1997&dataFinal={}'
# Mapping uses official row numbers; an exact label registry guards against source schema drift.
DIRECT={
'Gross revenue':6,'RFB-administered revenue':7,'Import duty':8,'IPI':9,'IRPF':16,'IRPJ':17,'IRRF labor':19,'IRRF capital':20,'IRRF nonresidents':21,'IRRF other':22,'IOF':23,'Cofins':24,'PIS/Pasep':25,'CSLL':26,'CPMF':27,'CIDE fuel':28,'Other RFB taxes':29,'Tax incentives':30,'RGPS contributions':31,'Non-administered revenue':34,'Concessions':35,'Dividends':36,'BB dividends':37,'BNB dividends':38,'BNDES dividends':39,'Caixa dividends':40,'Correios dividends':41,'Eletrobras dividends':42,'IRB dividends':43,'Petrobras dividends':44,'Other dividends':45,'Civil-service pension contributions':46,'Natural resources':47,'Own revenues':48,'Salary education':49,'FGTS supplement':50,'Other non-RFB revenues':51,'Revenue sharing':53,'FPE/FPM/IPI-EE':54,'Constitutional funds':55,'Salary education sharing':58,'Natural resources sharing':59,'CIDE sharing':60,'Other sharing':61,'Net revenue':62,'Primary expenditure':63,'Pension benefits':64,'Payroll':69,'Other mandatory':71,'Abono and unemployment':72,'BPC/LOAS':79,'Extraordinary credits':82,'FUNDEB complement':85,'FCDF':86,'Legislative/Judicial/MP/DPU':87,'Lei Kandir':88,'Judicial orders (operating/capital)':89,'Ordinary subsidies/Proagro':90,'Election financing':130,'Other programmed expenditure':138,'Mandatory flow-controlled':139,'Public servant benefits':140,'Bolsa Familia':141,'Mandatory health':142,'Mandatory education':143,'Other mandatory flow':144,'Discretionary':145,'Discretionary health':146,'Discretionary education':147,'Discretionary defense':148,'Discretionary transport':149,'Discretionary administration':150,'Discretionary science/tech':151,'Discretionary public security':152,'Discretionary social assistance':153,'Other discretionary':154,'Primary balance':155}
GROUPS={
'Corporate income taxes':{'IRPJ':1,'CSLL':1},
'Consumption tax proxies':{'IPI':1,'Cofins':1,'PIS/Pasep':1},
'Natural resources net of sharing':{'Natural resources':1,'Natural resources sharing':-1},
'Mandatory':{'Pension benefits':1,'Payroll':1,'Other mandatory':1,'Mandatory flow-controlled':1},
'RFB detail residual':{'RFB-administered revenue':1,**{x:-1 for x in ['Import duty','IPI','IRPF','IRPJ','IRRF labor','IRRF capital','IRRF nonresidents','IRRF other','IOF','Cofins','PIS/Pasep','CSLL','CPMF','CIDE fuel','Other RFB taxes']}},
'Non-RFB detail residual':{'Non-administered revenue':1,**{x:-1 for x in ['Concessions','Dividends','Civil-service pension contributions','Natural resources','Own revenues','Salary education','FGTS supplement','Other non-RFB revenues']}},
'Gross revenue residual':{'Gross revenue':1,'RFB-administered revenue':-1,'RGPS contributions':-1,'Non-administered revenue':-1,'Tax incentives':-1},
'Revenue sharing residual':{'Revenue sharing':1,**{x:-1 for x in ['FPE/FPM/IPI-EE','Constitutional funds','Salary education sharing','Natural resources sharing','CIDE sharing','Other sharing']}},
'Legacy unclassified programmed spending':{'Other programmed expenditure':1,'Mandatory flow-controlled':-1,'Discretionary':-1},
'Expenditure residual':{'Primary expenditure':1,'Mandatory':-1,'Discretionary':-1,'Legacy unclassified programmed spending':-1},
'Mandatory flow residual':{'Mandatory flow-controlled':1,**{x:-1 for x in ['Public servant benefits','Bolsa Familia','Mandatory health','Mandatory education','Other mandatory flow']}},
'Discretionary detail residual':{'Discretionary':1,**{x:-1 for x in ['Discretionary health','Discretionary education','Discretionary defense','Discretionary transport','Discretionary administration','Discretionary science/tech','Discretionary public security','Discretionary social assistance','Other discretionary']}}}
# Exhaustive partition of gross revenue, using non-overlapping RTN parent/child lines.
# Other is built from official parents, NOT gross revenue minus the displayed categories.
REVENUE_PARTITION={
'Corporate income taxes':{'Corporate income taxes':1},
'Labor income tax':{'IRRF labor':1},
'Consumption taxes':{'Consumption tax proxies':1},
'Social security contributions':{'RGPS contributions':1},
'Natural resources':{'Natural resources':1},
'Dividends':{'Dividends':1},
'Other revenues':{'RFB-administered revenue':1,'Non-administered revenue':1,'Tax incentives':1,
    'Corporate income taxes':-1,'IRRF labor':-1,'Consumption tax proxies':-1,'Natural resources':-1,'Dividends':-1}}
# Nonexclusive analytical groups: never sum them together as total revenue.
DISPLAY=['Net revenue','Primary expenditure','Mandatory','Discretionary','Primary balance','Natural resources','Natural resources net of sharing','Cofins','IRRF labor','Corporate income taxes','RGPS contributions','Dividends','Other RFB taxes','RFB-administered revenue','Pension benefits','Payroll','BPC/LOAS','Extraordinary credits','Discretionary education','Discretionary health','Other mandatory','Mandatory flow-controlled','Gross revenue','Revenue sharing','Non-administered revenue']
NAMES=DISPLAY+[x for x in list(DIRECT)+list(GROUPS) if x not in DISPLAY]
# Formula row position is independent of chronological time series.
def fetch(url):
    with urlopen(Request(url,headers={'User-Agent':'Fiscal chartbook','Accept':'*/*'}),timeout=90) as r: return r.read()
def rtn_link(month):
    class Links(HTMLParser):
        def __init__(self):super().__init__();self.links=set()
        def handle_starttag(self,tag,attrs):
            a=dict(attrs)
            if tag=='a' and 'serie_historica' in a.get('title','').lower() and a.get('title','').lower().endswith('.xlsx') and a.get('href','').startswith('https://thot-arquivos.tesouro.gov.br/'):
                self.links.add(a['href'])
    y,m=month.split('-');assert 1<=int(m)<=12
    u=f'https://www.tesourotransparente.gov.br/publicacoes/boletim-resultado-do-tesouro-nacional-rtn/{y}/{int(m):02d}'
    parser=Links();parser.feed(fetch(u).decode('utf-8','replace'))
    if len(parser.links)!=1:raise ValueError(f'Expected exactly one RTN historical XLSX for {month}; found {len(parser.links)}')
    return parser.links.pop()
def sha(b): return hashlib.sha256(b).hexdigest()
def norm(s): return ' '.join(str(s).split())
def d0(s):return dt.datetime.strptime(s,'%d/%m/%Y').replace(day=1)
def period(d):return d.strftime('%Y-%m')
def addm(d,k):
    n=d.year*12+d.month-1+k;return dt.datetime(n//12,n%12+1,1)
def num(x):return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)
def val(x):return float(x) if num(x) else None
def load_rtn(path,registry):
    w=openpyxl.load_workbook(path,read_only=True,data_only=True)
    result={}; labels={}; dates=None
    for name in ['1.2','1.2-A']:
        s=w[name]; rows=list(s.values); dd=[x for x in rows[4][1:] if isinstance(x,dt.datetime)]
        assert dd and dd==[addm(dd[0],i) for i in range(len(dd))], 'RTN calendar discontinuity'
        if dates is not None: assert dd==dates,'RTN nominal/real cutoff mismatch'
        dates=dd; ids=[i for i in range(6,178) if i<=len(rows) and rows[i-1][0] is not None and i!=166]
        ll={i:norm(rows[i-1][0]) for i in ids}; labels[name]=ll
        result[name]={i:list(rows[i-1][1:len(dd)+1]) for i in ids}
        for name2,i in DIRECT.items():
            assert i in ll and ll[i]==registry[str(i)], f'RTN schema drift {name2}, row {i}: {ll.get(i)}'
    w.close()
    return dates,labels,result
def load_bcb(raw):
    out={}
    for c in SGS:
        vals={}
        for x in raw[str(c)]:
            d=d0(x['data']); a=float(x['valor'])
            assert d not in vals and math.isfinite(a),f'SGS invalid {c}'
            vals[d]=a
        assert vals and set(vals)=={addm(min(vals),i) for i in range(len(vals))},f'SGS gaps {c}'
        out[c]=vals
    end=max(out[4649]); assert all(max(out[c])==end for c in SGS if c!=4382),'Partial BCB release'
    assert max(out[4382])>=end,'GDP stale'
    for d in out[4649]:
        assert abs(out[4649][d]-sum(out[c][d] for c in [4639,4642,4645]))<.1
        assert abs(out[4642][d]-out[4643][d]-out[4644][d])<.1
        assert abs(out[4583][d]-out[4649][d]-out[4616][d])<.1
    return out,end
def complete_sum(seq):return sum(seq) if all(num(x) for x in seq) else None
def weighted(row,weights):return sum(row[k]*v for k,v in weights.items()) if all(num(row.get(k)) for k in weights) else None
def growth(a,b):return a/b-1 if num(a) and num(b) and b>0 else None
def sheetref(s,r,c):return f"'{s}'!{col(c)}{r+1}"
def build(output,rtndates,labels,raw,bcb,end,asof,source_url,manifest,events,bridge,structural_reference=None):
    first=min(rtndates[0],min(min(v) for v in bcb.values())); last=max(rtndates[-1],end)
    dates=[addm(first,i) for i in range((last.year-first.year)*12+last.month-first.month+1)]; idx={d:i for i,d in enumerate(dates)}
    ri={d:i for i,d in enumerate(rtndates)}; br={d:i for i,d in enumerate(dates)}
    w=xlsxwriter.Workbook(str(output));w.set_calc_mode('auto');w.set_properties({'title':'Brazil Fiscal Chartbook','comments':'Actuals only. Official RTN and BCB SGS.'})
    def fmt(**kw):return w.add_format({'font_name':'Calibri','font_size':10,'valign':'vcenter',**kw})
    title=fmt(font_size=14,bold=True,font_color='#233B50',bottom=1,bottom_color='#A8BCCB'); hdr=fmt(bold=True,bg_color='#E8EEF2',font_color='#233B50',align='center',text_wrap=True)
    txt=fmt(); note=fmt(italic=True,font_color='#627586',text_wrap=True); link=fmt(font_color='#0563C1',underline=True); rawnum=fmt(num_format='#,##0.0;[Red](#,##0.0);–',font_color='#2360A3'); numf=fmt(num_format='#,##0.0;[Red](#,##0.0);–'); pct=fmt(num_format='0.0%;[Red](0.0%);–'); datef=fmt(num_format='mmm-yy'); label=fmt(bold=True,font_color='#233B50'); fail=fmt(bg_color='#FCE4DF',font_color='#B42318'); green=fmt(font_color='#167349')
    frow=7; start=8
    sheets={}
    def sheet(name,heading,headers,desc='',width=18):
        s=w.add_worksheet(name);sheets[name]=s;s.hide_gridlines(2);s.set_default_row(14);s.set_column(0,0,2);s.set_column(1,1,19);s.set_column(2,max(2,len(headers)),width)
        s.write(1,1,heading,title);s.write(2,1,name,txt)
        if desc:s.merge_range(4,1,5,min(max(4,len(headers)),12),desc,note);s.set_row(4,19);s.set_row(5,19)
        s.write_row(frow,1,headers,hdr);s.set_row(frow,46);s.freeze_panes(start,2)
        if headers and name not in ['Latest','Annual','Mapping','Release notes','Debt factors','START.HERE']:s.autofilter(frow,1,start+len(dates)-1,len(headers))
        s.set_landscape();s.fit_to_pages(1,0)
        return s
    def wr(s,r,c,v,format=numf):
        if v is None:return
        if isinstance(v,dt.datetime):s.write_datetime(r,c,v,datef)
        elif num(v):s.write_number(r,c,v,format)
        else:s.write_string(r,c,str(v),txt)
    def form(s,r,c,f,v,format=numf):s.write_formula(r,c,f,format,'' if v is None else v)
    # dashboard first, then chart dashboard + tables, then raw/audit.
    dash=sheet('Charts','Brazil fiscal chartbook',[],f'Actuals: RTN {period(rtndates[-1])}; BCB {period(end)}. Vintage {asof}. Editable native Excel charts.');dash.set_column(1,19,13);dash.freeze_panes(0,0)
    cd=sheet('Chart data','Chart source series',[],'All native charts link here. Real growth is 12 months / previous 12 months; debt and balances as % of GDP. Contribution bars use pp. Full history retained.')
    latest=sheet('Latest','Latest fiscal figures',['Series','Month YoY','YTD YoY','12m YoY','YTD nominal BRL bn','Real YTD change BRL bn'],f'RTN {period(rtndates[-1])}; rates use official IPCA-adjusted figures. Positive revenue/expenditure levels.')
    tables={}
    for sn in ['Monthly nominal','Monthly real','Rolling nominal','Rolling real','Monthly YoY','YTD YoY','Rolling YoY','RTN GDP']:
        tables[sn]=sheet(sn,sn,['Month']+NAMES,{'Monthly nominal':'BRL million; links to RTN 1.2.','Monthly real':'BRL million at latest RTN prices; links to official RTN 1.2-A.','Rolling nominal':'BRL million, 12 complete months.','Rolling real':'BRL million at latest RTN prices; 12 complete months.','Monthly YoY':'Real month-on-year growth; nonpositive base or missing = blank.','YTD YoY':'Real same-period YTD growth.','Rolling YoY':'Real latest 12 months / prior 12 months − 1.','RTN GDP':'Nominal 12-month flows / BCB nominal 12-month GDP. Not growth.'}[sn])
    categories=list(REVENUE_PARTITION)
    shares=sheet('Revenue shares','Gross revenue composition',['Month','Gross revenue (BRL mn)']+[n+' (BRL mn)' for n in categories]+['Sum of categories (BRL mn)','Gap (BRL mn)']+categories+['Total share','Cofins share (memo)','Selected four share (memo)'],
        'Nominal trailing 12 months. Shares of gross revenue before revenue sharing. Cofins is included in consumption taxes; memo columns are not added. Other includes remaining RFB and non-RFB revenue and signed tax incentives.',width=21)
    contrib=sheet('Revenue growth contributions','Contributions to gross revenue growth',['Month','Prior gross revenue (real BRL mn)','Current gross revenue (real BRL mn)']+categories+['Sum of contributions (pp)','Gross revenue growth (%)','Gap (pp)'],
        'Real 12m/12m: change in each category divided by prior 12-month gross revenue, times 100. All groups are mutually exclusive. Oil export tax is not separately identified in RTN historical tables and remains in Other revenues.',width=23)
    shares.set_column(2,21,21);contrib.set_column(2,13,23)
    bcbs={sn:sheet(sn,sn,['Month']+list(SGS.values()),description) for sn,description in [('BCB monthly','BRL million, surplus positive; interest positive; stocks at month-end; published ratios fractional.'),('BCB rolling','12 complete months for flows; end-month debt/GDP stocks and published ratios.'),('BCB GDP','12-month flows or debt stocks divided by nominal GDP; published ratios retained separately.')]}
    annual=sheet('Annual','Calendar year totals',['Year','Coverage']+NAMES+list(SGS.values()),'Nominal BRL million. Complete years only; latest incomplete year shown as matched YTD. BCB stocks at period-end.'); annual.set_column(1,2,17)
    mp=sheet('Mapping','Auditable classification map',['Output variable','Source row(s) / calculation','Role','Definition'], 'Direct source rows are fixed to validated Portuguese labels. Derived groups are nonexclusive; do not add overlapping memo lines.',width=36);mp.set_column(1,1,34);mp.set_column(2,2,65);mp.set_column(3,3,23);mp.set_column(4,4,75)
    rawtabs={}
    for sn,src in [('RTN raw nominal','1.2'),('RTN raw real','1.2-A')]:
        ids=list(labels[src]);s=sheet(sn,'Official Treasury '+src,['Month']+[f'R{i:03d} {labels[src][i]}' for i in ids],f'Unadjusted source values copied from official RTN table {src}. BRL million. Source row identifiers retained. Non-numeric original markers preserved.',width=20);rawtabs[src]=(s,{i:k+2 for k,i in enumerate(ids)})
        s.set_row(frow,65);s.write_url(6,1,source_url,link,'Official RTN source workbook')
        for j,d in enumerate(dates):
            wr(s,start+j,1,d)
            if d in ri:
                for i,k in rawtabs[src][1].items():wr(s,start+j,k,raw[src][i][ri[d]],rawnum)
    braw=sheet('BCB raw','Official BCB SGS observations',['Month']+[f'{c} {v}' for c,v in SGS.items()],'Unmodified SGS signs and units: BRL million, except 4513 and 13762 (percentage points).');braw.set_row(frow,55);braw.write_url(6,1,'https://www.bcb.gov.br/estatisticas/estatisticasfiscais',link,'BCB fiscal statistics')
    for j,d in enumerate(dates):
        wr(braw,start+j,1,d)
        for k,c in enumerate(SGS,2):wr(braw,start+j,k,bcb[c].get(d),rawnum)
    memo=sheet('Release notes','Official release memo items',['Period','Horizon','Measure','BRL bn / pp','Source','Treatment'],'Not a reconstructed historical series. Only explicitly reported observations; no allocation across taxes or firms.',width=25);memo.set_column(3,3,39);memo.set_column(5,5,75);memo.set_column(6,6,65)
    for j,e in enumerate(events):
        for k,v in enumerate(e,1):wr(memo,start+j,k,float(v) if k==4 else v,rawnum)
    bd=sheet('Debt factors','Official BCB debt decomposition',['Period','Horizon','Debt measure','Accrued interest','Net issuance','Primary deficit','FX','Other external adj.','Privatizations','GDP effect','Change reported','Sum less reported','Source'],'Percentage points. Only official release-specific observations documented, not fitted historical decomposition.');bd.set_column(13,13,75)
    for j,e in enumerate(bridge):
        rr=start+j
        for k,v in enumerate(e[:11],1):wr(bd,rr,k,float(v) if k>=4 and v!='' else v,rawnum)
        # CSV order: period,horizon,measure,interest,issuance,primary,fx,external,priv,gdp,change,source
        nums=[float(v) for v in e[3:10] if v!=''];form(bd,rr,12,f'=SUM(E{rr+1}:K{rr+1})-L{rr+1}',sum(nums)-float(e[10]));bd.write_url(rr,13,e[11],link,'Official BCB press note')
    audit=sheet('Audit','Monthly reconciliation checks',['Month','RTN gross-net less published net','RTN net-exp less primary','RTN expenditure classification gap','RTN gross detail residual','RTN RFB detail residual','RTN non-RFB residual','RTN sharing residual','BCB primary identity','BCB regional identity','BCB nominal identity','DBGG ratio gap pp','DLSP ratio gap pp'],'BRL million except last two (percentage points). Historical classification gaps are visible, not force-filled.')
    guide=sheet('START.HERE','Start here | For your agent (and you)',['Item','Instructions'],'Refresh RTN and BCB independently. Preserve sources and manual release memos; no projections are touched.',width=85);guide.set_column(1,1,32);guide.set_column(2,2,105)
    # Formula build, values for caches.
    nc={n:k+2 for k,n in enumerate(NAMES)}; bc={c:k+2 for k,c in enumerate(SGS)}
    calc={}
    for sn,src in [('Monthly nominal','1.2'),('Monthly real','1.2-A')]:
        s=tables[sn]; values=[];rs,rc=rawtabs[src]
        for j,d in enumerate(dates):
            rr=start+j;wr(s,rr,1,d);row={}
            for n,i in DIRECT.items():
                v=val(raw[src][i][ri[d]]) if d in ri else None;row[n]=v;ref=sheetref(rs.name,rr,rc[i]);form(s,rr,nc[n],f'=IF(COUNT({ref})=1,{ref},"")',v)
            for n,we in GROUPS.items():
                refs=[f'{col(nc[k])}{rr+1}' for k in we];expr=''.join(('+' if m>0 else '-')+q for q,m in zip(refs,we.values())).lstrip('+');v=weighted(row,we);row[n]=v
                form(s,rr,nc[n],f'=IF(COUNT({",".join(refs)})={len(refs)},{expr},"")',v)
            values.append(row)
        calc[sn]=values
    def rref(sn,j,n):return sheetref(sn,start+j,nc[n])
    for sn,base in [('Rolling nominal','Monthly nominal'),('Rolling real','Monthly real')]:
        s=tables[sn];arr=[]
        for j,d in enumerate(dates):
            rr=start+j;wr(s,rr,1,d);row={}
            for n in NAMES:
                v=complete_sum([calc[base][k][n] for k in range(j-11,j+1)]) if j>=11 else None;row[n]=v
                if j>=11:
                    a=rref(base,j-11,n);z=rref(base,j,n).split('!')[1];rg=f'{a}:{z}'
                    form(s,rr,nc[n],f'=IF(COUNT({rg})=12,SUM({rg}),"")',v)
            arr.append(row)
        calc[sn]=arr
    # YTD real intermediate calculate directly inside YTD YoY from same-period ranges.
    for sn,base in [('Monthly YoY','Monthly real'),('Rolling YoY','Rolling real'),('YTD YoY','Monthly real')]:
        s=tables[sn]; arr=[]
        for j,d in enumerate(dates):
            rr=start+j;wr(s,rr,1,d);row={}
            for n in NAMES:
                v=None
                if j>=12:
                    if sn=='YTD YoY':
                        m=d.month; a=j-m+1;b=a-12
                        if b>=0:
                            ra=f'{rref(base,a,n)}:{rref(base,j,n).split("!")[1]}';rb=f'{rref(base,b,n)}:{rref(base,j-12,n).split("!")[1]}'
                            t=complete_sum([calc[base][k][n] for k in range(a,j+1)]);p=complete_sum([calc[base][k][n] for k in range(b,j-11)]);v=growth(t,p)
                            form(s,rr,nc[n],f'=IF(AND(COUNT({ra})={m},COUNT({rb})={m},SUM({rb})>0),SUM({ra})/SUM({rb})-1,"")',v,pct)
                    else:
                        a,b=rref(base,j,n),rref(base,j-12,n);v=growth(calc[base][j][n],calc[base][j-12][n])
                        form(s,rr,nc[n],f'=IF(AND(COUNT({a},{b})=2,{b}>0),{a}/{b}-1,"")',v,pct)
                row[n]=v
            arr.append(row)
        calc[sn]=arr
    # Two auditable schedules. Formulas preserve missing windows and independently reconcile official gross.
    share_data=[]; contribution_data=[]
    share_col={n:12+k for k,n in enumerate(categories)} # M:S; B month, C gross, D:J amounts, K sum, L gap
    def refs_expr(sn,j,weights):
        refs=[rref(sn,j,n) for n in weights]
        expr=''.join(('+' if m>0 else '-')+r for r,m in zip(refs,weights.values())).lstrip('+')
        return refs,expr
    for j,d in enumerate(dates):
        rr=start+j;er=rr+1;wr(shares,rr,1,d);wr(contrib,rr,1,d)
        nom=calc['Rolling nominal'][j];real=calc['Rolling real'][j];gross=nom['Gross revenue']
        gref=rref('Rolling nominal',j,'Gross revenue')
        form(shares,rr,2,f'=IF(COUNT({gref})=1,{gref},"")',gross)
        amounts=[]
        for k,(name,weights) in enumerate(REVENUE_PARTITION.items()):
            refs,expr=refs_expr('Rolling nominal',j,weights);v=weighted(nom,weights);amounts.append(v)
            form(shares,rr,3+k,f'=IF(COUNT({",".join(refs)})={len(refs)},{expr},"")',v)
            a=f'{col(3+k)}{er}';vshare=v/gross if num(v) and num(gross) and gross>0 else None
            form(shares,rr,12+k,f'=IF(AND(COUNT({a},$C{er})=2,$C{er}>0),{a}/$C{er},"")',vshare,pct)
        total=complete_sum(amounts);gap=total-gross if num(total) and num(gross) else None
        form(shares,rr,10,f'=IF(COUNT(D{er}:J{er})=7,SUM(D{er}:J{er}),"")',total)
        form(shares,rr,11,f'=IF(COUNT(K{er},C{er})=2,K{er}-C{er},"")',gap)
        form(shares,rr,19,f'=IF(COUNT(M{er}:S{er})=7,SUM(M{er}:S{er}),"")',total/gross if num(total) and num(gross) and gross>0 else None,pct)
        co=nom['Cofins'];co_ref=rref('Rolling nominal',j,'Cofins');cov=co/gross if num(co) and num(gross) and gross>0 else None
        form(shares,rr,20,f'=IF(AND(COUNT({co_ref},C{er})=2,C{er}>0),{co_ref}/C{er},"")',cov,pct)
        selected=complete_sum([nom[n] for n in ['Natural resources','Corporate income taxes','Cofins','IRRF labor']])
        form(shares,rr,21,f'=IF(COUNT(M{er},N{er},Q{er},U{er})=4,SUM(M{er},N{er},Q{er},U{er}),"")',selected/gross if num(selected) and num(gross) and gross>0 else None,pct)
        share_data.append({**{n:v/gross if num(v) and num(gross) and gross>0 else None for n,v in zip(categories,amounts)},'Cofins':cov})
        if num(gap):assert abs(gap)<.1,(d,'nominal revenue partition',gap)
        if j<12:continue
        prior=calc['Rolling real'][j-12];pg=prior['Gross revenue'];cg=real['Gross revenue']
        pr=rref('Rolling real',j-12,'Gross revenue');cr=rref('Rolling real',j,'Gross revenue')
        for cc,ref,v in [(2,pr,pg),(3,cr,cg)]:form(contrib,rr,cc,f'=IF(COUNT({ref})=1,{ref},"")',v)
        values=[]
        for k,(name,weights) in enumerate(REVENUE_PARTITION.items()):
            ar,ae=refs_expr('Rolling real',j,weights);br_,be=refs_expr('Rolling real',j-12,weights)
            a=weighted(real,weights);b=weighted(prior,weights)
            v=(a-b)/pg*100 if num(a) and num(b) and num(pg) and pg>0 else None;values.append(v)
            form(contrib,rr,4+k,f'=IF(AND(COUNT({",".join(ar+br_)})={len(ar+br_)},COUNT($C{er})=1,$C{er}>0),(({ae})-({be}))/$C{er}*100,"")',v)
        agg=(cg/pg-1)*100 if num(cg) and num(pg) and pg>0 else None;total=complete_sum(values)
        gap=total-agg if num(total) and num(agg) else None
        form(contrib,rr,11,f'=IF(COUNT(E{er}:K{er})=7,SUM(E{er}:K{er}),"")',total)
        form(contrib,rr,12,f'=IF(AND(COUNT(C{er},D{er})=2,C{er}>0),(D{er}/C{er}-1)*100,"")',agg)
        form(contrib,rr,13,f'=IF(COUNT(L{er},M{er})=2,L{er}-M{er},"")',gap)
        if num(gap):assert abs(gap)<1e-6,(d,'real growth contribution gap',gap)
    last_rt=idx[rtndates[-1]];last_row=start+last_rt;last_er=last_row+1
    # Dynamic Excel chart series names link to formula-backed legend cells.
    selected_legend=[('Natural resources','Natural resources',16),('Cofins','Cofins',20),('Labor income tax','Labor income tax',13),('Corporate income taxes','Corporate income taxes',12)]
    shares.set_column(23,23,43);shares.write(7,23,'Chart legend (latest nominal share)',hdr)
    for k,(label_,name,c) in enumerate(selected_legend):
        v=share_data[last_rt][name];assert num(v)
        form(shares,start+k,23,f'="{label_} ("&TEXT({col(c)}{last_er},"0.0%")&")"',f'{label_} ({v:.1%})',txt)
    shares.conditional_format(start,11,start+len(dates)-1,11,{'type':'cell','criteria':'not between','minimum':-.1,'maximum':.1,'format':fail})
    contrib.conditional_format(start,13,start+len(dates)-1,13,{'type':'cell','criteria':'not between','minimum':-1e-6,'maximum':1e-6,'format':fail})
    bcalc={}
    for sn in ['BCB monthly','BCB rolling','BCB GDP']:
        s=bcbs[sn];arr=[]
        for j,d in enumerate(dates):
            rr=start+j;wr(s,rr,1,d);row={}
            for c in SGS:
                v=None; f=None
                if sn=='BCB monthly':
                    x=bcb[c].get(d);v=(-x if c in BAL else x/100 if c in [4513,13762] else x) if x is not None else None;ref=sheetref('BCB raw',rr,bc[c]);expr=('-' if c in BAL else '')+ref+('/100' if c in [4513,13762] else '')
                    f=f'=IF(COUNT({ref})=1,{expr},"")'
                elif sn=='BCB rolling':
                    a=sheetref('BCB monthly',rr,bc[c]);v=bcalc['BCB monthly'][j][c]
                    if c in FLOW:
                        v=complete_sum([bcalc['BCB monthly'][k][c] for k in range(j-11,j+1)]) if j>=11 else None
                        if j>=11:
                            rg=f"{sheetref('BCB monthly',rr-11,bc[c])}:{a.split('!')[1]}";f=f'=IF(COUNT({rg})=12,SUM({rg}),"")'
                    else:f=f'=IF(COUNT({a})=1,{a},"")'
                else:
                    a=sheetref('BCB rolling',rr,bc[c]);g=sheetref('BCB monthly',rr,bc[4382]);x=bcalc['BCB rolling'][j][c];gd=bcalc['BCB monthly'][j][4382]
                    if c in [4382,4513,13762]:v=x;f=f'=IF(COUNT({a})=1,{a},"")'
                    else:v=x/gd if num(x) and gd and d<=end else None;f=f'=IF(AND(COUNT({a},{g})=2,{g}>0),{a}/{g},"")'
                if f:form(s,rr,bc[c],f,v,pct if c in [4513,13762] or (sn=='BCB GDP' and c!=4382) else numf)
                row[c]=v
            arr.append(row)
        bcalc[sn]=arr
    s=tables['RTN GDP']
    for j,d in enumerate(dates):
        rr=start+j;wr(s,rr,1,d);gd=bcalc['BCB monthly'][j][4382];g=sheetref('BCB monthly',rr,bc[4382])
        for n in NAMES:
            a=rref('Rolling nominal',j,n);v=calc['Rolling nominal'][j][n];q=v/gd if num(v) and gd else None
            form(s,rr,nc[n],f'=IF(AND(COUNT({a},{g})=2,{g}>0),{a}/{g},"")',q,pct)
    # Reviewed discretionary one-offs: nominal event amounts, indexed with the
    # official same-month row 145 real/nominal ratio, never with an annual deflator.
    here=P(__file__).resolve().parent
    ledger=discretionary_view()
    event_details=[r for r in load_events() if r['chartbook_treatment']!='memo']
    with (structural_reference or here/'structural_expense_reference.csv').open(encoding='utf-8') as f: structural={r['Month']:r for r in csv.DictReader(f)}
    lk=sheet('One-off ledger','Reviewed discretionary events',['Month','Event','Nominal BRL mn','RTN row','Decision','Source','Reason','Event ID','Structural treatment','Demand treatment','Benchmark overlap'],
        'Include = explicit monthly amount and RTN discretionary classification. Review = not deducted. No event is inferred from an unusual growth rate.',width=25)
    lk.set_column(2,2,47);lk.set_column(6,6,65);lk.set_column(7,7,85)
    for i,e in enumerate(ledger):
        assert e['Decision'] in ('Include','Review')
        rr=start+i;wr(lk,rr,1,dt.datetime.strptime(e['Month'],'%Y-%m'));wr(lk,rr,2,e['Event'])
        if e['Nominal BRL mn']:wr(lk,rr,3,float(e['Nominal BRL mn']),rawnum)
        wr(lk,rr,4,int(e['RTN row']));wr(lk,rr,5,e['Decision'])
        if e['Source'].startswith('https://'):lk.write_url(rr,6,e['Source'],link,'Official source')
        else:wr(lk,rr,6,e['Source'])
        lk.write(rr,7,e['Reason'],note);lk.set_row(rr,30)
        for k,key in enumerate(('event_id','structural_treatment','demand_treatment','benchmark_overlap'),8):wr(lk,rr,k,event_details[i][key])
        if e['Decision']=='Include':assert e['RTN row']=='145' and float(e['Nominal BRL mn'])>0
    stfields=list(next(iter(structural.values())))[1:]
    st=sheet('Structural crosswalk','Structural and demand input snapshot',['Month']+stfields+['RTN discretionary difference (mn)','Classification review'],
        'Source: fiscal_impulse/monthly/Brasil_Impulso_Fiscal_12m.xlsx, Monthly. Observed-period approved structural/demand inputs, including estimated items and aggregate benchmarks; not additive. Extraordinary credits, election, state aid and PSI cash are mandatory; PSI accrual and precatório calendar are not discretionary cash. SOE capitalization requires event-level proof. Blank = unavailable.',width=23)
    st.set_column(len(stfields)+1,len(stfields)+1,72);st.set_column(len(stfields)+3,len(stfields)+3,85)
    adj=sheet('One-off monthly','Discretionary excluding identified one-offs',['Month','Reported nominal (mn)','Reported real (mn)','RTN deflator','Approved nominal one-offs (mn)','One-offs real (mn)','Adjusted real (mn)','Reported rolling real (mn)','Adjusted rolling real (mn)','Reported growth','Adjusted growth','Growth difference (pp)','Coverage / review','Adjusted total real (mn)','Adjusted total rolling real (mn)','Adjusted total growth'],
        'Monthly cash / accounting entries only. Identified-event adjustment is partial, not a structural spending estimate. No assumption of zero unknown one-offs. Official raw series unchanged.',width=23)
    adj.set_column(13,13,58)
    av=[]; rolling_adj=[]; adjusted_growth=[]; total_adj=[]; total_roll=[]
    for j,d in enumerate(dates):
        rr=start+j;er=rr+1;wr(st,rr,1,d);wr(adj,rr,1,d)
        x=structural.get(period(d));nom=calc['Monthly nominal'][j]['Discretionary'];real=calc['Monthly real'][j]['Discretionary']
        if x:
            for k,n in enumerate(stfields,2):
                v=x[n]
                if v!='':wr(st,rr,k,float(v) if n not in ('Coverage','Source SHA256','One-off coverage') else v,rawnum)
            v=x['Discretionary RTN'];a=rref('Monthly nominal',j,'Discretionary')
            if v!='' and num(nom):
                q=float(v)-nom;form(st,rr,len(stfields)+2,f'=F{er}-{a}',q)
                if abs(q)>=.1: print('STRUCTURAL VINTAGE DIFFERENCE (review):',d,q)
            wr(st,rr,len(stfields)+3,'Mandatory components not deducted; capitalization review; aggregate temporary expense not used')
        nref=rref('Monthly nominal',j,'Discretionary');rref_=rref('Monthly real',j,'Discretionary')
        for c,ref,v in [(2,nref,nom),(3,rref_,real)]:form(adj,rr,c,f'=IF(COUNT({ref})=1,{ref},"")',v)
        factor=real/nom if num(nom) and nom>0 and num(real) else None
        form(adj,rr,4,f'=IF(AND(COUNT(C{er}:D{er})=2,C{er}>0),D{er}/C{er},"")',factor)
        ev=sum(float(e['Nominal BRL mn']) for e in ledger if e['Month']==period(d) and e['Decision']=='Include')
        if ev:assert num(nom) and ev<=nom and factor is not None,(d,ev,nom)
        last_l=start+len(ledger)
        form(adj,rr,5,f"""=IF(COUNT(C{er})=1,SUMIFS('One-off ledger'!$D${start+1}:$D${last_l},'One-off ledger'!$B${start+1}:$B${last_l},B{er},'One-off ledger'!$F${start+1}:$F${last_l},"Include"),"")""",ev if num(nom) else None)
        evreal=ev*factor if factor is not None else (0 if num(real) and ev==0 else None)
        form(adj,rr,6,f'=IF(COUNT(D{er},F{er})=2,IF(F{er}=0,0,IF(COUNT(E{er})=1,F{er}*E{er},"")),"")',evreal)
        v=real-evreal if num(real) and num(evreal) else None;av.append(v)
        form(adj,rr,7,f'=IF(COUNT(D{er},G{er})=2,D{er}-G{er},"")',v)
        tot=calc['Monthly real'][j]['Primary expenditure'];tv=tot-evreal if num(tot) and num(evreal) else None;total_adj.append(tv);tref=rref('Monthly real',j,'Primary expenditure')
        form(adj,rr,14,f'=IF(COUNT({tref},G{er})=2,{tref}-G{er},"")',tv)
        ra=complete_sum(av[j-11:j+1]) if j>=11 else None;rolling_adj.append(ra)
        tr=complete_sum(total_adj[j-11:j+1]) if j>=11 else None;total_roll.append(tr)
        rep=calc['Rolling real'][j]['Discretionary'];ref=rref('Rolling real',j,'Discretionary')
        form(adj,rr,8,f'=IF(COUNT({ref})=1,{ref},"")',rep)
        if j>=11:
            for c,l,vv in [(9,'H',ra),(15,'O',tr)]:form(adj,rr,c,f'=IF(COUNT({l}{er-11}:{l}{er})=12,SUM({l}{er-11}:{l}{er}),"")',vv)
        rg=calc['Rolling YoY'][j]['Discretionary'];ag=growth(ra,rolling_adj[j-12]) if j>=12 else None;adjusted_growth.append(ag)
        ref=rref('Rolling YoY',j,'Discretionary');form(adj,rr,10,f'=IF(COUNT({ref})=1,{ref},"")',rg,pct)
        if j>=12:
            form(adj,rr,11,f'=IF(AND(COUNT(J{er},J{er-12})=2,J{er-12}>0),J{er}/J{er-12}-1,"")',ag,pct)
            form(adj,rr,12,f'=IF(COUNT(K{er}:L{er})=2,(L{er}-K{er})*100,"")',(ag-rg)*100 if num(ag) and num(rg) else None)
            tg=growth(tr,total_roll[j-12]);form(adj,rr,16,f'=IF(AND(COUNT(P{er},P{er-12})=2,P{er-12}>0),P{er}/P{er-12}-1,"")',tg,pct)
        if d in ri:wr(adj,rr,13,'Identified event(s) deducted; partial coverage' if ev else ('Structural reference; no approved discretionary event' if x else 'Beyond structural vintage; review required'))
    # Summary with formulas and exact cached calculations
    j=idx[rtndates[-1]];m=rtndates[-1].month
    for z,n in enumerate(DISPLAY):
        rr=start+z;latest.write(rr,1,n,txt)
        for k,sn in enumerate(['Monthly YoY','YTD YoY','Rolling YoY'],2):
            a=rref(sn,j,n);form(latest,rr,k,f'=IF(COUNT({a})=1,{a},"")',calc[sn][j][n],pct)
        for k,sn in [(5,'Monthly nominal'),(6,'Monthly real')]:
            a=f"{rref(sn,j-m+1,n)}:{rref(sn,j,n).split('!')[1]}";v=complete_sum([calc[sn][t][n] for t in range(j-m+1,j+1)])
            if k==5:form(latest,rr,k,f'=IF(COUNT({a})={m},SUM({a})/1000,"")',v/1000 if num(v) else None)
            else:
                b=f"{rref(sn,j-m+1-12,n)}:{rref(sn,j-12,n).split('!')[1]}";p=complete_sum([calc[sn][t][n] for t in range(j-m+1-12,j-11)])
                form(latest,rr,k,f'=IF(AND(COUNT({a})={m},COUNT({b})={m}),(SUM({a})-SUM({b}))/1000,"")',(v-p)/1000 if num(v) and num(p) else None)
    # Annual/YTD table; separate coverage for BCB and RTN if releases diverge.
    for ii,y in enumerate(range(first.year,last.year+1)):
        rr=start+ii;annual.write_number(rr,1,y,txt);a=idx[dt.datetime(y,1,1)];rt=min(rtndates[-1],dt.datetime(y,12,1));bt=min(end,dt.datetime(y,12,1));annual.write(rr,2,f'RTN {rt:%b} / BCB {bt:%b}',txt)
        if rt.year==y:
            b=idx[rt];m=rt.month
            for n in NAMES:
                rg=f"{rref('Monthly nominal',a,n)}:{rref('Monthly nominal',b,n).split('!')[1]}";v=complete_sum([calc['Monthly nominal'][k][n] for k in range(a,b+1)])
                form(annual,rr,nc[n]+1,f'=IF(COUNT({rg})={m},SUM({rg}),"")',v)
        if bt.year==y:
            b=idx[bt];m=bt.month
            for c in SGS:
                ref=sheetref('BCB monthly',start+b,bc[c]);v=bcalc['BCB monthly'][b][c]
                if c in FLOW:
                    rg=f"{sheetref('BCB monthly',start+a,bc[c])}:{ref.split('!')[1]}";v=complete_sum([bcalc['BCB monthly'][k][c] for k in range(a,b+1)]);f=f'=IF(COUNT({rg})={m},SUM({rg}),"")'
                else:f=f'=IF(COUNT({ref})=1,{ref},"")'
                form(annual,rr,len(NAMES)+bc[c]+1,f,v,pct if c in [4513,13762] else numf)
    for z,n in enumerate(NAMES):
        r=start+z;mp.write(r,1,n,txt)
        if n in DIRECT:i=DIRECT[n];mp.write(r,2,f'RTN 1.2 / 1.2-A, row {i}',txt);mp.write(r,3,'Official line',txt);mp.write(r,4,labels['1.2'][i],txt)
        else:
            expr=' '.join(('+' if v>0 else '−')+' '+k for k,v in GROUPS[n].items());mp.write(r,2,expr,txt);mp.write(r,3,'Check / residual' if 'residual' in n else 'Analytical group',txt);mp.write(r,4,('Pre-2008: programmed spending lacking mandatory/discretionary split.' if n.startswith('Legacy') else 'Nonexclusive memo group') if 'residual' not in n else 'Reported parent minus mapped children; do not force to zero.',txt);mp.set_row(r,30);mp.write(r,2,expr,note)
    for k,(name,weights) in enumerate(REVENUE_PARTITION.items()):
        rr=start+len(NAMES)+k
        expr=' '.join(('+' if v>0 else '−')+' '+n for n,v in weights.items())
        mp.write_row(rr,1,[name,expr.lstrip('+ '),'Revenue partition','Mutually exclusive gross revenue category; other includes oil export tax within RFB residual and signed tax incentives.'],note);mp.set_row(rr,46)
    # Independent tests and formula checks.
    maximum={}
    for j,d in enumerate(dates):
        rr=start+j;wr(audit,rr,1,d);row=calc['Monthly nominal'][j];b=bcalc['BCB monthly'][j]
        specs=[({'Gross revenue':1,'Revenue sharing':-1,'Net revenue':-1},row,'Monthly nominal',nc),({'Net revenue':1,'Primary expenditure':-1,'Primary balance':-1},row,'Monthly nominal',nc)]
        entries=[]
        for weights,vals,sn,columns in specs:
            refs=[sheetref(sn,rr,columns[k]) for k in weights];expr=''.join(('+' if m>0 else '-')+q for q,m in zip(refs,weights.values())).lstrip('+');entries.append((f'=IF(COUNT({",".join(refs)})={len(refs)},{expr},"")',weighted(vals,weights)))
        for n in ['Expenditure residual','Gross revenue residual','RFB detail residual','Non-RFB detail residual','Revenue sharing residual']:
            a=rref('Monthly nominal',j,n);entries.append((f'=IF(COUNT({a})=1,{a},"")',row[n]))
        for weights in [{4649:1,4639:-1,4642:-1,4645:-1},{4642:1,4643:-1,4644:-1},{4583:1,4649:-1,4616:1}]:
            refs=[sheetref('BCB monthly',rr,bc[c]) for c in weights];expr=''.join(('+' if m>0 else '-')+q for q,m in zip(refs,weights.values())).lstrip('+');entries.append((f'=IF(COUNT({",".join(refs)})={len(refs)},{expr},"")',weighted(b,weights)))
        for stock,rate in [(13761,13762),(4478,4513)]:
            a,g,p=[sheetref('BCB monthly',rr,bc[c]) for c in [stock,4382,rate]];v=(b[stock]/b[4382]-b[rate])*100 if all(num(b[c]) for c in [stock,4382,rate]) and b[4382]>0 else None
            entries.append((f'=IF(AND(COUNT({a},{g},{p})=3,{g}>0),({a}/{g}-{p})*100,"")',v))
        for k,(f,v) in enumerate(entries,2):
            form(audit,rr,k,f,v)
            if num(v):maximum[k]=max(maximum.get(k,0),abs(v))
    for c in range(2,14):
        threshold=.02 if c>=12 else .1
        audit.conditional_format(start,c,start+len(dates)-1,c,{'type':'formula','criteria':f'=AND(COUNT({col(c)}{start+1})=1,ABS({col(c)}{start+1})>{threshold})','format':fail})
    # Native charts with monthly history, no quarterly thinning.
    palette=['#233B50','#C18745','#00838A','#B8433B','#687B8A']
    chart_cols={}
    for j,d in enumerate(dates):wr(cd,start+j,1,d)
    cd.write(frow,1,'Month',hdr)
    def chartcol(sn,c,name=None):
        key=(sn,c)
        if key in chart_cols:return chart_cols[key]
        z=2+len(chart_cols);chart_cols[key]=z
        if sn in ('Rolling YoY','RTN GDP'):n=next(n for n,i in nc.items() if i==c)
        elif sn=='BCB GDP':n=next(n for n,i in bc.items() if i==c)
        elif sn=='One-off monthly':n='Discretionary adjusted'
        else:n=categories[c-4] if c<11 else 'Gross revenue growth'
        cd.write(frow,z,name or f'{sn} | {SGS[n] if isinstance(n,int) else n}',hdr);cd.set_column(z,z,24)
        for j,d in enumerate(dates):
            rr=start+j;a=sheetref(sn,rr,c)
            if sn=='Rolling YoY':v=calc[sn][j][n]
            elif sn=='BCB GDP':v=bcalc[sn][j][n]
            elif sn=='RTN GDP':
                x=calc['Rolling nominal'][j][n];g=bcalc['BCB monthly'][j][4382];v=x/g if num(x) and g else None
            elif sn=='One-off monthly':v=adjusted_growth[j]
            else:
                real=calc['Rolling real'][j];prior=calc['Rolling real'][j-12] if j>=12 else {};pg=prior.get('Gross revenue');cg=real['Gross revenue']
                if c==12:v=(cg/pg-1)*100 if num(cg) and num(pg) and pg>0 else None
                else:
                    x=weighted(real,REVENUE_PARTITION[n]);y=weighted(prior,REVENUE_PARTITION[n]);v=(x-y)/pg*100 if num(x) and num(y) and num(pg) and pg>0 else None
            form(cd,rr,z,f'=IF(COUNT({a})=1,{a},"")',v,numf if sn=='Revenue growth contributions' else pct)
        return z
    def chart(sn,columns,labels,title,pos,axis='0%'):
        sh=w.add_chart({'type':'line'});a=idx[dt.datetime(2014,1,1)]+start;lastj=idx[rtndates[-1] if sn.startswith('RTN') or sn=='Rolling YoY' else end]+start
        for k,(c,n) in enumerate(zip(columns,labels)):
            src,sc=c if isinstance(c,tuple) else (sn,c);z=chartcol(src,sc)
            sh.add_series({'name':n,'categories':['Chart data',a,1,lastj,1],'values':['Chart data',a,z,lastj,z],'line':{'color':palette[k%len(palette)],'width':1.8,'dash_type':'dash' if src=='One-off monthly' else 'solid'}})
        sh.set_title({'name':title,'name_font':{'name':'Calibri','size':12}});sh.set_legend({'position':'top','font':{'name':'Calibri','size':9}})
        sh.set_x_axis({'date_axis':True,'num_format':'yyyy','major_unit':2,'major_unit_type':'years','major_gridlines':{'visible':False},'num_font':{'name':'Calibri','size':9}})
        sh.set_y_axis({'num_format':axis,'major_gridlines':{'visible':True,'line':{'color':'#E2E6E9'}},'num_font':{'name':'Calibri','size':9}})
        sh.set_chartarea({'border':{'none':True}});sh.set_plotarea({'border':{'none':True}});sh.set_size({'width':720,'height':350});sh.show_blanks_as('gap');dash.insert_chart(pos.replace('M','J'),sh)
    chart('BCB GDP',[bc[4649],bc[4583]],['Primary','Nominal'],'Public sector balances (% GDP)','B8')
    chart('Rolling YoY',[nc['Net revenue'],nc['Primary expenditure']],['Net revenue','Primary expenditure'],'Real revenue and expenditure growth (12m oya)','M8')
    chart('Rolling YoY',[nc['Natural resources'],nc['Cofins'],nc['IRRF labor'],nc['Corporate income taxes']],[['Revenue shares',start+k,23] for k in range(4)],'Selected revenue categories (12m/12m real growth; latest gross revenue shares)','B27')
    chart('Rolling YoY',[nc['Mandatory'],nc['Discretionary'],nc['Primary expenditure'],('One-off monthly',11)],['Mandatory','Discretionary reported','Total','Discretionary ex identified one-offs'],'Primary expenditure (12m/12m real growth)','M27')
    chart('BCB GDP',[bc[13762],bc[4513]],['Gross debt','Net debt'],'Gross and net public debt (% GDP)','B46')
    chart('Rolling YoY',[nc['Dividends'],nc['RGPS contributions']],['Dividends','Social security contributions'],'Dividends and social security revenue (12m oya)','M46')
    chart('RTN GDP',[nc['Net revenue'],nc['Primary expenditure']],['Net revenue','Primary expenditure'],'Central government revenue and spending (% GDP)','B65')
    chart('BCB GDP',[bc[4639],bc[4642],bc[4645]],['Central government','Regional governments','SOEs'],'Primary balance by government level (% GDP)','M65')
    # The exact official DBGG YTD decomposition, not a modeled history.
    matches=[(i,e) for i,e in enumerate(bridge) if e[1]=='YTD' and e[2]=='DBGG' and e[0]<=period(end)]
    if matches:
        i,e=max(matches,key=lambda t:t[1][0]);rr=start+i;h=start+len(bridge)+3
        bd.write_row(h,1,['Gross debt driver','Contribution pp'],hdr)
        for k,(name,c) in enumerate([('Accrued interest',4),('Net issuance',5),('GDP growth',10),('Reported change',11)]):
            bd.write(h+1+k,1,name,txt);v=e[c-1]
            if v!='':form(bd,h+1+k,2,f'={col(c)}{rr+1}',float(v))
        h2=start+len(dates)+3
        cd.write_row(h2,1,['Debt factors (latest YTD)','pp GDP'],hdr)
        for k,(name,cc) in enumerate([('Accrued interest',4),('Net issuance',5),('GDP growth',10),('Other / rounding',None),('Reported change',11)]):
            wr(cd,h2+1+k,1,name)
            if cc is not None:
                v=float(e[cc-1]) if e[cc-1]!='' else 0;form(cd,h2+1+k,2,f'=SUM({sheetref("Debt factors",rr,cc)})',v)
            else:
                v=float(e[10])-sum(float(e[q-1] or 0) for q in [4,5,10]);form(cd,h2+1+k,2,f'=C{h2+6}-SUM(C{h2+2}:C{h2+4})',v)
        c=w.add_chart({'type':'column'});c.add_series({'name':'pp of GDP','categories':['Chart data',h2+1,1,h2+5,1],'values':['Chart data',h2+1,2,h2+5,2],'fill':{'color':'#233B50'},'invert_if_negative':True,'invert_color':'#C18745'})
        c.set_title({'name':f'Gross debt accumulation, YTD {e[0]} (pp of GDP)'});c.set_legend({'none':True});c.set_y_axis({'num_format':'0.0','major_gridlines':{'visible':True,'line':{'color':'#E2E6E9'}}});c.set_size({'width':720,'height':350});c.set_chartarea({'border':{'none':True}});dash.insert_chart('B84',c)

    c=w.add_chart({'type':'column','subtype':'stacked'});line=w.add_chart({'type':'line'})
    a=idx[dt.datetime(2014,1,1)]+start;b=last_row
    colors=['#C18745','#00838A','#687B8A','#537A9D','#233B50','#B8433B','#B4A99B']
    for k,n in enumerate(categories):
        c.add_series({'name':['Revenue growth contributions',frow,4+k],'categories':['Chart data',a,1,b,1],
            'values':['Chart data',a,chartcol('Revenue growth contributions',4+k),b,chartcol('Revenue growth contributions',4+k)],'fill':{'color':colors[k]},'border':{'none':True},'gap':30})
    line.add_series({'name':'Gross revenue growth','categories':['Chart data',a,1,b,1],
        'values':['Chart data',a,chartcol('Revenue growth contributions',12),b,chartcol('Revenue growth contributions',12)],'line':{'color':'#171717','width':2.3}})
    c.combine(line);c.set_title({'name':'Contributions to real gross revenue growth (12m/12m, pp)'})
    c.set_legend({'position':'top','font':{'name':'Calibri','size':9}})
    c.set_x_axis({'date_axis':True,'num_format':'yyyy','major_unit':2,'major_unit_type':'years','major_gridlines':{'visible':False}})
    c.set_y_axis({'num_format':'0.0','major_gridlines':{'visible':True,'line':{'color':'#E2E6E9'}}})
    c.set_chartarea({'border':{'none':True}});c.set_size({'width':720,'height':350});dash.insert_chart('J84',c)

    cd.autofilter(frow,1,start+len(dates)-1,1+len(chart_cols));cd.freeze_panes(start,2)
    steps=[('One-off adjustment','One-off ledger, Structural crosswalk, One-off monthly: review event-level evidence; only Include entries are deducted; adjusted growth is partial. Chart data is the shared source of all charts.'),('RTN release','Use --rtn-period YYYY-MM to resolve the official release or --rtn-url with the new official historical series XLSX link, or --rtn-file with the downloaded original. Current source: tables 1.2 and 1.2-A.'),('BCB release','Default fetches all 13 SGS series directly. --bcb-json permits a frozen vintage. Independent cutoff is validated; incomplete release fails.'),('Refresh','python update_fiscal_chartbook.py --rtn-file RTN_Nov2026.xlsx --bcb-json BCB_SGS_Nov2026.json --output Brazil_Fiscal_Chartbook.xlsx --asof 2026-12-30'),('New data','Python regenerates all formula ranges and native charts. Keep original archives. Use fresh output paths; approved house projections are not updated.'),('Mapping','Mapping table shows exact source row and definition. Registry rejects changed Portuguese labels; review code and mapping_registry.json if schema changes.'),('Real growth','Official constant-price RTN 1.2-A. Sum 12 complete months, compare with previous 12. Negative/zero prior base or incomplete windows blank.'),('Debt and flows','BCB raw signs preserved; balances flipped to surplus positive; accrued interest remains positive. Debt stocks not summed; GDP denominator is BCB 4382.'),('Scope','Mandatory = pension, payroll, other mandatory, flow-controlled. NOT fiscal-rule covered expenditure. Pre-2008 legacy programmed spending is not classified as mandatory or discretionary. Residuals are visible. Corporate taxes and consumption proxies overlap published totals.'),('Manual release facts','release_memos.csv and debt_factors.csv record only explicitly reported numbers. Add new period rows by hand after reading official release notes; never infer missing data.'),('Checks','Audit shows independent identities; nonzero historical mapping gaps not replaced by zero. BRL million tolerance 0.1; published ratio gap tolerance 0.02pp.'),('RTN raw SHA256',manifest['rtn_sha256']),('BCB raw SHA256',manifest['bcb_sha256']),('Cutoffs',f'RTN {period(rtndates[-1])}, BCB {period(end)}.')]
    for i,(a,b) in enumerate(steps):guide.write(start+i,1,a,label);guide.write(start+i,2,b,note);guide.set_row(start+i,35)
    dash.activate();w.close()
    # Verify live November benchmarks (not hardcoded for future updates).
    print('max abs audit gaps by column',maximum)
    print('latest RTN real YoY:',{n:calc['Rolling YoY'][idx[rtndates[-1]]][n] for n in DISPLAY[:14]})
    return maximum

def main():
    p=argparse.ArgumentParser();p.add_argument('--rtn-url',default=RTN_URL);p.add_argument('--rtn-period',help='YYYY-MM: resolve official RTN historical workbook link');p.add_argument('--rtn-file',type=P);p.add_argument('--bcb-json',type=P);p.add_argument('--asof',default=dt.date.today().isoformat());p.add_argument('--output',default='Brazil_Fiscal_Chartbook.xlsx',type=P);p.add_argument('--archive',default='vintages',type=P);a=p.parse_args();here=P(__file__).resolve().parent
    if a.rtn_period and not a.rtn_file:a.rtn_url=rtn_link(a.rtn_period)
    rb=a.rtn_file.read_bytes() if a.rtn_file else fetch(a.rtn_url)
    assert rb[:2]==b'PK','RTN URL did not return XLSX'
    if a.bcb_json:bb=a.bcb_json.read_bytes();rawb=json.loads(bb)
    else:
        date=dt.date.fromisoformat(a.asof).strftime('%d/%m/%Y')
        with ThreadPoolExecutor(max_workers=4) as ex:rawb=dict(zip(map(str,SGS),ex.map(lambda c:json.loads(fetch(BASE.format(c,date))),SGS)))
        bb=json.dumps(rawb,sort_keys=True,separators=(',',':')).encode()
    with tempfile.TemporaryDirectory() as tmp:
        t=P(tmp)/'rtn.xlsx';t.write_bytes(rb);dates,labels,raw=load_rtn(t,json.loads((here/'mapping_registry.json').read_text()))
    if a.rtn_period:assert period(dates[-1])==a.rtn_period,'RTN site returned stale period'
    bcb,end=load_bcb(rawb);assert dates[-1].date()<=dt.date.fromisoformat(a.asof) and end.date()<=dt.date.fromisoformat(a.asof)
    manifest={'rtn_period':period(dates[-1]),'bcb_period':period(end),'asof':a.asof,'rtn_url':a.rtn_url,'rtn_sha256':sha(rb),'bcb_sha256':sha(bb),'bcb_codes':SGS,'event_registry_sha256':fingerprint()}
    def readcsv(name):
        with (here/name).open(encoding='utf-8',newline='') as f:return list(csv.reader(f))[1:]
    events=memo_view();bridge=readcsv('debt_factors.csv')
    a.output.parent.mkdir(parents=True,exist_ok=True)
    temp=a.output.with_name(a.output.stem+'.tmp.xlsx')
    build(temp,dates,labels,raw,bcb,end,a.asof,a.rtn_url,manifest,events,bridge)
    check=openpyxl.load_workbook(temp,read_only=True,data_only=True);assert check['Latest']['C9'].value is not None;check.close()
    vint=a.archive/f"{period(dates[-1])}_{period(end)}_{sha(rb)[:12]}_{sha(bb)[:12]}";vint.mkdir(parents=True,exist_ok=True)
    for name,contents in [('RTN.xlsx',rb),('BCB.json',bb),('manifest.json',json.dumps(manifest,indent=2).encode())]:
        dest=vint/name
        if dest.exists():
            if name!='manifest.json' and dest.read_bytes()!=contents:raise ValueError(f'Vintage mismatch {dest}')
        else:dest.write_bytes(contents)
    temp.replace(a.output);print('Validated',a.output,manifest)
if __name__=='__main__':main()
