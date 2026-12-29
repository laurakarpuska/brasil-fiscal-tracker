from note_data import *
from html import escape
import re,os,argparse,shutil
os.chdir(Path(__file__).parent)
output=Path(__file__).resolve().parent
stem='Brazil_Fiscal_Outlook_2026-12-29'
def fmt(txt):
 return re.sub(r'\[([^\]]+)\]\(([^)]+)\)',lambda m:f'<a href="{escape(url(m[2]),quote=True)}">{escape(m[1])}</a>',escape(txt))
blue='#163e65'; teal='#007975'; gray='#4a6071'; grid='#d1dce2'; org='#a64f27'
def svg(k,label):
 W,H=680,{'impulse':210,'debt':218,'space':190,'maturity':210}[k]
 top=38 if k!='maturity' else 22
 bottom=H-25
 buf=[f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{escape(label)}" xmlns="http://www.w3.org/2000/svg" font-family="Arial, sans-serif" font-size="12.5">']
 def ln(x,y,x2,y2,c=grid,width=1):
  buf.append(f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{width}"/>')
 def tx(x,y,l,c=gray,al='middle',bold=False,size=12.5):
  buf.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" font-weight="{700 if bold else 400}" text-anchor="{al}">{l}</text>')
 def rec(x,y,w,h,c):
  buf.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
 def leg(a,b):
  for x,l,c in [(40,a,blue),(309,b,teal)]:
   rec(x,4,13,10,c);tx(x+20,14,l,c,'start',True,13)
 def axis(mx,mn,ticks,left=38,right=668):
  def y(v):return bottom-(v-mn)*(bottom-top)/(mx-mn)
  for v in ticks:
   ln(left,y(v),right,y(v),gray if v==0 else grid)
   tx(left-8,y(v)+4,str(v).replace('-','−'),gray,'end',False,12)
  return y
 if k=='impulse':
  y=axis(3.5,-3.25,[-3,-2,-1,0,1,2,3],38,650)
  series=[('observed','Observed','#163e65','6 3'),('structural','Structural','#8b5b38',''),('demand','Demand incl. BNDES','#007975','')]
  for j,(key,label,c,dash) in enumerate(series):
   x=45+200*j
   buf.append(f'<line x1="{x}" y1="12" x2="{x+23}" y2="12" stroke="{c}" stroke-width="2.6" stroke-dasharray="{dash}"/>')
   tx(x+29,16,label,c,'start',True,12.5)
   xy=[(38+i*612/(len(recent)-1),y(v[key])) for i,v in enumerate(recent)]
   buf.append('<polyline points="'+' '.join(f'{x0:.2f},{yy:.2f}' for x0,yy in xy)+f'" stroke="{c}" stroke-width="2.3" stroke-dasharray="{dash}" fill="none"/>')
  for i in (0,5,11,17,23,29,33):
   x=38+i*612/(len(recent)-1)
   month=recent[i]['month']; from datetime import datetime
   tx(x,H-6,datetime.strptime(month,'%Y-%m').strftime('%b-%y'),gray)
 if k=='debt':
  leg('Required for stabilization','Treasury reference scenario')
  y=axis(5.55,-1,[0,1,2,3,4,5])
  for i,(v,z) in enumerate(zip(req,ref)):
   x=39+(i+.5)*57
   for val,offset,c in [(v,-10,blue),(z,10,teal)]:
    rec(x+offset-8,min(y(val),y(0)),16,abs(y(val)-y(0)),c)
    if i in (0,1,2,6,10):
     tx(x+offset+(1 if offset>0 else -1),y(val)+(-5 if val>0 else 12),points(val),c,'middle',True,11.8)
   tx(x,H-3,str(2026+i),gray)
 if k=='space':
  leg('Initial scenario','Reference scenario')
  y=axis(150,-38,[-30,0,30,60,90,120,150],42,640)
  for i in range(11):tx(45+58*i,H-4,str(2026+i))
  for vs,c in [(free0,blue),(free1,teal)]:
   pts=[(45+58*i,y(v)) for i,v in enumerate(vs)]
   buf.append('<polyline points="'+' '.join(f'{x},{yy}' for x,yy in pts)+f'" stroke="{c}" fill="none" stroke-width="2.6"/>')
   for i,(x,yy) in enumerate(pts):
    buf.append(f'<circle cx="{x}" cy="{yy}" r="3.5" fill="{c}"/>')
    if i==10:tx(x+12,yy+4,str(vs[i]).replace('-','−'),c,'start',True,14)
    if c==teal and i in [1,2,4]:tx(x,yy+(-9 if i<=2 else 16),vs[i],c,'middle',True)
 if k=='maturity':
  y=axis(690,0,[0,200,400,600],38,674)
  for i,v in enumerate(mats):
   x=38+(i+.5)*53;c=teal if i in (2,8) else blue
   rec(x-15,y(v),30,max(.85,y(0)-y(v)),c)
   tx(x,y(v)-6,format(v,'.1f'),c,'middle',True if i in (2,8) else False,13)
   tx(x,H-5,'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()[i])
 return ''.join(buf)+'</svg>'
def elhtml(it):
 kind,*a=it
 if kind=='title':return '<h1>Brazil’s Fiscal Outlook:<br>A Near-Neutral Impulse and a Wide Fiscal Gap</h1>'
 if kind=='tab':
  nm,unit,cols,rows,w,em=a
  o='<div class="ex"><div class="cap">'+nm+'</div><div class="units">'+unit+'</div><table><colgroup>'+''.join(f'<col style="width:{wid}%">' for wid in w)+'</colgroup><thead><tr>'+''.join('<th>'+c+'</th>' for c in cols)+'</tr></thead><tbody>'
  for i,row0 in enumerate(rows):
   o+=('<tr class="hl">' if i in em else '<tr>')+''.join('<td>'+c+'</td>' for c in row0)+'</tr>'
  return o+'</tbody></table></div>'
 if kind=='chart':
  key,cap,unit=a
  return f'<div class="ex"><div class="cap">{cap}</div><div class="units">{unit}</div><div class="chart" id="{key}">{svg(key,cap)}</div></div>'
 tag={'p':'p','q':'h2','bul':'li','s':'div','h':'h3','f':'aside','sub':'h2'}[kind]
 return f'<{tag} class="{kind}">{fmt(a[0])}</{tag}>'
style="""
@page{size:A4;margin:0}
*{box-sizing:border-box}
body{margin:0;background:#e8edef;color:#162635;font-family:'Liberation Serif','Times New Roman',serif;font-size:11.65pt;line-height:1.245}
article{background:white;margin:16px auto;width:210mm;min-height:297mm;position:relative;padding:14mm 17mm 17mm;break-after:page;box-shadow:0 1px 9px #bdc7d0}
article:last-child{break-after:auto}
header,footer{display:flex;justify-content:space-between;align-items:baseline;font-family:Arial,sans-serif;font-size:9pt;color:#445b70}
header{padding-bottom:7px;margin-bottom:15px;border-bottom:2px solid #163e65}
header b{letter-spacing:.35px;color:#163e65}
footer{position:absolute;bottom:9mm;left:17mm;right:17mm;border-top:.7px solid #b6c7d2;padding-top:6px;font-size:8.5pt}
h1,h2,h3,p{margin:0}
h1{font-size:23pt;line-height:1.04;letter-spacing:-.72px;color:#123859;margin-bottom:15px}
h2{font-size:16.7pt;letter-spacing:-.35px;line-height:1.11;color:#123859;margin:14px 0 10px}
main>h2:first-child{margin-top:0}
h3{font-size:13pt;color:#123859;margin:14px 0 5px;line-height:1.1}
p{margin-bottom:10px}
ul{padding:0 0 10px 17px;margin:0 0 12px;border-bottom:1px solid #aebdc7}
li{font:600 10.6pt/1.26 Arial,sans-serif;color:#163e65;padding-left:2px;margin-bottom:5px}
li::marker{color:#007975}
li:last-child{margin-bottom:0}
a{color:#075b79;text-decoration:underline;text-decoration-color:#91aab3;text-underline-offset:2px;text-decoration-thickness:.7px}
.ex{margin:13px 0 0;font-family:Arial,sans-serif;break-inside:avoid}
.cap{font-weight:700;font-size:10.9pt;line-height:1.2;color:#133b5b}
.units,.s,.f{font-family:Arial,sans-serif;color:#42586a;line-height:1.25;font-size:8.6pt}
.units{margin:3px 0 7px;font-style:italic}
.s{margin:5px 0 13px}
.f{margin:13px 0 0;border-top:.8px solid #b7c5cc;padding-top:7px}
svg{width:100%;display:block}
table{border-collapse:collapse;width:100%;font-size:9.95pt;font-variant-numeric:tabular-nums;line-height:1.18;border-bottom:1.1px solid #78909e}
th,td{text-align:right;padding:4px 6px}
th:first-child,td:first-child{text-align:left}
th{background:#183f61;color:#fff;font-weight:600}
td{border-top:.6px solid #d3dee4}
.hl td{font-weight:bold;background:#edf4f5;color:#103f51}
@media print{body{background:white}article{box-shadow:none;margin:0;min-height:296mm;padding-top:10mm;padding-bottom:16mm;line-height:1.16;font-size:11pt}article>main p{margin-bottom:8px}article .ex{margin-top:8px}article .s,article .units,article .f{font-size:8.2pt;line-height:1.18}article .s{margin-bottom:9px}article table{font-size:9.6pt}article td{padding:3.25px 6px}*{print-color-adjust:exact;-webkit-print-color-adjust:exact}}
@media screen and (max-width:795px){
body{font-size:17px;line-height:1.39}
article{width:100%;min-height:auto;margin:0 0 8px;padding:19px clamp(13px,4.4vw,28px) 24px;box-shadow:none}
header,footer{font-size:11px}footer{position:static;margin-top:18px}
h1{font-size:28px}h2{font-size:23px}h3{font-size:20px}li{font-size:15px}
.s,.units,.f{font-size:12.5px}
.cap{font-size:15px}
th,td{font-size:clamp(10.25px,2.72vw,13px);padding:5px 2px}
th{overflow-wrap:anywhere}
.chart{overflow-x:auto}svg{min-width:485px} }
"""
articles=[]
for no,blocks in enumerate(pages,1):
 content='';ul=False
 for i in blocks:
  if i[0]=='bul' and not ul:content+='<ul>';ul=True
  if i[0]!='bul' and ul:content+='</ul>';ul=False
  content+=elhtml(i)
 articles.append(f'<article id="p{no}"><header><b>Latin America Economic Research</b><span>{asof}</span></header><main>{content}</main><footer><span>Brazil’s Fiscal Outlook</span><b>{no}</b></footer></article>')
def md_links(txt):
 return re.sub(r'\[([^\]]+)\]\(([^)]+)\)',lambda m:f'[{m[1]}]({url(m[2])})',txt)

def render(html_only=False,browser_pdf=False):
 figures=output/"figures"
 figures.mkdir(exist_ok=True)
 markdown=[]
 for blocks in pages:
  for kind,*a in blocks:
   if kind=='title': markdown.append('# '+title+'\n\n*'+asof+'*')
   elif kind=='bul': markdown.append('- '+md_links(a[0]))
   elif kind in ('q','sub','h'): markdown.append(('### ' if kind=='h' else '## ')+md_links(a[0]))
   elif kind=='tab':
    name,unit,header,rows,*_=a
    markdown.extend(['**'+name+'**','*'+unit+'*','| '+' | '.join(header)+' |','| '+' | '.join(['---']+['---:']*(len(header)-1))+' |']+['| '+' | '.join(line)+' |' for line in rows])
   elif kind=='chart':
    key,cap,unit=a
    (figures/(key+'.svg')).write_text(svg(key,cap),encoding='utf-8')
    markdown.extend(['**'+cap+'**','*'+unit+'*',f'![{cap}](figures/{key}.svg)'])
   else: markdown.append(md_links(a[0]) if kind=='p' else '*'+md_links(a[0])+'*')
 # Table rows must be contiguous in Markdown.
 rendered=[]
 for line in markdown:
  rendered.append(line)
  if not line.startswith('|') and not line.startswith('- '): rendered.append('')
  elif line.startswith('|') or line.startswith('- '): 
   pass
 md='\n'.join(rendered).replace(' |\n*',' |\n\n*')
 md=re.sub(r'(^- .+\n)(?=[^-\n])',r'\1\n',md,flags=re.M)
 (output/"Brazil_Fiscal_Outlook.md").write_text(md+'\n',encoding='utf-8')
 (output/"results.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 html='<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+title+'</title><style>'+style+'</style></head><body>'+''.join(articles)+'</body></html>'
 path=output/(stem+'.html')
 path.write_text(html,encoding="utf-8")
 if html_only:return
 if not browser_pdf:
  from render_pdf import render_pdf
  render_pdf(output/(stem+'.pdf'),svg)
  return
 from playwright.sync_api import sync_playwright
 with sync_playwright() as engine:
  exe=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or shutil.which('google-chrome')
  kwargs={'executable_path':exe} if exe else {}
  browser=engine.chromium.launch(headless=True,args=['--no-sandbox'],**kwargs)
  pg=browser.new_page(viewport={'width':1180,'height':1250},device_scale_factor=2)
  pg.goto(path.as_uri())
  pg.emulate_media(media='print')
  free=pg.eval_on_selector_all('article',"""els=>els.map(e=>Math.round(e.querySelector('footer').getBoundingClientRect().top-e.querySelector('main').getBoundingClientRect().bottom))""")
  print('Footer clearance (px):',free)
  if min(free)<6: raise RuntimeError('Page overflow; review layout.')
  pg.pdf(path=str(output/(stem+'.pdf')),prefer_css_page_size=True,print_background=True,tagged=True)
  browser.close()
if __name__=='__main__':
 parser=argparse.ArgumentParser()
 parser.add_argument('--html-only',action='store_true',help='Build Markdown, figures, results and HTML without Chromium')
 parser.add_argument('--browser-pdf',action='store_true',help='Optional Chromium HTML print instead of ReportLab')
 args=parser.parse_args()
 render(args.html_only,args.browser_pdf)
