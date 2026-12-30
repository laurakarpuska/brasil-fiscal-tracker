"""Generate Excel from the same fiscal data and exhibit inputs as the note.

Usage: python books.py DATA OUT LEGACY
Requires Node with @oai/artifact-tool, Python >= 3.10, lxml, openpyxl (read-only checks).
The original tracker and review_results.json are immutable inputs in LEGACY.
"""
import csv, json, math, os, re, shutil, subprocess, sys, tempfile, hashlib
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from lxml import etree as ET
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter as col

OPS = 'Brasil_Impulso_Fiscal_12m.xlsx'
CHARTS = 'Brazil_Fiscal_Outlook_Charts.xlsx'
KEYS = ('gdp rev expense primary cycle oil export atyp install relief cancel divdev deposits '
        'balances concessions other_rev extra election aid other_exp cal div claimcash other_fin '
        'credit cash_bridge gap price ref roy reclass bridge struct demand').split()
FLOW = KEYS + 'cycle_base temporary_revenue temporary_expense recurring_revenue recurring_expense'.split()
IMPS = 'headline_impulse_pp structural_impulse_pp demand_impulse_pp'.split()


def records(file):
    def parse(value):
        if value in ('', 'NaN', 'NA', 'null'): return None
        try: return float(value)
        except ValueError: return value
    with file.open(encoding='utf-8-sig', newline='') as stream:
        return [{key: parse(value) if key not in ('year','month','scenario','period') else value
                 for key,value in row.items()} for row in csv.DictReader(stream)]


def inputs(data, out, legacy):
    payload = {key:records(data/(key+'.csv')) for key in
               ('annual','monthly_scenarios','monthly_plan','rolling')}
    payload['policy'] = json.loads((data/'policy.json').read_text())
    payload['release']=json.loads((Path(__file__).resolve().parent/'inputs/manifest.json').read_text())
    payload['policy_hash']=hashlib.sha256((data/'policy.json').read_bytes()).hexdigest()
    payload['exhibits'] = json.loads((out/'tables.json').read_text())
    payload['prior'] = json.loads((legacy/'review_results.json').read_text())
    payload['keys'],payload['flow'] = KEYS,FLOW
    gdp_source=Path(__file__).resolve().parent/'inputs/source_bcb_gdp.csv'
    payload['nov_gdp']=next(x['value_brl_mn']/1000 for x in records(gdp_source) if x['period']=='2026-11')
    return payload


def require(ok, reason):
    if not ok: raise ValueError(reason)


def close(a,b,msg,tol=1e-7):
    if isinstance(b,(float,int)):
        require(isinstance(a,(float,int)) and math.isclose(a,b,abs_tol=tol,rel_tol=0),
                f'{msg}: {a} != {b}')
    else:
        require(a==b or {a,b}=={None,''},f'{msg}: {a} != {b}')


def finish(src,dst,exhibits):
    """Normalize volatile ZIP metadata, fill native chart caches from linked ranges,
    and preserve the frozen headers and input controls in Excel readers."""
    with ZipFile(src) as archive:
        files = {f:archive.read(f) for f in archive.namelist()}
    s='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    c='{http://schemas.openxmlformats.org/drawingml/2006/chart}'
    emit = lambda xml: ET.tostring(xml, encoding='UTF-8',xml_declaration=True)
    book=ET.fromstring(files['xl/workbook.xml'])
    calc=book.find(s+'calcPr')
    if calc is None: calc=ET.SubElement(book,s+'calcPr')
    calc.attrib.update(dict(calcMode='autoNoTable',iterate='1',iterateCount='100',iterateDelta='0.001',fullCalcOnLoad='1'))
    files['xl/workbook.xml']=emit(book)
    tabs=[f.attrib['name'] for f in book.find(s+'sheets')]
    charts={item['id']:item for item in exhibits['charts']}
    if dst.name==CHARTS:
        for f,buf in list(files.items()):
            if not re.search(r'/charts/chart\d+\.xml$',f): continue
            xml=ET.fromstring(buf)
            for j,series in enumerate(xml.iter(c+'ser'),1):
                val=series.find(c+'val/'+c+'numRef')
                name=val.findtext(c+'f').split('!')[0].strip("'")
                t=charts[name]
                for tag,k,prefix in [('cat',0,'str'),('val',j,'num')]:
                    ref=series.find(c+tag+'/'+c+prefix+'Ref')
                    require(ref is not None,f'Missing chart reference {name}: {tag}')
                    expected=f'{name}!${col(k+2)}$6:${col(k+2)}${5+len(t["rows"])}'
                    require(ref.findtext(c+'f').replace("'","")==expected,f'Unexpected chart binding {expected}')
                    for old in ref.findall(c+prefix+'Cache'):ref.remove(old)
                    cache=ET.SubElement(ref,c+prefix+'Cache')
                    if k: ET.SubElement(cache,c+'formatCode').text='General'
                    ET.SubElement(cache,c+'ptCount',val=str(len(t['rows'])))
                    for i,row in enumerate(t['rows']):
                        if row[k] is None:continue
                        pt=ET.SubElement(cache,c+'pt',idx=str(i))
                        ET.SubElement(pt,c+'v').text=str(row[k])
            files[f]=emit(xml)
    for i,name in enumerate(tabs,1):
        key=f'xl/worksheets/sheet{i}.xml'
        if name in ['Dashboard','Methodology','Calibration','Audit','t3','bridge','method'] or name in charts: continue
        x,y={'Monthly':(2,8),'Rolling 12m':(2,8),'% of GDP':(2,8),'Fiscal Impulse':(2,8),
             'Annual Comparison':(2,7),'Monthly projection':(3,5),'By category':(3,5),
             'Bottom up':(3,5),'Allocation':(3,5),'Forecast 12m':(3,5)}.get(name,(2,5))
        xml=ET.fromstring(files[key])
        view=xml.find(s+'sheetViews/'+s+'sheetView')
        if view is not None and view.find(s+'pane') is None:
            view.insert(0,ET.Element(s+'pane', xSplit=str(x),ySplit=str(y),topLeftCell=f'{col(x+1)}{y+1}',
                                     activePane='bottomRight',state='frozen'))
            files[key]=emit(xml)
    ids={}
    def stable(m):return ids.setdefault(m[0],f'rId{len(ids)+1}'.encode())
    with ZipFile(dst,'w') as archive:
        for f in sorted(files):
            buf=files[f]
            if f.endswith(('.xml','.rels')):
                buf=re.sub(rb'(?<=")R[a-f0-9]{16}(?=")',stable,buf)
            info=ZipInfo(f,date_time=(2000,1,1,0,0,0))
            archive.writestr(info,buf,compress_type=ZIP_DEFLATED,compresslevel=7)


def verify(input_dir,output_dir,legacy_dir):
    """Independent read-back. Any failed tie or invalid cache blocks release."""
    data,out,legacy=map(Path,(input_dir,output_dir,legacy_dir))
    d=inputs(data,out,legacy)
    checked=0
    def check(a,b,ref,tol=1e-7):
        nonlocal checked
        close(a,b,ref,tol)
        checked+=1
    def read(file):
        w=load_workbook(file,read_only=True,data_only=True)
        rows={s.title:[[cell.value for cell in r] for r in s] for s in w}
        w.close()
        for name,rr in rows.items():
            for i,row in enumerate(rr,1):
                for j,value in enumerate(row,1):
                    if isinstance(value,str) and value in {'#DIV/0!','#VALUE!','#N/A','#REF!','#NAME?','#NUM!','#NULL!','#CALC!','#SPILL!'}:
                        raise ValueError(f'{name}!{col(j)}{i}: {value}')
        return rows
    op=read(out/OPS)
    cb=read(out/CHARTS)
    def at(book,name,r,c):
        row=book[name][r-1]
        return row[c-1] if c<=len(row) else None
    for tab in d['exhibits']['charts']+d['exhibits']['tables']:
        for i,row in enumerate([tab['columns']]+tab['rows'],5):
            for j,val in enumerate(row,2):
                check(at(cb,tab['id'],i,j),val,f"{tab['id']}!{col(j)}{i}")
    chart_count=0
    with ZipFile(out/CHARTS) as z:
        for p in z.namelist():
            if not re.search(r'/charts/chart\d+\.xml$',p):continue
            chart_count+=1
            xml=ET.fromstring(z.read(p))
            for j,ser in enumerate(xml.findall('.//{*}ser'),1):
                f=ser.findtext('{*}val/{*}numRef/{*}f')
                name=f.split('!')[0].strip("'")
                tab=next(x for x in d['exhibits']['charts'] if x['id']==name)
                vals=ser.findall('{*}val/{*}numRef/{*}numCache/{*}pt')
                require(len(vals)==sum(r[j] is not None for r in tab['rows']),name+' chart cache count')
                for pt in vals:
                    check(float(pt.findtext('{*}v')),tab['rows'][int(pt.get('idx'))][j],name+' chart cache')
    require(chart_count==len(d['exhibits']['charts']),'Chart count')
    annual={r['scenario']:r for r in d['annual']}
    for j,name in enumerate(d['prior']['annual_titles'],3):
        r=annual[name]
        for i,key in enumerate(KEYS,57):
            check(at(op,'Annual Comparison',i,j),r[key],f'Annual Comparison {name} {key}',2e-6)
        for i,k in zip([13,32,51],IMPS):
            if j>3:check(at(op,'Annual Comparison',i,j),r[k],f'{name} {k}')
        for i in [33,52]:
            if j>3:check(at(op,'Annual Comparison',i,j),0,f'{name} reconciliation {i}')
    for i,r in enumerate(d['monthly_scenarios'],6):
        for j,key in enumerate(FLOW,5):
            check(at(op,'Monthly projection',i,j),r[key],f'Monthly projection {r["scenario"]} {r["month"]} {key}',2e-6)
    months=sorted({r['month'] for r in d['monthly_plan']})
    lines=[(r['block'],r['rubric']) for r in d['monthly_plan'] if r['month']==months[0]]
    for r in d['monthly_plan']:
        i=6+months.index(r['month'])
        j=4+lines.index((r['block'],r['rubric']))
        check(at(op,'By category',i,j),r['value_brl_bn'],f'{r["month"]} {r["block"]} {r["rubric"]}',2e-6)
        check(at(op,'Bottom up',i,j),r['bottom_up'],f'Baseline {i} {j}',1e-8)
    for q in records(data/'annual_by_rubric.csv'):
        row=6+lines.index((q['block'],q['rubric']))
        first=5 if q['year']=='2026' else 8
        for j,k in enumerate(['bottom_up','calibration','annual'],first):
            check(at(op,'Annual categories',row,j),q[k],f'Annual categories {row} {j}',2e-6)
    for j,name in enumerate(d['prior']['annual_titles'],3):
        for i,k in enumerate(FLOW,6):
            check(at(op,'Scenario rollup',i,j),annual[name][k],f'Rollup {name} {k}',2e-6)
    for w in records(data/'weights.csv'):
        i=6+months.index(w['month'])
        j=4+lines.index((w['block'],w['rubric']))
        check(at(op,'Allocation',i,j) or 0,w['weight'],f'Weight {i} {j}',1e-8)
    for j,year in enumerate(['2026','2027'],3):
        for i,k in enumerate(['gdp','primary_pct','revenue','rgps','bpc'],6):
            check(at(op,'Calibration',i,j),d['policy']['years'][year][k],f'Calibration {year} {k}')
        check(at(op,'Calibration',18,j),0,'Missing driver')
    for i,r in enumerate(d['rolling'],6):
        for j,k in enumerate(['headline_pct_gdp','structural_pct_gdp','demand_equivalent_pct_gdp']+IMPS,4):
            check(at(op,'Forecast 12m',i,j),r[k],f'rolling {i} {k}')
    from openpyxl.utils.cell import column_index_from_string
    for period,key,old,new,source in d['prior']['followup']['actual_updates']:
        row=8+(int(period[:4])-1997)*12+int(period[-2:])
        check(at(op,'Monthly',row,column_index_from_string(key)),new,period+' '+key,1e-6)
    for period,*vals in d['prior']['rolling']:
        row=8+(int(period[:4])-1997)*12+int(period[-2:])
        for q,value in enumerate(vals):
            sheet='% of GDP' if q<3 else 'Fiscal Impulse'
            check(at(op,sheet,row,[3,8,11][q%3])*(100 if q<3 else 1),value,period+' '+sheet,1e-6)
    for j in [3,7]:check(at(op,'Monthly',367,j),None,f'Nov. 2026 pending {j}')
    for i in range(6,14):
        for j in (3,4):
            check(at(op,'Audit',i,j),0,f'Audit {i} {j}',2e-6)
    driver=json.loads((out/'excel_driver_test.json').read_text())
    for i,(j,row) in enumerate([(5,32),(6,32),(6,51)]):
        check(driver['before'][i],at(op,'Annual Comparison',row,j),'Pre-shock value')
        check(driver['bumped'][i]-driver['before'][i],
              100/d['policy']['years']['2027']['gdp'] if i else 0,'RGPS sensitivity',1e-10)
        check(driver['reset'][i],driver['before'][i],'Reversibility of calibration',1e-10)
    with ZipFile(out/OPS) as z:
        n=sum(z.read(name).count(b'<x:f>') for name in z.namelist() if name.startswith('xl/worksheets/'))
        require(n>0,'Missing tracker formulas')
    return {'excel_values_checked':checked,'tracker_formulas':n,'native_exhibits':chart_count}


def build(input_dir,output_dir,legacy_dir):
    data,out,legacy=map(lambda d:Path(d).resolve(),(input_dir,output_dir,legacy_dir))
    d=inputs(data,out,legacy)
    node=os.environ.get('CODEX_PRIMARY_RUNTIME_NODE') or shutil.which('node')
    modules=os.environ.get('CODEX_PRIMARY_RUNTIME_NODE_MODULES') or str(Path(__file__).resolve().parent/'node_modules')
    with tempfile.TemporaryDirectory(prefix='fiscal-books-') as tmp:
        work=Path(tmp)
        (work/'node_modules').symlink_to(Path(modules).resolve(),target_is_directory=True)
        shutil.copy2(Path(__file__).with_suffix('.mjs'),work/'books.mjs')
        (work/'inputs.json').write_text(json.dumps(d,allow_nan=False))
        subprocess.run([node,'--max-old-space-size=5500','books.mjs',str(legacy/OPS)],check=True,cwd=work)
        for file in [OPS,CHARTS]:finish(work/file,out/file,d['exhibits'])
        shutil.copy2(work/'excel_driver_test.json',out/'excel_driver_test.json')
    result=verify(data,out,legacy)
    print('Excel checks',result)
    return result


if __name__=='__main__': build(*sys.argv[1:])
