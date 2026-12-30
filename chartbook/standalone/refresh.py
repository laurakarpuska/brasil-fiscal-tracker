"""Standalone fiscal chartbook: official Treasury and BCB, no repository or forecasts."""
import argparse,csv,datetime as dt,io,json,re,shutil,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from pypdf import PdfReader
from update_fiscal_chartbook import load_bcb,load_rtn,period,sha,fetch,build,addm,rtn_link,SGS,BASE,memo_view,fingerprint,REGISTRY
from render_charts import render
HERE=Path(__file__).resolve().parent
SEED=HERE/'latest'
def canonical(o):return json.dumps(o,sort_keys=True,separators=(',',':')).encode()
def readcsv(p):
    with p.open(encoding='utf-8',newline='') as f:return list(csv.reader(f))
def landing(month):
    return f'https://www.tesourotransparente.gov.br/publicacoes/boletim-resultado-do-tesouro-nacional-rtn/{month[:4]}/{month[5:]}'
def get_debt_row(pdf,month,url):
    t=' '.join(' '.join((p.extract_text() or '').split()) for p in PdfReader(io.BytesIO(pdf)).pages[:5])
    # Only gross debt YTD paragraph. Require all reported terms; do not infer missing ones.
    block=re.split(r'3\.\s*Elasticidades',t,flags=re.I)[0]
    # Confirm the reference month in the gross-debt text before assigning the PDF to a vintage.
    section=re.search(r'\bA DBGG\s*[–—-].*?(?=\bNo ano,)',block,re.I)
    if not section:raise ValueError('No identifiable gross-debt section')
    months='janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()
    y,m=month.split('-')
    expected=months[int(m)-1]
    section_text=re.sub(r'(?<=\d)\s+(?=\d)','',section.group(0))
    if not re.search(r'\bem '+expected+r' de '+y+r'\b',section_text,re.I):
        raise ValueError(f'BCB PDF does not confirm reference month {month}')
    block=block[section.end():]
    num=r'([−-]?\d+,\d+)'
    def v(pattern,s):
        m=re.search(pattern,s,re.I)
        if not m:raise ValueError('No explicit BCB factor: '+pattern)
        return float(m.group(1).replace('−','-').replace(',','.'))
    matches=list(re.finditer(r'No ano,\s*o (aumento|crescimento|acréscimo|decréscimo|recuo) de '+num+r'\s*p\.p\..{0,650}',block,re.I))
    if not matches:raise ValueError('No gross debt YTD paragraph')
    m=matches[-1];s=m.group(0);change=float(m.group(2).replace(',','.').replace('−','-'))
    if m.group(1).lower() in ('decréscimo','recuo'):change=-abs(change)
    interest=v(r'juros nominais\s*\(\s*'+num,s)
    issue=v(r'(?:emissões|resgates) líquid[ao]s de dívida\s*\(\s*'+num,s)
    if 'resgates líquidos de dívida' in s.lower():issue=-abs(issue)
    gdp=v(r'(?:crescimento|variação|redução) do PIB nominal\s*\(\s*'+num,s)
    return [month,'YTD','DBGG',str(interest),str(issue),'','','','',str(gdp),str(change),url]

def get_rtn(a,baseline,state,tmp,registry):
    """Probe official reference-month pages, never treat an older source as a new release."""
    cached=baseline/'RTN_raw.xlsx'
    def checked(path,expected=None):
        dates,labels,raw=load_rtn(path,registry);m=period(dates[-1])
        if expected and m!=expected:raise ValueError(f'RTN reference month {m}, expected {expected}')
        if m> a.asof[:7] or m<state.get('rtn_period',''):raise ValueError('RTN cutoff outside permitted vintage')
        return path,dates,labels,raw,m
    if a.rtn_file:
        p,dates,labels,raw,m=checked(a.rtn_file,a.rtn_period)
        return p,dates,labels,raw,m,landing(m),'manual official file',True
    if not a.offline and a.source in ('both','rtn'):
        current=dt.datetime.fromisoformat(a.asof).replace(day=1)
        months=[a.rtn_period] if a.rtn_period else [period(addm(current,-i)) for i in range(1,5)]
        for m in months:
            if m<state.get('rtn_period',''):continue
            try:
                url=rtn_link(m);p=tmp/'downloaded_rtn.xlsx';p.write_bytes(fetch(url))
                p,dates,labels,raw,m=checked(p,m)
                return p,dates,labels,raw,m,url,'live official RTN',True
            except Exception as e:print(f'RTN {m}: {type(e).__name__}: {e}',flush=True)
    if not cached.exists():raise ValueError('RTN unavailable and no validated local source; provide --rtn-file')
    if sha(cached.read_bytes())!=state.get('rtn_sha256'):raise ValueError('Cached RTN hash mismatch')
    p,dates,labels,raw,m=checked(cached,state.get('rtn_period'))
    return p,dates,labels,raw,m,state.get('rtn_url',landing(m)),'cached official RTN',a.offline or a.source=='bcb'
def get_bcb(a,baseline,state):
    def checked(raw):
        values,end=load_bcb(raw);m=period(end)
        if m> a.asof[:7] or m<state.get('bcb_period',''):raise ValueError('BCB cutoff outside permitted vintage')
        return raw,values,end,m
    if a.bcb_json:
        raw,values,end,m=checked(json.loads(a.bcb_json.read_text(encoding='utf-8')))
        return raw,values,end,m,'manual official file',True
    if not a.offline and a.source in ('both','bcb'):
        try:
            date=dt.date.fromisoformat(a.asof).strftime('%d/%m/%Y')
            with ThreadPoolExecutor(max_workers=4) as ex:
                raw=dict(zip(map(str,SGS),ex.map(lambda c:json.loads(fetch(BASE.format(c,date))),SGS)))
            raw,values,end,m=checked(raw)
            return raw,values,end,m,'live official BCB SGS',True
        except Exception as e:print('BCB live unavailable or incomplete:',e,flush=True)
    raw=json.loads((baseline/'BCB_raw.json').read_text(encoding='utf-8'))
    if sha(canonical(raw))!=state.get('bcb_sha256'):raise ValueError('Cached BCB hash mismatch')
    raw,values,end,m=checked(raw)
    return raw,values,end,m,'cached official BCB SGS',a.offline or a.source=='rtn'
def snapshot(path,archive):
    """Keep the full previously validated output, keyed by source and calculation vintage."""
    if not (path/'state.json').exists():return
    s=json.loads((path/'state.json').read_text(encoding='utf-8'))
    key=f"{s['rtn_period']}_{s['bcb_period']}_{s['rtn_sha256'][:12]}_{s['bcb_sha256'][:12]}_{s.get('chartbook_code_sha256','seed')[:12]}_{s.get('debt_ledger_sha256','seed')[:12]}"
    dest=archive/key
    if not dest.exists():
        archive.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=archive) as d:
            stage=Path(d)/'snapshot';shutil.copytree(path,stage);stage.rename(dest)
def publish(stage,out):
    # Same filesystem; replace whole validated release with rollback if rename fails (e.g. Excel open).
    backup=out.with_name(out.name+'.previous')
    if backup.exists():raise RuntimeError(f'Previous interrupted publication exists: {backup}. Inspect before retrying.')
    if out.exists():out.rename(backup)
    try:stage.rename(out)
    except Exception:
        if backup.exists():backup.rename(out)
        raise
    if backup.exists():shutil.rmtree(backup)
def refresh(a):
    out=a.output.resolve();archive=a.archive.resolve()
    if out==archive or out in archive.parents or archive in out.parents:raise ValueError('Output and vintage archive must be separate directories')
    if not re.fullmatch(r'\d{4}-(0[1-9]|1[0-2])',a.rtn_period or '2000-01'):raise ValueError('--rtn-period must be YYYY-MM')
    dt.date.fromisoformat(a.asof)
    baseline=out if (out/'state.json').exists() else SEED
    state=json.loads((baseline/'state.json').read_text(encoding='utf-8')) if (baseline/'state.json').exists() else {}
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as d:
        tmp=Path(d);stage=tmp/'release';stage.mkdir()
        registry=json.loads((HERE/'mapping_registry.json').read_text(encoding='utf-8'))
        rtn,dates,labels,raw,rm,url,r_origin,r_ok=get_rtn(a,baseline,state,tmp,registry)
        bb,bcb,end,bm,b_origin,b_ok=get_bcb(a,baseline,state)
        rh=sha(rtn.read_bytes());bh=sha(canonical(bb))
        ledger=readcsv(HERE/'debt_factors.csv');rows={tuple(r[:3]):r for r in ledger[1:]}
        if (baseline/'debt_factors.csv').exists():
            for r in readcsv(baseline/'debt_factors.csv')[1:]:rows[tuple(r[:3])]=r
        if a.press_pdf or (not a.offline and a.source in ('both','bcb') and b_ok and ((bm,'YTD','DBGG') not in rows or state.get('bcb_sha256')!=bh)):
            pub=addm(end,1).strftime('%Y%m')
            press=f'https://www.bcb.gov.br/content/estatisticas/hist_estatisticasfiscais/{pub}_Texto_de_estatisticas_fiscais.pdf'
            try:
                pdf=a.press_pdf.read_bytes() if a.press_pdf else fetch(press)
                r=get_debt_row(pdf,bm,press)
                (stage/'BCB_press.pdf').write_bytes(pdf)
                rows[tuple(r[:3])]=r
            except Exception as e:
                if a.press_pdf:raise ValueError('Supplied BCB PDF could not be validated') from e
                print('WARNING: official debt factors not updated; previous identified period retained:',e)
        if not (stage/'BCB_press.pdf').exists() and (baseline/'BCB_press.pdf').exists():
            shutil.copyfile(baseline/'BCB_press.pdf',stage/'BCB_press.pdf')
        bridge=sorted(rows.values(),key=lambda r:(r[0],r[1],r[2]));dm=max(r[0] for r in bridge if r[1:3]==['YTD','DBGG'] and r[0]<=bm)
        code_hash=sha(b''.join((HERE/p).read_bytes() for p in ['refresh.py','render_charts.py','update_fiscal_chartbook.py','validate_chartbook.py','mapping_registry.json','debt_factors.csv','expenditure_oneoffs.py','requirements.txt'])+(REGISTRY.parent/'fiscal_event_registry.py').read_bytes())
        manifest={'rtn_period':rm,'bcb_period':bm,'asof':a.asof,'rtn_url':url,'rtn_sha256':rh,'bcb_sha256':bh,'rtn_origin':r_origin,'bcb_origin':b_origin,
            'debt_factors_period':dm,'debt_factors_current':dm==bm,'chartbook_code_sha256':code_hash,'debt_ledger_sha256':sha(canonical(bridge)),
            'event_registry_sha256':fingerprint(),'structural_reference_sha256':sha((HERE/'structural_expense_reference.csv').read_bytes()),'requested_source':a.source,'house_forecasts':'UNCHANGED','source_status':'OFFLINE' if a.offline else 'OK' if r_ok and b_ok else 'PARTIAL: cached source retained','validation':'PASS'}
        identity=['rtn_sha256','bcb_sha256','debt_ledger_sha256','chartbook_code_sha256','event_registry_sha256','structural_reference_sha256']
        print(f"RTN {rm} ({r_origin}); BCB {bm} ({b_origin}); debt factors {dm}",flush=True)
        if not a.force and (out/'Brazil_Fiscal_Chartbook.xlsx').exists() and all(state.get(k)==manifest[k] for k in identity):
            print('No source/calculation changes; existing validated workbook retained.',flush=True)
        else:
            book=stage/'Brazil_Fiscal_Chartbook.xlsx'
            build(book,dates,labels,raw,bcb,end,a.asof,url,manifest,memo_view(),bridge)
            subprocess.run([sys.executable,str(HERE/'validate_chartbook.py'),str(book)],check=True)
            render(book,stage/'figures')
            assert len(list((stage/'figures').glob('*.csv')))==10
            shutil.copy2(REGISTRY,stage/'event_registry.csv');shutil.copy2(HERE/'structural_expense_reference.csv',stage/'structural_expense_reference.csv');shutil.copyfile(rtn,stage/'RTN_raw.xlsx');(stage/'BCB_raw.json').write_bytes(canonical(bb))
            with (stage/'debt_factors.csv').open('w',newline='',encoding='utf-8') as f:csv.writer(f).writerows([ledger[0],*bridge])
            (stage/'state.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
            if out.exists():snapshot(out,archive)
            publish(stage,out)
            snapshot(out,archive)
            print('PASS:',out/'Brazil_Fiscal_Chartbook.xlsx',flush=True)
        # Keep the check result separately from the last successfully built release manifest.
        status=out/'last_check.json'
        status.write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
        if not (r_ok and b_ok):
            print('WARNING: One or both live sources could not be validated. Cached data retained for that source; retry or use official local files.',flush=True)
            return 2
        if dm!=bm:
            print('WARNING: debt factors are from an older month; verify BCB press note or supply --press-pdf.',flush=True)
            return 3
        return 0
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--offline',action='store_true',help='Rebuild using packaged or last validated local sources only; no internet')
    p.add_argument('--source',choices=['both','rtn','bcb'],default='both',help='Fetch independently; retain the other validated official snapshot')
    p.add_argument('--force',action='store_true',help='Rebuild even if source and code hashes unchanged')
    p.add_argument('--rtn-file',type=Path);p.add_argument('--bcb-json',type=Path);p.add_argument('--press-pdf',type=Path);p.add_argument('--rtn-period')
    p.add_argument('--asof',default=dt.date.today().isoformat());p.add_argument('--output',type=Path,default=SEED);p.add_argument('--archive',type=Path,default=HERE/'vintages')
    a=p.parse_args()
    lock=a.output.resolve().with_name(a.output.resolve().name+'.lock')
    lock.parent.mkdir(parents=True,exist_ok=True)
    try:
        lock.mkdir()
    except FileExistsError:
        sys.exit(f'Another refresh may be running: {lock}. Remove only after confirming no process is active.')
    try:sys.exit(refresh(a))
    finally:lock.rmdir()
