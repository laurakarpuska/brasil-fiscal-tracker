"""Versioned census of fiscal initiatives. No monetary amounts enter the counts."""
from pathlib import Path
import csv,json,collections,hashlib
from report import HERE,require
TRACK=HERE.parents[3]/'tracker'/'structural_adjustment'/HERE.name
I=TRACK/'inputs'
CATS=['Revenue and tax expenditure','Expenditure rules and flexibility','Fiscal rules and institutions','Administrative and temporary','Spending expansion and financial interventions']
YEARS=[2023,2024,2025,2026]
BRIDGE={'M048':2024,'M054':2025,'M055':2025}
EXPECTED=[[8,0,2,3,0],[0,6,2,4,0],[11,0,1,2,0],[1,2,3,6,3]]
IFI="https://www12.senado.leg.br/ifi/pdf/raf119_dez2026.pdf#page=27"
def read(name,sep=','):
    with (I/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter=sep))
def write(file,rows):
    with file.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def keyed(rows,key='id'):
    d={r[key]:r for r in rows}
    require(len(rows)==len(d),'duplicate ID in '+key)
    return d
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def assemble():
    raw=keyed(read('medidas.csv',';'),'id_medida')
    coding=keyed(read('classification_v1.csv'),'measure_id')
    original=keyed(read('ten_questions.csv'))
    history=keyed(read('history.csv'));recent=keyed(read('recent.csv'))
    require(set(raw)==set(coding)==set(original)|{'M001'},'source keys')
    require(set(original)==set(history)|set(recent) and not set(history)&set(recent),'coverage')
    require([[sum(1 for x in original.values() if x['year']==str(y) and x['category']==c) for c in CATS] for y in YEARS]==EXPECTED,'10 Questions reproduction')
    rows=[]
    def add(k,cohort,label,cat,yr,prev,leg,adopted,status,effect,channel,starts,reference,reason,urls,signed=''):
        direction={0:'None',-1:'Lower',1:'Higher'}[int(effect)]
        rows.append(dict(id=k,year=int(yr),previous_year=prev,scope=cohort,announced=int(cohort!='legislation_only'),
          measure=label,category=cat,approved_by_congress=int(leg or 0),adopted=int(adopted),status=status,
          direct=int(direction!='None'),direction=direction,channel=channel,effect_from=starts,
          legal_reference=reference,decision_basis=reason,source_url=urls[0],support_url=urls[1],further_url=urls[2],
          act_date=signed,original_package=raw[k]['id_pacote'] if k in raw else 'Dec 2026',cutoff='2026-12-30'))
    for k,prior in original.items():
        y=int(prior['year']);c=prior['category']
        require(y==int(coding[k]['announcement_year']),'original year '+k)
        if k in history:
            r=history[k]
            add(k,'legacy',r['label'],c,y,y,r['legislated'],r['adopted'],r['decision'],
                -1 if r['mandatory_effect']=='restraint' else 0,r['direct_mechanism'],r['effect_from'],r['instrument'],
                r['rationale'],[r['source_url'],r['secondary_url'],r['third_url']])
        else:
            r=recent[k]
            require(int(r['year'])==BRIDGE.get(k,y) and y==int(r['source_year']),'date correction '+k)
            chan={'M048':'pay_schedule','M049':'benefit_schedule','M051':'aggregate_limit','M052':'tax_offsets','M053':'transfer_timing'}
            add(k,'legacy',r['label'],c,r['year'],y,r['legislative_approval'],r['approved'],r['status'],r['mandatory'],
               chan.get(k,'none'),{'M048':'2025 and 2026','M049':'2026-10'}.get(k,''),r['instrument'],r['reason']+' '+r['nuance'],
               [r['url'],r['url2'],r['url3']])
    for r in read('december_initiatives.csv'):
        k=r['dec_id']
        require((r['approved']=='1')==(r['stage'] in ['enacted','modified','partial'])==bool(r['approval_date']),'adoption date '+k)
        # Additional provisions enter a separate comparison, never the announcement denominator.
        add(k,r['cohort'],r['initiative'],r['category'],2026,'',r['approved'],r['approved'],r['stage'],r['mandatory_change'],
            r['mandatory_channel'],r['effective'],r['legal_reference'],r['rationale'],[r['source_url'],r['initial_url'],r['verification_url']],r['approval_date'])
    return rows
def check(rows):
    d=keyed(rows)
    require(set(d)=={f'M{i:03}' for i in range(2,56)}|{f'D{i:02}' for i in range(1,27)},'unexpected universe')
    require(len({(r['year'],r['measure'].casefold()) for r in rows})==len(rows),'same instrument counted twice')
    for k,r in d.items():
        require(r['category'] in CATS and r['year'] in YEARS and r['source_url'].startswith('https://') and r['decision_basis'] and r['legal_reference'],'documentary coverage '+k)
        require(0<=r['direct']<=r['adopted']<=1 and r['direct']==int(r['direction']!='None'),'approval before effect '+k)
        require(bool(r['announced'])==(k not in ['D24','D25','D26']),'scope '+k)
        require(not r['direct'] or r['effect_from'],'missing effective date '+k)
        if k.startswith('D'):
            require((r['status']=='dropped')==(not r['adopted']),'dropped '+k)
            require('LC 239' not in r['measure'],'LC 239 duplication')
    require({k:r['direction'] for k,r in d.items() if r['direct']}=={'M020':'Lower','M021':'Lower','M022':'Lower','M048':'Higher','M049':'Higher'},'direct rule classification')
    require({k for k in d if k.startswith('D') and not d[k]['adopted']}=={'D06','D09','D23'},'omitted proposals')
    require(d['M044']['approved_by_congress'] and not d['M044']['adopted'],'assent scope')
    require({k for k in d if k.startswith('M') and d[k]['year']!=d[k]['previous_year']}==set(BRIDGE),'prior vintage bridge')
    return True
def stats(label,rs):
    count=lambda col:sum(r[col] for r in rs)
    return dict(label=label,mix=[sum(r['category']==c for r in rs) for c in CATS],announced=count('announced'),
     adopted=count('adopted'),direct=count('direct'),lower=sum(r['direction']=='Lower' for r in rs),higher=sum(r['direction']=='Higher' for r in rs),
     congress=count('approved_by_congress'),other_adoption=sum(r['adopted'] and not r['approved_by_congress'] for r in rs))
def run():
    rows=assemble();check(rows)
    main=[r for r in rows if r['announced']]
    dec=[r for r in main if r['scope'].startswith('launch')]
    cohorts=[stats(str(y),[r for r in main if r['year']==y]) for y in YEARS]+[stats('Dec 2026',dec)]
    total=stats('2023–26',main)
    require([(x['announced'],x['adopted'],x['direct']) for x in cohorts]==[(13,13,0),(13,12,4),(16,12,0),(35,29,1),(23,20,0)],'cohort controls')
    require([total[k] for k in ('announced','adopted','direct','lower','higher','congress')]==[77,66,5,3,2,52],'totals')
    require(collections.Counter(r['status'] for r in dec)==dict(enacted=12,modified=6,partial=2,dropped=3),'December stages')
    scores=read('ifi.csv')
    require([x['id'] for x in scores]==['D04','D05'] and all(x['source']==IFI for x in scores),'IFI source')
    model=dict(decisions=dict(collections.Counter(r["status"] for r in dec)),cohorts=cohorts,all=total,categories=CATS,original=EXPECTED,scores=scores)
    write(TRACK/'initiatives.csv',rows)
    write(TRACK/'cohorts.csv',[dict(cohort=x['label'],**{k:v for k,v in x.items() if k not in ('label','mix')},**dict(zip(CATS,x['mix']))) for x in cohorts+[total]])
    write(TRACK/'bridge.csv',[dict(year=y,previous=sum(EXPECTED[i]),redated_in=sum(a==y for a in BRIDGE.values()),
        redated_out=-sum(1 for r in main if r['id'] in BRIDGE and r['previous_year']==y),
        december=len(dec) if y==2026 else 0,revised=cohorts[i]['announced']) for i,y in enumerate(YEARS)])
    return model,rows
if __name__=='__main__':print(run()[0]['all'])
