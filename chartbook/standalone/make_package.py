"""Build distributable ZIP from committed official chartbook vintage (build-time only)."""
import argparse, hashlib, json, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--zip',type=Path,default=HERE/'dist/Brazil_Fiscal_Chartbook.zip');a=p.parse_args()
root=a.root.resolve();chart=root/'chartbook';out=a.zip.resolve()
state=json.loads((chart/'latest/state.json').read_text())
rtn=json.loads((root/'fiscal_refresh/state.json').read_text())
assert rtn['rtn_month']==state['rtn_period'] and rtn['workbook_sha256']==state['rtn_sha256'], 'RTN and chartbook cutoffs differ; wait for chartbook refresh'
src=root/rtn['source'];assert hashlib.sha256(src.read_bytes()).hexdigest()==state['rtn_sha256']
# Avoid repeated multi-megabyte commits when an upstream poll finds no source changes.
inputs=[HERE/f for f in ['refresh.py','README.md','requirements.txt','test_standalone.py','make_package.py']]
inputs += [chart/f for f in ['update_fiscal_chartbook.py','render_charts.py','validate_chartbook.py','mapping_registry.json','debt_factors.csv','expenditure_oneoffs.py','latest/debt_factors.csv','latest/event_registry.csv','latest/structural_expense_reference.csv']]
inputs += [root/'fiscal_integration/fiscal_event_registry.py']
assert hashlib.sha256((chart/'latest/event_registry.csv').read_bytes()).hexdigest()==state['event_registry_sha256']
assert hashlib.sha256((chart/'latest/structural_expense_reference.csv').read_bytes()).hexdigest()==state['structural_reference_sha256']
key=hashlib.sha256(json.dumps({'rtn':state['rtn_sha256'],'bcb':state['bcb_sha256'],'files':[hashlib.sha256(f.read_bytes()).hexdigest() for f in inputs]},sort_keys=True).encode()).hexdigest()
if out.exists():
    try:
        with zipfile.ZipFile(out) as z:
            manifest=json.loads(z.read('Brazil_Fiscal_Chartbook/PACKAGE_BUILD.json'))
            if manifest['build_key']==key and z.testzip() is None:
                print('Package already validated for identical source and code hashes:',out)
                sys.exit(0)
    except (KeyError,ValueError,zipfile.BadZipFile):pass
with tempfile.TemporaryDirectory() as tmp:
    t=Path(tmp);pkg=t/'Brazil_Fiscal_Chartbook';seed=pkg/'latest';seed.mkdir(parents=True)
    for f in ['refresh.py','README.md','requirements.txt','test_standalone.py']:shutil.copy2(HERE/f,pkg/f)
    for f in ['update_fiscal_chartbook.py','render_charts.py','validate_chartbook.py','mapping_registry.json','debt_factors.csv','expenditure_oneoffs.py']:shutil.copy2(chart/f,pkg/f)
    for f in ['event_registry.csv','structural_expense_reference.csv']:shutil.copy2(chart/'latest'/f,pkg/f)
    shutil.copy2(root/'fiscal_integration/fiscal_event_registry.py',pkg/'fiscal_event_registry.py')
    for f in ['state.json','BCB_raw.json','debt_factors.csv']:shutil.copy2(chart/'latest'/f,seed/f)
    shutil.copy2(src,seed/'RTN_raw.xlsx')
    subprocess.run([sys.executable,'refresh.py','--offline','--force','--asof',state['asof'],'--archive',str(t/'archive')],cwd=pkg,check=True)
    subprocess.run([sys.executable,'test_standalone.py'],cwd=pkg,check=True)
    check=[sys.executable,'validate_chartbook.py','latest/Brazil_Fiscal_Chartbook.xlsx']
    if state['rtn_period']==state['bcb_period']=='2026-11':check.append('--november-fixture')
    subprocess.run(check,cwd=pkg,check=True)
    # Try to bundle the official note for independent document audit; core workbook remains usable offline.
    sys.path.insert(0,str(pkg))
    import refresh
    try:
        pub=refresh.addm(refresh.dt.datetime.strptime(state['bcb_period'],'%Y-%m'),1).strftime('%Y%m')
        url=f'https://www.bcb.gov.br/content/estatisticas/hist_estatisticasfiscais/{pub}_Texto_de_estatisticas_fiscais.pdf'
        b=refresh.fetch(url);refresh.get_debt_row(b,state['bcb_period'],url)
        (seed/'BCB_press.pdf').write_bytes(b)
    except Exception as e:print('Official press PDF not bundled:',e)
    subprocess.run([sys.executable,'test_standalone.py'],cwd=pkg,check=True)
    (pkg/'PACKAGE_BUILD.json').write_text(json.dumps({'build_key':key,'rtn_period':state['rtn_period'],'bcb_period':state['bcb_period']},indent=2)+'\n')
    out.parent.mkdir(parents=True,exist_ok=True)
    temp=out.with_suffix('.tmp.zip')
    with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for f in sorted(pkg.rglob('*')):
            if f.is_file() and '__pycache__' not in f.parts:z.write(f,f.relative_to(t))
    with zipfile.ZipFile(temp) as z:assert z.testzip() is None
    temp.replace(out)
print('Package:',out,'SHA256:',hashlib.sha256(out.read_bytes()).hexdigest())
