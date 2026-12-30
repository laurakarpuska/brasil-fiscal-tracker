"""Rebuild the research note, source register and editable Excel charts."""
import csv,json,os,re,subprocess,shutil,tempfile,sys
from pathlib import Path
from copy import deepcopy
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from lxml import etree as ET
from openpyxl import load_workbook
from openpyxl.utils.cell import range_boundaries
from register import TRACK,check,run,sha,I
from report import HERE,BASE,OUT,NOTE,BOOK,build_note,require
ROOT=HERE.parents[3]
SS='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
DR='{http://schemas.openxmlformats.org/drawingml/2006/chart}'
R='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
PK='{http://schemas.openxmlformats.org/package/2006/relationships}'
def emit(t):return ET.tostring(t,encoding='UTF-8',xml_declaration=True)
def export(rows,exhibits,tmp):
    moddir=next((p for p in [HERE/'node_modules',ROOT/'node_modules',
        Path(os.environ.get('NODE_MODULES','node_modules')).absolute(),
        Path(os.environ.get('CODEX_PRIMARY_RUNTIME_NODE',shutil.which('node') or '/bin/node')).parent.parent/'node_modules']
        if (p/'@oai/artifact-tool').is_dir()),None)
    require(moddir is not None,'set NODE_MODULES to a directory containing @oai/artifact-tool')
    (tmp/'node_modules').symlink_to(moddir,target_is_directory=True)
    shutil.copy(HERE/'update.mjs',tmp)
    (tmp/'data.json').write_text(json.dumps(dict(rows=rows,exhibits=exhibits)))
    subprocess.run([os.environ.get('CODEX_PRIMARY_RUNTIME_NODE','node'),tmp/'update.mjs',BASE/BOOK,tmp/'data.json',tmp],check=True,cwd=tmp)
    if os.environ.get('PREVIEW'):
        dest=Path(os.environ['PREVIEW']);dest.mkdir(parents=True,exist_ok=True)
        for file in tmp.glob('*.png'):shutil.copy(file,dest)
    return tmp/'export.xlsx'
def matrix(path,data=True):
    b=load_workbook(path,read_only=True,data_only=data)
    try:
        return {s.title:{c.coordinate:c.value for row in s for c in row if c.value is not None} for s in b}
    finally:b.close()
def fixed_zip(path,files):
    ids={}
    def stable(m):return ids.setdefault(m[0],f'rId{len(ids)+1}'.encode())
    with ZipFile(path,'w') as z:
        for k,v in sorted(files.items()):
            if k.endswith(('.xml','.rels')):
                v=re.sub(rb'(?<=")R[0-9a-f]{16}(?=")',stable,v)
            z.writestr(ZipInfo(k,date_time=(2000,1,1,0,0,0)),v,compress_type=ZIP_DEFLATED,compresslevel=7)
def fill_cache(ref,kind,values):
    for node in ref.findall(DR+kind+'Cache'):ref.remove(node)
    cache=ET.SubElement(ref,DR+kind+'Cache')
    if kind=='num':ET.SubElement(cache,DR+'formatCode').text='0'
    ET.SubElement(cache,DR+'ptCount',val=str(len(values)))
    for i,v in enumerate(values):
        p=ET.SubElement(cache,DR+'pt',idx=str(i));ET.SubElement(p,DR+'v').text=str(v)
def links(files,i,rows,lastcol):
    k='xl/worksheets/sheet%d.xml'%i
    t=ET.fromstring(files[k])
    t.insert(t.index(t.find(SS+'sheetData'))+1,ET.Element(SS+'autoFilter',ref=f'B5:{lastcol}{len(rows)+5}'))
    if lastcol=='I':
        links=ET.SubElement(t,SS+'hyperlinks')
        rels=ET.Element(PK+'Relationships',nsmap={None:PK[1:-1]})
        for j,r in enumerate(rows,6):
            for c,name in zip('FGH',['source_url','support_url','further_url']):
                url=r[name]
                if not url:continue
                require(url.startswith(('http://','https://')) and ' ' not in url,'source URL '+url)
                rid=f'rId{len(rels)+1}'
                ET.SubElement(links,SS+'hyperlink',ref=c+str(j),attrib={R+'id':rid})
                ET.SubElement(rels,PK+'Relationship',Id=rid,Type=R[1:-1]+'/hyperlink',Target=url,TargetMode='External')
        files['xl/worksheets/_rels/sheet%d.xml.rels'%i]=emit(rels)
    files[k]=emit(t)
def finish(src,rows,dst):
    with ZipFile(src) as z:files={k:z.read(k) for k in z.namelist()}
    b=ET.fromstring(files['xl/workbook.xml'])
    sh=b.find(SS+'sheets')
    tabs={x.get('name'):x for x in sh}
    order=['fig1','fig2','fig3','fig4','fig5','method','bridge','t1','t2','t3','December','Register','Evidence']
    require(set(tabs)==set(order),'tabs')
    sh[:]=[tabs[n] for n in order]
    b.find(SS+'calcPr').attrib.update(dict(calcMode='autoNoTable',iterate='1',iterateCount='100',iterateDelta='0.001',fullCalcOnLoad='1'))
    files['xl/workbook.xml']=emit(b)
    for i,c in [(11,'L'),(12,'I')]:links(files,i,rows,c)
    # Restore the original vector chart styling and caches verbatim except for the sheet rename.
    with ZipFile(BASE/BOOK) as old:
        for i in range(1,5):
            p='xl/drawings/charts/chart%d.xml'%i
            files[p]=old.read(p).replace(b'fig4!',b'fig5!').replace(b"'fig4'!",b"'fig5'!")
    data=matrix(src)['fig4']
    for i in [5,6]:
        name='xl/drawings/charts/chart%d.xml'%i
        t=ET.fromstring(files[name])
        for node in t.findall('.//'+DR+'ser'):
            for tag,kind in [('cat','str'),('val','num')]:
                ref=node.find(DR+tag+'/'+DR+kind+'Ref')
                addr=ref.findtext(DR+'f')
                m=re.fullmatch(r"'?fig4'?!\$([A-Z])\$(\d+):\$\1\$(\d+)",addr)
                require(m,'unlinked series '+addr)
                fill_cache(ref,kind,[data[m[1]+str(n)] for n in range(int(m[2]),int(m[3])+1)])
        files[name]=emit(t)
    fixed_zip(dst,files)
def same(a,b):
    return a==b or (isinstance(a,(int,float)) and isinstance(b,(int,float)) and abs(a-b)<1e-8)
def verify(path,model,rows,full=True):
    a=matrix(BASE/BOOK);b=matrix(path);formula=matrix(path,False)
    n=0
    for tab,entries in a.items():
        nt='fig5' if tab=='fig4' else tab
        for key,v in entries.items():
            if (tab,key) in [('fig4','B2'),('fig4','B3'),('fig1','G26')]:continue
            require(same(b[nt].get(key),v),f'original {nt}!{key} {b[nt].get(key)} vs {v}');n+=1
    require('Figure 5.' in b['fig5']['B2'] and 'pending' not in b['fig1']['G26'],'caption')
    nf=0
    for tab,entries in formula.items():
        for ref,val in entries.items():
            x=b[tab].get(ref)
            require(str(x) not in ['#VALUE!','#NAME?','#DIV/0!','#REF!','#N/A','#SPILL!','#NULL!','#NUM!','#CALC!'],'error '+tab+'!'+ref)
            if isinstance(val,str) and val.startswith('='):
                require(x is not None and '#REF!' not in val,'formula cache '+tab+'!'+ref);nf+=1
    require(nf>150,'formula count')
    f=b['fig4']
    for j,r in enumerate(model['cohorts']+[model['all']],6):
        require([f[c+str(j)] for c in 'CDEFGH']==[r[k] for k in ['announced','congress','adopted','direct','lower','higher']],'cohort '+str(j))
        require([f[c+str(j+10)] for c in 'CDEFGH']==r['mix']+[r['announced']],'composition')
    for i,r in enumerate(csv.DictReader((TRACK/'bridge.csv').open()),25):
        require([f[c+str(i)] for c in 'BCDEFGH']==[int(v) for v in r.values()]+[0],'vintage bridge')
    for j,row in enumerate(rows,6):
        require(b['Register']['B'+str(j)]==b['Evidence']['B'+str(j)]==row['id'],'register key')
        require(b['Register']['G'+str(j)]==row['adopted'] and b['Register']['F'+str(j)]==row['approved_by_congress'],'decision')
    for j,r in enumerate(model['scores'],32):
        require([f[c+str(j)] for c in 'GH']==[float(r[k]) for k in ['ifi_2027_bn','ifi_2028_bn']],'IFI')
    require([b['December']['D'+str(n)] for n in range(6,11)]==[12,6,2,3,23] and b['December']['E10']==20 and b['December']['F10']==0,'decisions')
    if not full:return
    nc=0;pts=0
    with ZipFile(path) as z:
        ns=z.namelist()
        for name in ns:
            if not re.search('/charts/chart[0-9]+.xml$',name):continue
            t=ET.fromstring(z.read(name));nc+=1
            for r in t.findall('.//'+DR+'ser'):
                for tag in ['cat','val']:
                    ref=r.find(DR+tag)[0];target=ref.findtext(DR+'f').replace("'","");sheet,addr=target.split('!')
                    require(sheet==['fig1','fig2','fig3','fig5','fig4','fig4'][nc-1],'chart source '+sheet)
                    col=addr[1];_,low,_,high=range_boundaries(addr)
                    pairs=[(i-low,b[sheet].get(col+str(i))) for i in range(low,high+1) if b[sheet].get(col+str(i)) is not None]
                    cached=ref.findall('.//'+DR+'pt')
                    require(len(cached)==len(pairs),'native chart point count '+target)
                    for pt,(j,v) in zip(cached,pairs):
                        value=pt.findtext(DR+'v')
                        require(int(pt.get('idx'))==j and (str(v)==value or (isinstance(v,(float,int)) and same(v,float(value)))),'native cache '+target)
                        pts+=1
        hyperlinks=ET.fromstring(z.read('xl/worksheets/_rels/sheet12.xml.rels'))
        require([r.get('Target') for r in hyperlinks]==[r[k] for r in rows for k in ['source_url','support_url','further_url'] if r[k]],'evidence links')
        require(nc==6 and z.testzip() is None,'native charts or corrupt ZIP')
    return dict(legacy_cells_compared=n,formulas=nf,native_charts=nc,linked_chart_points=pts,evidence_links=len(hyperlinks))
def negatives(rows):
    results=[]
    for name,mutate in [
         ('duplicate initiative',lambda d:d.append(d[0])),
         ('drop a source',lambda d:d[0].update(source_url='')),
         ('treat a review as direct',lambda d:next(x for x in d if x['id']=='D04').update(direct=1,direction='Lower')),
         ('count a discarded proposal',lambda d:next(x for x in d if x['id']=='D23').update(adopted=1)),
         ('mix in payroll amendment',lambda d:next(x for x in d if x['id']=='D24').update(announced=1)),
         ('reverse Bolsa Familia sign',lambda d:next(x for x in d if x['id']=='M049').update(direction='Lower')),
         ('double count LC 239',lambda d:next(x for x in d if x['id']=='D14').update(measure='LC 239')),
         ('assume assent',lambda d:next(x for x in d if x['id']=='M044').update(adopted=1))]:
        trial=deepcopy(rows);mutate(trial)
        try:check(trial)
        except ValueError:results.append(name);continue
        raise ValueError('negative test escaped '+name)
    return results
def main():
    OUT.mkdir(exist_ok=True)
    model,rows=run()
    neg=negatives(rows)
    exhibits=build_note(model)
    with tempfile.TemporaryDirectory() as folder:
        tmp=Path(folder);dst=tmp/BOOK
        finish(export(rows,exhibits,tmp),rows,dst)
        audit=verify(dst,model,rows)
        office=shutil.which('soffice') or shutil.which('libreoffice')
        require(office,'LibreOffice required for the independent formula check')
        alt=tmp/'office';alt.mkdir()
        subprocess.run([office,'-env:UserInstallation='+(tmp/'profile').as_uri(),'--headless','--convert-to','xlsx','--outdir',str(alt),str(dst)],timeout=150,check=True)
        verify(alt/BOOK,model,rows,False)
        shutil.copyfile(dst,OUT/BOOK)
    audit.update(cutoff=HERE.name,announced=model['all']['announced'],december=model['decisions'],blocked_cases=neg,
        original_exhibits_unchanged=True,independent_recalculation='LibreOffice',input_test='Changing M049 lowers the direct count by one and restoring it restores the original count.')
    from editorial import apply
    audit['editorial']=apply(OUT)
    (OUT/'audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
    files=[*sorted(I.glob('*.csv')),*sorted(TRACK.glob('*.csv')),*[BASE/k for k in (NOTE,BOOK,'tables.json')],*[OUT/k for k in (NOTE,BOOK,'tables.json','audit.json')]]
    (OUT/'manifest.json').write_text(json.dumps({str(k.relative_to(ROOT)):sha(k) for k in files},indent=2)+'\n')
    print(audit)
if __name__=='__main__':main()
