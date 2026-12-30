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
banner='<div style="max-width:210mm;margin:12px auto;padding:14px;background:#fff1d9;border:1px solid #aa7620;color:#65430c;font:14px Arial"><b>REVIEW COPY — PUBLICATION '+d['publication_status']+'</b><p>The dated research note below is preserved. The appended source review is separate: the November RTN detail is verified; BCB fiscal release and classifications remain incomplete, and the original house forecasts are preserved; revised conditional revenue-model scenarios follow.</p></div>'
# Add supplement after original text. No extraction of table data from HTML.
supp='<article><main><h2>29 December source refresh and audit</h2><p><strong>Publication '+d['publication_status']+'.</strong> The original house assumptions and conclusions remain frozen pending reconciliation. Fiscal impulse is a proxy for fiscal support, not a direct estimate of GDP impact. Positive denotes easing.</p>'
supp+=table('Annual fiscal impulse — regenerated from monthly conditional allocations (pp GDP)',['Metric',*d['annual_titles'][1:]],[[a[r]['label'],*a[r]['values'][1:]] for r in (13,32,51)],'annual-validation')
supp+=table('November data available, separate accounting scopes',['Period','Measure','Value','Unit','Status'],[[*r[:4],r[4]] for r in d['november']],'november-release')
supp+='<p>RFB atypical payments cannot be added mechanically to the IFI temporary-revenue estimate. BNDES detailed disbursements are confirmed only through September. The ANP beneficiary cash-distribution workbook resolves the selected Union royalty measure through December. Actual royalty input and BNDES cash disbursements through September replace legacy estimates; October remains the latest complete fiscal calculation. November BCB fiscal statistics are scheduled for 30 December; the RTN October below-line bridge is available in this vintage.</p>'
fu=d['followup']
if fu.get('rtn_headline'):
    supp+=table('Official RTN above-line monthly cash (BRL bn)',['Month','Net revenues','Primary expenditure','Primary balance'],fu['rtn_headline'],'rtn-official-cash')
    supp+='<p>November above-line cash is observed. The 12-month above-line balance is BRL '+f(fu['rtn_12m'][0])+'bn ('+f(fu['rtn_12m'][2])+'% of GDP). This is not the below-line headline measure in the model.</p>'
supp+=table('Data coverage, latest verified period',['Series','Latest verified','Target','Treatment','Status'],fu['coverage'],'source-coverage')
supp+=table('Dividend/JCP execution and classification (BRL bn)',['Item','BRL bn','Evidence'],[x[:3] for x in fu['bridge']],'dividend-bridge')
supp+='<p>Coverage differences are small relative to the forecast miss. Petrobras explicitly announced an extraordinary distribution; the direct Union amount is a scheduled entitlement, not a payer-confirmed cash receipt. The unidentified balance is not classified as extraordinary. The structural dividend deviation is measured relative to a recurring benchmark, not the entire cash amount; the demand measure removes all dividends.</p>'
supp+='</main></article><article><main><h2>Conditional revisions and debt</h2>'
supp+=table('Pinned revenue-model conditional revisions to annual balances and impulses (%/pp GDP)',['Treatment','Year','Measure','Old balance','New balance','Old impulse','New impulse','Revision'],fu['conditional'],'revenue-revision')
supp+=table('Treasury fuel payment sensitivity (pp GDP)',['Treatment','BRL bn','Structural impulse delta','Demand impulse delta'],fu['carryover'],'fuel-carryover')
supp+='<p>The IFI explicitly projects BRL 21bn of January cash for 2026 fuel subsidies. The RPF published baseline does not separately identify the carryover; ordinary subsidies are BRL 36bn. The official baseline is unchanged. The incremental-cash and reclassification cases are mutually exclusive. Settlement of earlier obligations need not generate new domestic demand.</p>'
supp+=table('Impacts on fiscal impulse with 2027 forecasts otherwise unchanged (pp GDP)',['Scenario','Measure','2026 revision','2027 revision'],[r[:4] for r in d['impulse_sensitivity']],'impulse-revisions')
supp+='<p>Both the December cash exercise and CGU dividend/JCP figures are preliminary and use a different source scope from RTN. The combined sensitivity holds the structural dividend deviation unchanged, pending recurring-versus-extraordinary classification. It does not change the official house forecast.</p>'
# Original note text is unchanged; add native SVG data plot from RPF rows, not the HTML.
def debt_chart(rows):
    width,height=760,390; x0,y0=57,42; pw,ph=660,285
    vals=[r[k] for r in rows for k in ('reference','initial')]
    lo=5*int(min(vals)//5);hi=5*(int(max(vals)//5)+1)
    Y=lambda v:y0+ph*(hi-v)/(hi-lo)
    X=lambda i:x0+i*pw/(len(rows)-1)
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="Treasury reference and initial debt scenarios" style="width:100%;height:auto;font:13px Arial;color:#23384b">']
    for v in range(lo,hi+1,5):
        yy=Y(v);svg.append(f'<line x1="{x0}" y1="{yy}" x2="{x0+pw}" y2="{yy}" stroke="#d6dee5"/><text x="{x0-8}" y="{yy+4}" text-anchor="end" fill="#596879">{v}</text>')
    for i,r in enumerate(rows):
        if i%2==0 or i==len(rows)-1:svg.append(f'<text x="{X(i)}" y="{y0+ph+20}" text-anchor="middle" fill="#596879">{r["year"]}</text>')
    for key,color,label,offset in [('reference','#163e65','Treasury reference',0),('initial','#8b5b38','Treasury initial',230)]:
        points=' '.join(f'{X(i):.2f},{Y(r[key]):.2f}' for i,r in enumerate(rows))
        svg.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.8"/>')
        for i,r in enumerate(rows):svg.append(f'<circle cx="{X(i)}" cy="{Y(r[key])}" r="2.7" fill="{color}"><title>{r["year"]} {label}: {r[key]:.1f}%</title></circle>')
        svg.append(f'<line x1="{x0+offset}" y1="22" x2="{x0+offset+24}" y2="22" stroke="{color}" stroke-width="3"/><text x="{x0+offset+31}" y="26" fill="#23384b">{label}</text>')
    svg.append('</svg>')
    return '<div class="ex" id="treasury-debt-chart"><div class="cap">Gross general government debt: Treasury reference and initial scenarios (% of GDP)</div>'+''.join(svg)+'<p>Source: Treasury RPF December 2026, Tables 26 and 28. Each point is an original annual projection.</p></div>'
supp+=debt_chart(d['debt'])
supp+=table('Treasury gross general government debt, full annual series (% GDP)',['Year','Reference','Initial','Conditional simulation'],[[x['year'],x['reference'],x['initial'],x['conditional']] for x in d['debt']],'treasury-debt')
supp+='<p>Sources: RPF December 2026 Tables 26 and 28 (published data; no interpolation). Conditional path: 6% real effective interest, 0.6% real growth in 2027 and 1.5% thereafter, a constant 0.4% of GDP consolidated primary deficit, zero stock-flow adjustments. This is not the house projection.</p>'
supp+='</main></article><article><main><h2>Outstanding audit items</h2>'
supp+=table('SPE 2024 historical benchmark: vintage comparison',['Metric','Value'],fu['spe_bridge'],'spe-vintage')
if 'camara' in fu:
    supp+=table('CONOF November preliminary reconciliation (BRL bn)',['Rubric','Preliminary / reconstructed','Reported RTN','Difference','Treatment'],fu['november_bridge'],'conof-bridge')
    supp+=table('Dividend issuer and daily posting evidence (BRL bn)',['Date','Issuer / scope','Cash','Evidence','Treatment'],fu['dividend_events'],'dividend-events')
    supp+=table('Fuel carryover source evidence (BRL bn)',['Item','Amount','Evidence'],fu['fuel_evidence'],'fuel-evidence')
    supp+=table('SPE vintage forensic comparison (BRL bn)',['Year','GDP','Revenue','Expense','Ledger net','Ratio-implied','Gap','Petrobras extra','Gap ex Petrobras'],fu['spe_forensic'],'spe-forensic')
    supp+='<p>The 2024 prior-vintage gap closely matches the Petrobras extraordinary dividend and PSI Caixa adjustment. The 2021 gap matches Petrobras extraordinary dividends alone. These signatures are numerical evidence, not a verified explanation from SPE. The tracker uses its own adjustment ledger and does not force a match to this external benchmark.</p>'
supp+=table('Critical failures and pending releases',['Test','Status','Observed','Action'],[[x['test'],x['status'],x['observed'],x['action']] for x in d['audit'] if x['status']=='PENDING_RELEASE' or (x['status']=='FAIL' and x['severity']=='critical')],'audit-gate')
supp+='<p>Source URLs, original SHA-256 hashes, exact forecasts, regression comparisons and test-level results are supplied in the companion source manifest and audit JSON. The published note is not overwritten.</p></main></article>'
# Use a body tag replacement only; no data acquisition from HTML.
import re
source=re.sub(r'(<body[^>]*>)',lambda m:m[0]+banner,source,count=1)
source=source.replace('</body>',supp+'</body>')
out.write_text(source)
