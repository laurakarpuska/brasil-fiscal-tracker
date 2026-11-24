import argparse,csv,json,hashlib,pathlib,urllib.request,urllib.parse
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--download',action='store_true');a=p.parse_args();out=pathlib.Path(a.out);out.mkdir(parents=True,exist_ok=True)
 if a.download:
  raw=out/'raw';raw.mkdir(exist_ok=True);manifest=[]
  for slug in ['execucao-orcamentaria-e-financeira-da-divida-publica-federal-por-nd','emissoes-e-resgates-divida-publica-federal','estoque-da-divida-publica-federal']:
   url='https://www.tesourotransparente.gov.br/ckan/api/3/action/package_show?'+urllib.parse.urlencode({'id':slug})
   meta=json.load(urllib.request.urlopen(url,timeout=60));(raw/(slug+'.json')).write_text(json.dumps(meta,ensure_ascii=False),encoding='utf8')
   resources=[r for r in meta['result']['resources'] if r.get('format','').lower()=='csv']
   if not resources: raise RuntimeError('No CSV: '+slug)
   for r in resources:
    data=urllib.request.urlopen(r['url'],timeout=120).read();f=raw/(r['id']+'.csv');f.write_bytes(data);manifest.append({'dataset':slug,'url':r['url'],'file':f.name,'sha256':hashlib.sha256(data).hexdigest()})
   (raw/'manifest.json').write_text(json.dumps(manifest,indent=2))
 weights=[.516,.211,.236,.037];rates=[.115,.125,1.04*1.06-1,.05];assert abs(sum(weights)-1)<1e-9
 j27=10600*sum(w*r for w,r in zip(weights,rates))
 calendar=[156.4,30.7,584.7,142.6,155.6,1,141.2,29.8,504.4,110.4,24.2,.9]
 rows=[]
 for y,g,p,j,r in [(2025,12700,.4,880,1463.4),(2026,13667.1,.4,784.4+3*89.5,1588.8+125.4),(2027,14533.4,.6,j27,sum(calendar))]:
  cash=p+100*r/g;hybrid=cash+100*j/g
  rows.append(dict(year=y,gdp=g,primary_pct=p,interest_brl_bn=j,redemptions_brl_bn=r,interest_pct=100*j/g,redemptions_pct=100*r/g,cash_proxy_pct=cash,hybrid_proxy_pct=hybrid,status='provisional'))
 with (out/'scenario.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 print(json.dumps(rows,indent=2))
if __name__=='__main__':main()
