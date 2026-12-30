"""Read-only integration with validated RTN and BCB pipelines; publish only chartbook/latest."""
import argparse,csv,datetime as dt,hashlib,io,json,re,shutil,subprocess,sys,tempfile
from pathlib import Path
from pypdf import PdfReader
from update_fiscal_chartbook import load_bcb,load_rtn,period,sha,fetch,build,addm,memo_view,fingerprint,REGISTRY
from render_charts import render
from expenditure_oneoffs import export as export_structural
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
def canonical(o):return json.dumps(o,sort_keys=True,separators=(',',':')).encode()
def get_debt_row(pdf,month,url):
    t=' '.join(' '.join((p.extract_text() or '').split()) for p in PdfReader(io.BytesIO(pdf)).pages[:5])
    # Only gross debt YTD paragraph. Require all reported terms; do not infer missing ones.
    block=re.split(r'3\.\s*Elasticidades',t,flags=re.I)[0]
    candidates=re.findall(r'No ano,\s*o (?:aumento|crescimento|acréscimo|decréscimo|recuo) de [^.]+?p\.p\..*?(?=\s{0,1}(?:\d+\.\s|$))',block,re.I)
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
def refresh(a):
    out=a.output;prev=json.loads((out/'state.json').read_text()) if (out/'state.json').exists() else {}
    if a.rtn_file:rtn=a.rtn_file; rstate={}
    else:
        rstate=json.loads((ROOT/'fiscal_refresh/state.json').read_text());rtn=ROOT/rstate['source']
        assert sha(rtn.read_bytes())==rstate['workbook_sha256'],'RTN archive hash mismatch'
    rtndates,labels,raw=load_rtn(rtn,json.loads((HERE/'mapping_registry.json').read_text()));rm=period(rtndates[-1]);rh=sha(rtn.read_bytes())
    if rstate:assert rm==rstate['rtn_month']
    assert rm>=prev.get('rtn_period',''),'RTN regression'
    options=[]
    def add(raw,origin):
        b,e=load_bcb(raw);options.append((period(e),raw,origin,b,e))
    if a.bcb_json:add(json.loads(a.bcb_json.read_text()),'explicit official vintage')
    else:
        state=json.loads((ROOT/'public_sector/state.json').read_text())
        assert state['validation']=='PASS'
        path=ROOT/'public_sector/releases'/f"{state['month']}_{state['sha256'][:12]}"/'raw_sgs.json'
        archive=json.loads(path.read_text())
        sys.path.insert(0,str(ROOT/'public_sector'))
        from refresh import acquire,convert,validate
        converted=convert(archive,a.asof);validate(converted)
        assert sha(canonical(converted))==state['sha256'],'BCB archive hash mismatch'
        add(archive,'validated BCB tracker')
        if (out/'BCB_raw.json').exists():add(json.loads((out/'BCB_raw.json').read_text()),'previous validated chartbook')
        try:add(acquire(a.asof),'live official BCB SGS')
        except Exception as e:print('Live BCB unavailable or incomplete:',e)
    bm,bb,origin,bcb,end=max(options,key=lambda x:(x[0],options.index(x)))
    assert bm>=prev.get('bcb_period',''),'BCB regression'
    # If a matching live release is available, its revisions supersede the archived series.
    bh=sha(canonical(bb))
    def read(p):return list(csv.reader(p.open(encoding='utf-8',newline='')))
    ledger=read(HERE/'debt_factors.csv');rows={tuple(r[:3]):r for r in ledger[1:]}
    if (out/'debt_factors.csv').exists():
        for r in read(out/'debt_factors.csv')[1:]:rows[tuple(r[:3])]=r
    if (bm,'YTD','DBGG') not in rows or a.press_pdf or (prev and prev.get('bcb_sha256')!=bh):
        publication=addm(end,1).strftime('%Y%m')
        url=f'https://www.bcb.gov.br/content/estatisticas/hist_estatisticasfiscais/{publication}_Texto_de_estatisticas_fiscais.pdf'
        try:
            r=get_debt_row(a.press_pdf.read_bytes() if a.press_pdf else fetch(url),bm,url)
            rows[tuple(r[:3])]=r
        except Exception as e:print('::warning::Official debt factor chart not refreshed; previous vintage retained:',e)
    bridge=sorted(rows.values(),key=lambda r:(r[0],r[1],r[2]));dm=max(r[0] for r in bridge if r[1:3]==['YTD','DBGG'] and r[0]<=bm)
    structural_path=a.structural_workbook or ROOT/'fiscal_impulse/monthly/Brasil_Impulso_Fiscal_12m.xlsx'
    # Official production always requires its live structural workbook; local fixtures may pass it explicitly.
    if not structural_path.exists():raise FileNotFoundError('Structural workbook missing; supply --structural-workbook')
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as d:
        ref=Path(d)/'structural.csv';export_structural(structural_path,ref,rtndates[-1]);reference=ref.read_bytes()
    code_hash=sha(b''.join((HERE/p).read_bytes() for p in ['refresh.py','render_charts.py','update_fiscal_chartbook.py','validate_chartbook.py','mapping_registry.json','debt_factors.csv','expenditure_oneoffs.py','requirements.txt'])+(REGISTRY.parent/'fiscal_event_registry.py').read_bytes())
    manifest={'rtn_period':rm,'bcb_period':bm,'rtn_sha256':rh,'bcb_sha256':bh,'debt_factors_period':dm,'debt_factors_current':dm==bm,'chartbook_code_sha256':code_hash,'debt_ledger_sha256':sha(canonical(bridge)),'rtn_url':f'https://www.tesourotransparente.gov.br/publicacoes/boletim-resultado-do-tesouro-nacional-rtn/{rm[:4]}/{rm[5:]}','asof':a.asof,'bcb_origin':origin,'house_forecasts':'UNCHANGED','event_registry_sha256':fingerprint(),'structural_reference_sha256':sha(reference)}
    identity=['rtn_sha256','bcb_sha256','debt_ledger_sha256','chartbook_code_sha256','event_registry_sha256','structural_reference_sha256']
    if all(prev.get(k)==manifest[k] for k in identity):print('No source or chartbook changes');return
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        tmp=Path(tmp);book=tmp/'Brazil_Fiscal_Chartbook.xlsx'
        events=memo_view();ref=tmp/'structural_expense_reference.csv';ref.write_bytes(reference)
        shutil.copy2(REGISTRY,tmp/'event_registry.csv')
        build(book,rtndates,labels,raw,bcb,end,a.asof,manifest['rtn_url'],manifest,events,bridge,structural_reference=ref)
        subprocess.run([sys.executable,str(HERE/'validate_chartbook.py'),str(book)],check=True)
        render(book,tmp/'figures')
        assert len(list((tmp/'figures').glob('*.csv')))==10
        (tmp/'BCB_raw.json').write_bytes(canonical(bb))
        with (tmp/'debt_factors.csv').open('w',newline='') as f:csv.writer(f).writerows([ledger[0],*bridge])
        (tmp/'state.json').write_text(json.dumps(manifest,indent=2)+'\n')
        out.mkdir(exist_ok=True,parents=True)
        for p in tmp.iterdir():
            target=out/p.name
            if p.is_dir():shutil.copytree(p,target,dirs_exist_ok=True)
            else:shutil.copy2(p,target)
    print('PASS',manifest)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--structural-workbook',type=Path);p.add_argument('--rtn-file',type=Path);p.add_argument('--bcb-json',type=Path);p.add_argument('--press-pdf',type=Path);p.add_argument('--asof',default=dt.date.today().isoformat());p.add_argument('--output',type=Path,default=HERE/'latest');refresh(p.parse_args())
