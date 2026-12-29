"""Fast, immutable RTN intake: official discovery or explicit local original.
No forecast, no previous-vintage fallback, no month inferred from filename.
"""
import argparse,csv,datetime as dt,hashlib,json,re,shutil,subprocess,tempfile
from pathlib import Path
from urllib.parse import urljoin,urlparse
from urllib.request import Request,urlopen
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from openpyxl import load_workbook
from run import rtn,sha
ROOT=Path(__file__).resolve().parent
DOMAIN='https://www.tesourotransparente.gov.br'
RESOURCE=DOMAIN+'/ckan/api/3/action/resource_show?id=527ccdb1-3059-42f3-bf23-b5e3ab4c6dc6'
PACKAGE=DOMAIN+'/ckan/api/3/action/package_show?id=resultado-do-tesouro-nacional'
PUBLICATION=DOMAIN+'/publicacoes/boletim-do-resultado-do-tesouro-nacional-rtn'
MONTHS='janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split()
SHORT='jan fev mar abr mai jun jul ago set out nov dez'.split()
def target_for(asof):
    return (dt.date.fromisoformat(asof).replace(day=1)-dt.timedelta(days=1)).strftime('%Y-%m')
def get(url):
    with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0','Cache-Control':'no-cache'}),timeout=15) as r:return r.read(),r.geturl()
class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=[]
    def handle_starttag(self,t,a):
        if t=='a':self.links.extend(v for k,v in a if k=='href')
def allowed(url):
    host=urlparse(url).hostname or ''
    return host.endswith('.tesouro.gov.br') or host.endswith('.tesourotransparente.gov.br') or host in ('www.gov.br','tesourotransparente.gov.br')
def validate(path,target):
    result=rtn(path); latest=max(result['AX'])
    if latest!=target:raise ValueError(f'Expected {target}, workbook covers {latest}')
    required=('AQ','AV','E','AW','AX','AP','BK','BD','BE','BF','CS','AR','AS','AT','AU')
    if any(target not in result[c] for c in required):raise ValueError('Required current month missing')
    residuals={}
    for key,cols,sgn in [('Net revenues',['AQ','AV','E'],[1,-1,-1]),('Primary expenditure',['BD','BE','BF','CS','AW'],[1,1,1,1,-1]),('Primary balance',['E','AW','AX'],[1,-1,-1]),('Gross revenues',['AR','AS','AT','AU','AQ'],[1,1,1,1,-1]),('Below-line bridge',['AX','AY','AZ','BA'],[1,1,1,-1])]:
        common=set.intersection(*(set(result[c]) for c in cols))
        resid=max(abs(sum(sign*result[c][period] for sign,c in zip(sgn,cols))) for period in common)
        if resid>1e-5:raise ValueError(f'{key} identity residual {resid}')
        residuals[key]=resid
    return result,residuals
def discover(target,log):
    y,m=map(int,target.split('-')); label=SHORT[m-1]+str(y)[2:]; slug=MONTHS[m-1].replace('ç','c')
    pages=[RESOURCE,PACKAGE,PUBLICATION,PUBLICATION+f'/{y}/{m}',PUBLICATION+f'/{y}/{slug}']
    urls=set()
    def page(url):
        try:
            raw,actual=get(url)
            if 'api/3/action/' in url:
                r=json.loads(raw)['result'];found=[r.get('url','')]+[x.get('url','') for x in r.get('resources',[])]
            else:
                p=Links();p.feed(raw.decode('utf-8',errors='replace'));found=[urljoin(actual,x) for x in p.links]
            return [u for u in found if allowed(u) and ('serie' in u.lower() or 'histor' in u.lower()) and '.xlsx' in u.lower()],dict(url=url,status='retrieved')
        except Exception as e:return [],dict(url=url,status='failed',error=str(e))
    with ThreadPoolExecutor(max_workers=5) as pool:
        for u,rec in pool.map(page,pages):urls.update(u);log.append(rec)
    # Candidate spelling is not evidence; each retrieved file must pass content validation.
    for url in list(urls):
        for stem in ('seriehistorica','serie_historica'):
            candidate=re.sub(r'serie_?historica[a-z]{3}\d{2}',stem+label,url,flags=re.I)
            if allowed(candidate):urls.add(candidate)
    return sorted(urls,key=lambda x:(label not in x.replace('_','').lower(),x))
def ingest(dest,target,local=None,pdfs=(),previous=None,source_url=None):
    dest.mkdir(parents=True,exist_ok=False);log=[];manifest={'target':target,'status':'FAILED','attempts':log}
    out=dest/'rtn.xlsx'
    try:
        if local:
            shutil.copyfile(local,out);origin=source_url or 'User-provided official RTN original: '+Path(local).name
            series,resid=validate(out,target)
        else:
            for url in discover(target,log):
                try:
                    data,actual=get(url)
                    if not allowed(actual):raise ValueError('Non-official redirect')
                    out.write_bytes(data);series,resid=validate(out,target);origin=actual
                    log.append(dict(url=url,status='accepted',sha256=sha(out)));break
                except Exception as e:
                    log.append(dict(url=url,status='rejected',error=str(e)));out.unlink(missing_ok=True)
            else:raise ValueError('No official workbook with required content month. Supply the official XLSX; never reuse stale bytes.')
        manifest.update(status='VERIFIED',latest=max(series['AX']),url=origin,sha256=sha(out),bytes=out.stat().st_size,identity_residuals_brl_mn=resid)
        # All literal nominal RTN detail rows by table, rubric and month. Duplicate keys fail.
        w=load_workbook(out,read_only=True,data_only=True)
        with (dest/'detail.csv').open('w',newline='') as f:
            wr=csv.writer(f);wr.writerow(['table','rubric','month','BRL mn']);seen=set()
            for sheet in ('1.1','1.2'):
                rows=list(w[sheet].values)
                for r in rows[5:]:
                    if not isinstance(r[0],str) or not re.match(r'^\d',r[0]):continue
                    for d,v in zip(rows[4],r):
                        if not isinstance(d,dt.datetime) or not isinstance(v,(float,int)):continue
                        k=(sheet,r[0],d.strftime('%Y-%m'))
                        if k in seen:raise ValueError('Duplicate RTN detail '+str(k))
                        seen.add(k);wr.writerow([*k,v])
        w.close();manifest['detail_rows']=len(seen)
        if previous:
            old=rtn(previous)
            with (dest/'revisions.csv').open('w',newline='') as f:
                wr=csv.writer(f);wr.writerow(['Series','Month','Prior BRL mn','Current BRL mn','Change BRL mn'])
                for k,ser in series.items():
                    for p,v in sorted(ser.items()):
                        if p in old[k] and abs(v-old[k][p])>1e-5:wr.writerow([k,p,old[k][p],v,v-old[k][p]])
            manifest['previous_sha256']=sha(previous)
        manifest['pdfs']=[]
        for p in pdfs:
            p=Path(p); destpdf=dest/p.name;shutil.copyfile(p,destpdf)
            txt=destpdf.with_suffix('.txt');subprocess.run(['pdftotext','-layout',str(destpdf),str(txt)],check=True)
            raw=txt.read_text();y,m=map(int,target.split('-'))
            if str(y) not in raw[:2500] or MONTHS[m-1].casefold() not in raw[:2500].casefold():raise ValueError('PDF vintage mismatches workbook: '+p.name)
            manifest['pdfs'].append(dict(name=p.name,sha256=sha(destpdf),bytes=destpdf.stat().st_size,source='User-provided official RTN original'))
    except Exception as e:
        manifest.update(status='FAILED',error=str(e));raise
    finally:(dest/'manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
    return manifest
def verified(path,target):
    m=json.loads((path/'manifest.json').read_text())
    if m['status']!='VERIFIED' or m['target']!=target or sha(path/'rtn.xlsx')!=m['sha256']:raise ValueError('Invalid RTN release manifest')
    return validate(path/'rtn.xlsx',target)[0],m
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--as-of',required=True);p.add_argument('--out',required=True,type=Path);p.add_argument('--xlsx',type=Path);p.add_argument('--pdf',action='append',default=[]);p.add_argument('--previous',type=Path);p.add_argument('--source-url')
    a=p.parse_args();m=ingest(a.out,target_for(a.as_of),a.xlsx,a.pdf,a.previous,a.source_url)
    print('RTN VERIFIED',m['latest'],m['detail_rows'],'detail cells; SHA256',m['sha256'])
