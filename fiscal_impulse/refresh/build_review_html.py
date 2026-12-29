"""Preserve the dated note text and append a clearly identified sourced review supplement.
All numbers in the supplement come from review_results.json; original HTML is text/layout only.
"""
import json,sys,html
from pathlib import Path
p,out=map(Path,sys.argv[1:3]);d=json.loads(p.read_text())
note=Path(__file__).resolve().parent.parent/'notes/2026-12-29/Brazil_Fiscal_Outlook_2026-12-29.html'
source=note.read_text();esc=html.escape
def f(x):
    if x is None:return '—'
    if isinstance(x,(float,int)):return f'{x:,.1f}'.replace('-','−')
    return esc(str(x))
def table(title,headers,rows,id=''):
    return '<div class="ex" id="'+id+'"><div class="cap">'+esc(title)+'</div><table><thead><tr>'+''.join('<th>'+f(i)+'</th>' for i in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+f(i)+'</td>' for i in r)+'</tr>' for r in rows)+'</tbody></table></div>'
a={x['row']:x for x in d['annual_rows']}
banner='<div style="max-width:210mm;margin:12px auto;padding:14px;background:#fff1d9;border:1px solid #aa7620;color:#65430c;font:14px Arial"><b>REVIEW COPY — PUBLICATION '+d['publication_status']+'</b><p>The dated research note below is preserved. The appended source review is separate: the November RTN detail and BCB fiscal release are incomplete, and the annual forecasts are not revised.</p></div>'
# Add supplement after original text. No extraction of table data from HTML.
supp='<article><main><h2>29 December source refresh and audit</h2><p><strong>Publication '+d['publication_status']+'.</strong> The original house assumptions and conclusions remain frozen pending reconciliation. Fiscal impulse is a proxy for fiscal support, not a direct estimate of GDP impact. Positive denotes easing.</p>'
supp+=table('Annual fiscal impulse — regenerated from monthly conditional allocations (pp GDP)',['Metric',*d['annual_titles'][1:]],[[a[r]['label'],*a[r]['values'][1:]] for r in (13,32,51)],'annual-validation')
supp+=table('November data available, separate accounting scopes',['Period','Measure','Value','Unit','Status'],[[*r[:4],r[4]] for r in d['november']],'november-release')
supp+='<p>RFB atypical payments cannot be added mechanically to the IFI temporary-revenue estimate. BNDES detailed disbursements are confirmed only through September. The selected ANP royalty series is not available for 2026 in the accessible open-data listing. November BCB fiscal statistics are scheduled for 30 December; the RTN October below-line bridge also remains missing.</p>'
supp+='</main></article><article><main><h2>Conditional revisions and debt</h2>'
supp+=table('Impacts on fiscal impulse with 2027 forecasts otherwise unchanged (pp GDP)',['Scenario','Measure','2026 revision','2027 revision'],[r[:4] for r in d['impulse_sensitivity']],'impulse-revisions')
supp+='<p>Both the December cash exercise and CGU dividend/JCP figures are preliminary and use a different source scope from RTN. The combined sensitivity holds the structural dividend deviation unchanged, pending recurring-versus-extraordinary classification. It does not change the official house forecast.</p>'
supp+=table('Treasury gross general government debt, full annual series (% GDP)',['Year','Reference','Initial','Conditional simulation'],[[x['year'],x['reference'],x['initial'],x['conditional']] for x in d['debt']],'treasury-debt')
supp+='<p>Sources: RPF December 2026 Tables 26 and 28 (published data; no interpolation). Conditional path: 6% real effective interest, 0.6% real growth in 2027 and 1.5% thereafter, a constant 0.4% of GDP consolidated primary deficit, zero stock-flow adjustments. This is not the house projection.</p>'
supp+='</main></article><article><main><h2>Outstanding audit items</h2>'
supp+=table('Critical failures and pending releases',['Test','Status','Observed','Action'],[[x['test'],x['status'],x['observed'],x['action']] for x in d['audit'] if x['status']=='PENDING_RELEASE' or (x['status']=='FAIL' and x['severity']=='critical')],'audit-gate')
supp+='<p>Source URLs, original SHA-256 hashes, exact forecasts, regression comparisons and test-level results are supplied in the companion source manifest and audit JSON. The published note is not overwritten.</p></main></article>'
# Use a body tag replacement only; no data acquisition from HTML.
import re
source=re.sub(r'(<body[^>]*>)',lambda m:m[0]+banner,source,count=1)
source=source.replace('</body>',supp+'</body>')
out.write_text(source)
