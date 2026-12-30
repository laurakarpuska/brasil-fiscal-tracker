#!/usr/bin/env python3
"""Acquire official data into a new immutable-dated source snapshot.
A retrieval failure is recorded, not silently replaced with a previous download.
"""
import argparse, csv, collections, decimal, hashlib, json, pathlib, subprocess
from urllib.request import Request,urlopen
from concurrent.futures import ThreadPoolExecutor
ROOT=pathlib.Path(__file__).resolve().parent
def fetch(dest,name,url):
    p=dest/name
    try:
        h=hashlib.sha256(); size=0
        with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=180) as resp,p.with_suffix(p.suffix+'.partial').open('wb') as f:
            while b:=resp.read(1024*1024):f.write(b);h.update(b);size+=len(b)
        p.with_suffix(p.suffix+'.partial').replace(p)
        return dict(url=url,status='retrieved',bytes=size,sha256=h.hexdigest())
    except Exception as e:
        p.with_suffix(p.suffix+'.partial').unlink(missing_ok=True)
        return dict(url=url,status='failed',error=str(e))
def aggregate_bndes(path,out):
    totals=collections.defaultdict(decimal.Decimal);n=collections.Counter()
    with path.open(encoding='latin-1',newline='') as f:
        for r in csv.DictReader(f,delimiter=';'):
            k=f"{int(r['ano']):04}-{int(r['mes']):02}"
            totals[k]+=decimal.Decimal(r['desembolsos_reais'].strip().replace(',','.'));n[k]+=1
    with out.open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['period','disbursement_brl_mn','source_rows'])
        for k in sorted(totals):w.writerow([k,totals[k]/1000000,n[k]])
def main():
    p=argparse.ArgumentParser();p.add_argument('--snapshot',required=True);p.add_argument('--as-of',required=True);a=p.parse_args();dest=pathlib.Path(a.snapshot)
    # Never use an existing snapshot as live output, even after failure.
    dest.mkdir(parents=True,exist_ok=False)
    seed=json.loads((ROOT/'config/source_urls.json').read_text())
    # Official RTN URL always discovered from CKAN. RPF/RFB/IFI reports use dated
    # configured URLs, which must be updated when a new release appears.
    year=int(a.as_of[:4]);seed['anp_2026.csv']=seed['anp_2026.csv'].replace('2026',str(year))
    manifest={}
    with ThreadPoolExecutor(max_workers=6) as pool:
        for k,result in zip(seed,pool.map(lambda kv:fetch(dest,*kv),seed.items())):manifest[k]=result
    if manifest['rtn_meta.json']['status']=='retrieved':
        url=json.loads((dest/'rtn_meta.json').read_text())['result']['url'];manifest['rtn.xlsx']=fetch(dest,'rtn.xlsx',url)
    if manifest.get('bndes_monthly.csv',{}).get('status')=='retrieved':
        try:aggregate_bndes(dest/'bndes_monthly.csv',dest/'bndes_totals.csv')
        except Exception as e:manifest['bndes_aggregation']={'status':'failed','error':str(e)}
    for name in ('rpf','ifi','rfb'):
        if manifest.get(name+'.pdf',{}).get('status')=='retrieved':
            try:subprocess.run(['pdftotext','-layout',str(dest/(name+'.pdf')),str(dest/(name+'.txt'))],check=True)
            except Exception as e:manifest[name+'_text']={'status':'failed','error':str(e)}
    (dest/'retrieval.json').write_text(json.dumps(manifest,indent=2))
if __name__=='__main__':main()
