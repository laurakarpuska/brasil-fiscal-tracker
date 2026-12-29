"""Fetch official RTN CKAN workbook; archive release and evaluate frozen plan.
No new official month -> no change. If earlier history is revised with a new
release, records revisions in annual actualization instead of treating as errors.
"""
import argparse,hashlib,json,urllib.request,tempfile
from datetime import datetime,timezone
from pathlib import Path
from extract_rtn import read_rtn,write
from forecast import ROOT,load_hist,read_json,roundrow
from evaluate import evaluate

CATALOG='https://www.tesourotransparente.gov.br/ckan/api/3/action/package_show?id=resultado-do-tesouro-nacional'
def fetch(url):
 req=urllib.request.Request(url,headers={'User-Agent':'BrazilFiscalTracker/1.0'})
 with urllib.request.urlopen(req,timeout=90) as f:return f.read()
def main():
 p=argparse.ArgumentParser();p.add_argument('--xlsx',type=Path,help='Optional official local workbook (testing/manual fallback)');p.add_argument('--asof',default=datetime.now(timezone.utc).date().isoformat());p.add_argument('--release-root',type=Path);p.add_argument('--source');p.add_argument('--modified');args=p.parse_args()
 if args.xlsx:
  raw=args.xlsx.read_bytes();source=args.source or args.xlsx.name;modified=args.modified
 else:
  cat=json.loads(fetch(CATALOG))['result']
  res=next(x for x in cat['resources'] if 'Série Histórica - Mensal' in x['name'])
  source=res['url'];modified=res.get('last_modified');raw=fetch(source)
 sha=hashlib.sha256(raw).hexdigest()
 with tempfile.TemporaryDirectory() as tmp:
  file=Path(tmp)/'official.xlsx';file.write_bytes(raw);rows=read_rtn(file)
 last=rows[-1]['month']
 if last<='2026-10':print('Detailed RTN not yet updated:',last);return
 releases=args.release_root or ROOT/'releases';releases.mkdir(parents=True,exist_ok=True)
 if any(x.name.endswith(sha[:12]) for x in releases.iterdir()):print('Already archived:',last);return
 plan=load_hist(ROOT/'vintages/2026-12-29/monthly_plan.csv')
 actual={r['month']:r for r in rows}
 a=read_json(ROOT/'inputs/assumptions.json')
 per,yr=evaluate(plan,actual,args.asof,{2026:a['gdp_2026'],2027:a['gdp_2027']})
 dest=releases/f'{last}_{args.asof}_{sha[:12]}'
 # Build adjacent temporary location first; never leave partial release directory.
 with tempfile.TemporaryDirectory(dir=releases) as td:
  temp=Path(td)/'complete';temp.mkdir()
  write(temp/'official_actuals.csv',[r for r in rows if r['month']>='2026-01'])
  write(temp/'monthly_errors.csv',[roundrow(r) for r in per])
  write(temp/'annual_actualization.csv',[roundrow(r) for r in yr])
  candidate_file=ROOT/'audits/2026-12-29-2027-validation/monthly_candidate.csv'
  scored_candidate=False
  if candidate_file.exists():
   candidate=load_hist(candidate_file)
   if set(candidate)&set(actual):
    cp,cy=evaluate(candidate,actual,args.asof,{2026:a['gdp_2026'],2027:a['gdp_2027']},'2026-12-29-correction-candidate')
    write(temp/'candidate_monthly_errors.csv',[roundrow(r) for r in cp])
    write(temp/'candidate_annual_actualization.csv',[roundrow(r) for r in cy])
    scored_candidate=True
  (temp/'manifest.json').write_text(json.dumps({'asof':args.asof,'latest_rtn_month':last,'source':source,'source_modified':modified,'workbook_sha256':sha,'forecast_vintage':'2026-12-29','correction_candidate_scored':scored_candidate},indent=2)+'\n')
  temp.rename(dest)
 print('Archived',dest)
if __name__=='__main__':main()
