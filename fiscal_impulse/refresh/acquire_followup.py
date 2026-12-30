"""Acquire today's dated follow-up source vintage; never replace an existing snapshot."""
import argparse,json,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from acquire import fetch
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--snapshot',required=True)
    parser.add_argument('--sources',default=str(Path(__file__).parent/'config/followup_urls.json'))
    a=parser.parse_args();dest=Path(a.snapshot);dest.mkdir(parents=True,exist_ok=False)
    urls=json.loads(Path(a.sources).read_text())
    with ThreadPoolExecutor(max_workers=6) as pool:
        meta=dict(zip(urls,pool.map(lambda k:fetch(dest,k,urls[k]),urls)))
    (dest/'additional_retrieval.json').write_text(json.dumps(meta,indent=2))
    if any(x['status']!='retrieved' for x in meta.values()):raise SystemExit('Follow-up acquisition failed; see manifest. No old file substituted.')
    subprocess.run(['pdftotext','-layout',str(dest/'ipea_nov.pdf'),str(dest/'ipea_nov.txt')],check=True)
