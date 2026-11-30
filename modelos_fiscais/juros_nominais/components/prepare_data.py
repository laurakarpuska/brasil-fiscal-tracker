#!/usr/bin/env python3
"""Prepare signed BCB interest components, DLSP stocks and monthly macro data.

Default execution is offline: parse data/raw/Dlspindexp.xlsx, and use cached
sgs_<id>.json files when all eight are available. Otherwise preserve an existing
macro_monthly.csv. --refresh downloads all nine official inputs (at most four
concurrent requests, 30-second timeout each). Paths are relative to this script.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import argparse
import hashlib
import json
import urllib.parse
import urllib.request
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
WORKBOOK_URL = 'https://www.bcb.gov.br/content/estatisticas/Documents/Tabelas_especiais/Dlspindexp.xlsx'
SERIES = {4189:'selic_pct_pa',13522:'ipca_12m_pct',3696:'usdbrl',4382:'nominal_gdp_12m_brl_mn',4616:'interest_brl_mn',5760:'interest_12m_pct_gdp_official',433:'ipca_monthly_pct',4390:'selic_monthly_pct'}
MONTHS = {'jan':1,'fev':2,'mar':3,'abr':4,'mai':5,'jun':6,'jul':7,'ago':8,'set':9,'out':10,'nov':11,'dez':12,'dec':12}
BASE_COLUMNS = {2:'fx_domestic',3:'fx_external',5:'igpm',6:'igpdi',7:'ipca',9:'selic',10:'tr',11:'tjlp_tlp'}


def monthly(frame, label):
    index = pd.PeriodIndex(frame['month'],freq='M')
    if index.has_duplicates or not index.is_monotonic_increasing or (len(index)>1 and not np.all(np.diff(index.asi8)==1)):
        raise ValueError(f'{label}: dates must be unique, sorted and monthly without gaps')


def parse_sheet(path, sheet, extra):
    raw = pd.read_excel(path,sheet_name=sheet,header=None)
    rows=[]; year=None
    for _,row in raw.iterrows():
        try:
            value=float(row.iloc[0])
            if value.is_integer() and 1990<=value<=2100:
                year=int(value)
        except (ValueError,TypeError):
            pass
        month=MONTHS.get(str(row.iloc[1]).strip().lower()[:3])
        if year is not None and month is not None:
            item={'month':f'{year:04d}-{month:02d}'}
            for i,name in {**BASE_COLUMNS,**extra}.items():
                item[name]=float(row.iloc[i])
            rows.append(item)
    frame=pd.DataFrame(rows)
    if frame.empty:
        raise ValueError(f'{sheet}: no observations parsed; inspect source schema')
    monthly(frame,sheet)
    numeric=frame.drop(columns='month')
    if not np.isfinite(numeric.to_numpy()).all():
        raise ValueError(f'{sheet}: missing/nonfinite values')
    gap=frame.drop(columns=['month','total']).sum(axis=1)-frame['total']
    if gap.abs().max()>0.1:
        raise ValueError(f'{sheet}: component identity failed')
    return frame,float(gap.abs().max())


def series_url(series_id, end):
    query=urllib.parse.urlencode({'formato':'json','dataInicial':'01/01/2001','dataFinal':end})
    return f'https://api.bcb.gov.br/dados/serie/bcdata.sgs.{series_id}/dados?{query}'


def fetch(item):
    path,url=item
    request=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (BCB fiscal research)'})
    with urllib.request.urlopen(request,timeout=30) as response:
        content=response.read()
    if path.suffix=='.json':
        payload=json.loads(content)
        if not isinstance(payload,list) or not payload:
            raise ValueError(f'Empty or invalid SGS response: {url}')
    elif not content.startswith(b'PK'):
        raise ValueError('Expected an XLSX workbook')
    temporary=path.with_suffix(path.suffix+'.tmp')
    temporary.write_bytes(content)
    temporary.replace(path)
    return path.name


def parse_macro(raw_dir):
    frames=[]
    for series_id,name in SERIES.items():
        payload=json.loads((raw_dir/f'sgs_{series_id}.json').read_text(encoding='utf-8-sig'))
        if not isinstance(payload,list) or not payload:
            raise ValueError(f'SGS {series_id}: empty or invalid payload')
        frame=pd.DataFrame(payload)
        frame['month']=pd.to_datetime(frame['data'],format='%d/%m/%Y',errors='raise').dt.strftime('%Y-%m')
        frame[name]=pd.to_numeric(frame['valor'].astype(str).str.replace(',','.',regex=False),errors='raise')
        frame=frame[['month',name]].sort_values('month')
        monthly(frame,f'SGS {series_id}')
        frames.append(frame.set_index('month'))
    result=pd.concat(frames,axis=1).sort_index().reset_index()
    monthly(result,'macro data')
    result['nominal_gdp_12m_brl_bn']=result['nominal_gdp_12m_brl_mn']/1000
    return result


def summary(frame):
    return {'rows':len(frame),'start':frame['month'].iloc[0],'end':frame['month'].iloc[-1]}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--refresh',action='store_true',help='Download workbook and all eight official SGS series')
    parser.add_argument('--data',type=Path,default=ROOT/'data',help='Data directory; defaults to ./data alongside this script')
    args=parser.parse_args(); data=args.data.resolve(); raw=data/'raw'
    data.mkdir(parents=True,exist_ok=True);raw.mkdir(parents=True,exist_ok=True)
    end=datetime.now(ZoneInfo('America/Sao_Paulo')).strftime('%d/%m/%Y')
    sources=[(raw/'Dlspindexp.xlsx',WORKBOOK_URL)]+[(raw/f'sgs_{key}.json',series_url(key,end)) for key in SERIES]
    if args.refresh:
        with ThreadPoolExecutor(max_workers=4) as pool:
            for name in pool.map(fetch,sources):
                print(f'Downloaded {name}',flush=True)
    workbook=raw/'Dlspindexp.xlsx'
    if not workbook.exists():
        raise FileNotFoundError('Missing data/raw/Dlspindexp.xlsx. Supply the cache or run --refresh.')
    stocks,stock_gap=parse_sheet(workbook,'DividaR$',{12:'noninterest',13:'fixed',14:'other',15:'total'})
    flows,flow_gap=parse_sheet(workbook,'JurosR$',{12:'fixed',13:'other',14:'total'})
    macro_path=data/'macro_monthly.csv'
    all_macro_cached=all((raw/f'sgs_{key}.json').exists() for key in SERIES)
    preserve_macro=not all_macro_cached and macro_path.exists() and not args.refresh
    if preserve_macro:
        macro=pd.read_csv(macro_path)
        monthly(macro,'existing macro data')
        missing=set(SERIES.values())-set(macro.columns)
        if missing:
            raise ValueError(f'Existing macro CSV missing columns: {sorted(missing)}')
    elif all_macro_cached:
        macro=parse_macro(raw)
    else:
        raise FileNotFoundError('Missing SGS JSON cache and macro_monthly.csv. Supply inputs or run --refresh.')
    # All inputs validate before replacing derived tables. Never overwrite a
    # retained macro snapshot merely because some raw caches are unavailable.
    stocks.to_csv(data/'stocks_monthly.csv',index=False)
    flows.to_csv(data/'components_monthly.csv',index=False)
    if not preserve_macro:
        macro.to_csv(macro_path,index=False)
    checks=flows[['month','total']].merge(macro[['month','interest_brl_mn']],on='month').dropna()
    manifest={'prepared_at_utc':datetime.now(timezone.utc).isoformat(),'refreshed':args.refresh,
              'unit_components_stocks':'BRL million, signed net amounts','macro_existing_csv_preserved':preserve_macro,
              'notes':['IPCA component includes INPC.','External FX stock is net of reserves and other external assets.','Other interest includes cash FX swap results.','Dec2010 is labeled Dec in JurosR$ and is explicitly parsed.'],
              'stocks':{**summary(stocks),'max_identity_gap_million':stock_gap},
              'components':{**summary(flows),'max_identity_gap_million':flow_gap},'macro':summary(macro),
              'sgs4616_check':{'n':len(checks),'max_abs_gap_million':float((checks.total-checks.interest_brl_mn).abs().max()) if len(checks) else None},
              'sources':[],'outputs':[]}
    for path,url in sources:
        if path.exists():
            manifest['sources'].append({'file':f'raw/{path.name}','url':url,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                                       'retrieval_date_known':args.refresh,'retrieved_at_utc':manifest['prepared_at_utc'] if args.refresh else None})
    for name in ['stocks_monthly.csv','components_monthly.csv','macro_monthly.csv']:
        path=data/name
        manifest['outputs'].append({'file':name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    (data/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({key:manifest[key] for key in ['stocks','components','macro','sgs4616_check','macro_existing_csv_preserved']},indent=2))


if __name__=='__main__':
    main()
