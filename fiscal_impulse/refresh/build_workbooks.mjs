import fs from 'node:fs/promises';
import path from 'node:path';
import {Workbook,FileBlob,SpreadsheetFile} from '@oai/artifact-tool';
const [input,base,out]=process.argv.slice(2);
const d=JSON.parse(await fs.readFile(input,'utf8'));
const blue='#163e65',teal='#007975',brown='#8b5b38',gray='#596879';
const numeric='0.0;[Red](0.0);0.0';
const letter=n=>{let s='';while(n){n--;s=String.fromCharCode(65+n%26)+s;n=Math.floor(n/26)}return s};
function style(s, title, headers, rows, width=20) {
 const last=letter(headers.length+1);s.showGridLines=false;
 s.getRange('B2').values=[[title]];s.getRange('B3').values=[[s.name]];
 s.getRange('B2:'+last+'2').format.borders={bottom:{style:'thin',color:'#9cacba'}};
 s.getRange('B2').format.font={name:'Arial',size:14,bold:true,color:blue};
 s.getRange('B3').format.font={name:'Arial',size:10,color:gray};
 s.getRange('A:A').format.columnWidth=2.83;
 s.getRange('B5:'+last+'5').values=[headers];
 s.getRange('B5:'+last+'5').format={fill:blue,font:{name:'Arial',size:10,bold:true,color:'#FFFFFF'},wrapText:true,rowHeight:30};
 if(rows.length){
   s.getRange('B6:'+last+(rows.length+5)).values=rows;
   s.getRange('B6:'+last+(rows.length+5)).format.font={name:'Arial',size:10,color:'#192A3A'};
   s.getRange('B6:'+last+(rows.length+5)).format.rowHeight=14;
   if(headers.length>1)s.getRange('C6:'+last+(rows.length+5)).setNumberFormat(numeric);
 }
 s.getRange('B:B').format.columnWidth=width;
 for(let i=3;i<=headers.length+1;i++)s.getRange(letter(i)+':'+letter(i)).format.columnWidth=15;
}
function tab(w,name,title,heads,rows,width){let s=w.worksheets.add(name);style(s,title,heads,rows,width);return s;}
function chart(s,title,heads,rows,kind='line'){
 let c=s.charts.add(kind,s.getRange('B5:'+letter(heads.length+1)+(rows.length+5)));
 c.title=title;c.titleTextStyle.fontSize=12;c.titleTextStyle.typeface='Arial';c.legend={position:'top',textStyle:{typeface:'Arial',fontSize:10}};
 c.xAxis={axisType:'textAxis',textStyle:{typeface:'Arial',fontSize:10},majorGridlines:{visible:false},tickLabelInterval:Math.max(1,Math.floor(rows.length/10))};
 c.yAxis={numberFormatCode:'0.0',numberFormatSourceLinked:false,textStyle:{typeface:'Arial',fontSize:10}};
 c.series.items.forEach((ss,i)=>{let color=[blue,brown,teal,gray][i%4];if(kind==='line')ss.line={fill:color,style:i===0?'solid':i===2?'dash':'solid',width:2};else ss.fill=color});
 c.setPosition(letter(heads.length+3)+'5',letter(heads.length+14)+'25');
 return c;
}
function plot(w,name,title,heads,rows,kind='line',width=20){
 let s=tab(w,name,title,heads,rows,width);chart(s,title,heads,rows,kind);return s;
}
const a=Object.fromEntries(d.annual_rows.map(x=>[x.row,x]));
const annual=d.annual_titles;
const results=d.rolling.filter(r=>r[0]>='2024-01');
const chartwb=Workbook.create();
tab(chartwb,'Read me','Brazil Fiscal Outlook | 29 December 2026',['Status','Detail'],[['Publication',d.publication_status],['Reference','RTN cash through November; full impulse through October; selected ANP royalties through December and BNDES actuals through September'],['Annual','Conditional estimates; original house and Treasury headline forecasts unchanged'],['Debt','RPF Tables 26, 28 and 32; conditional own path is not a house forecast'],['Source','Shared review_results.json; data originate in workbook and official sources']],25).getRange('C:C').format.columnWidth=95;
plot(chartwb,'01 Rolling impulse','Figure 1. Underlying fiscal effort versus demand support (pp GDP)',['Month','Headline','Structural','Demand incl. BNDES'],results.map(r=>[r[0],r[4],r[5],r[6]]));
plot(chartwb,'02 Balances','Primary and adjusted balances (% GDP)',['Month','Headline','Structural','Demand-equivalent'],results.map(r=>r.slice(0,4)));
plot(chartwb,'03 Annual impulse','Annual comparison (pp GDP)',['Scenario','Headline','Structural','Demand'],annual.slice(1).map((x,i)=>[x,a[13].values[i+1],a[32].values[i+1],a[51].values[i+1]]),'bar');
let sa=tab(chartwb,'04 Structural bridge','Table 1. From the headline to structural fiscal impulse',['Component',...annual],d.annual_rows.filter(x=>x.row>=8&&x.row<=33).map(x=>[x.label,...x.values]),51);
let da=tab(chartwb,'05 Demand bridge','Table 2. From the headline to demand impulse',['Component',...annual],d.annual_rows.filter(x=>x.row>=37&&x.row<=52).map(x=>[x.label,...x.values]),51);
plot(chartwb,'04a Structural contributions','Structural impulse contributions, 2027 (pp GDP)',['Component','Own','Treasury'],d.annual_rows.filter(x=>x.row>=13&&x.row<=30).map(x=>[x.label,x.values[3],x.values[5]]),'bar',48);
plot(chartwb,'05a Demand contributions','Demand impulse contributions, 2027 (pp GDP)',['Component','Own','Treasury'],d.annual_rows.filter(x=>x.row>=42&&x.row<=49).map(x=>[x.label,x.values[3],x.values[5]]),'bar',48);
plot(chartwb,'06 Stabilizing primary','Figure 2. Central-government primary surplus required (% GDP)',['Year','Required','Treasury reference'],d.debt.filter(r=>r.year>=2026).map(r=>[String(r.year),r.required,r.central_primary]),'bar');
plot(chartwb,'07 Debt trajectory','Gross general government debt (% GDP)',['Year','Treasury reference','Treasury initial','Conditional simulation'],d.debt.map(r=>[String(r.year),r.reference,r.initial,r.conditional]));
plot(chartwb,'07a Treasury debt only','Treasury reference and initial scenarios (% GDP)',['Year','Treasury reference','Treasury initial'],d.debt.map(r=>[String(r.year),r.reference,r.initial]));
plot(chartwb,'08 Spending','Treasury primary expenditure (BRL bn)',['Year','Mandatory groups','Discretionary executive','Total'],d.debt.map(r=>[String(r.year),r.mandatory,r.discretionary,r.total]));
let sp=d.treasury_space;
plot(chartwb,'09 Discretionary space','Figure 3. Treasury discretionary fiscal space (BRL bn)',['Year','Initial','Reference'],sp.years.map((y,i)=>[String(y),sp.initial_brl_bn[i],sp.reference_brl_bn[i]]));
plot(chartwb,'10 Funding','2027 net financing needs (BRL bn)',['Scenario','Net financing needs'],d.finance.map(r=>[r[0],r[2]]),'bar');
let f=chartwb.worksheets.getItem('10 Funding');f.getRange('B30:D30').values=[['Scenario','Primary balance','Net financing needs']];f.getRange('B31:D35').values=d.finance;
plot(chartwb,'11 Maturities','Figure 4. 2027 market maturities (BRL bn)',['Month','Maturities'],d.maturity.map((v,i)=>[['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][i],v]),'bar');
plot(chartwb,'12 Debt composition','Floating versus remaining debt stock (BRL tn; illustration)',['Year','Selic-linked','Other'],[['2026E',d.stock.end_2026_stock_brl_tn*d.stock.end_2026_floating_share,d.stock.end_2026_stock_brl_tn*(1-d.stock.end_2026_floating_share)],['2027E',d.stock.end_2027_stock_brl_tn*d.stock.end_2027_floating_share,d.stock.end_2027_stock_brl_tn*(1-d.stock.end_2027_floating_share)]],'bar');
// Remaining numeric exhibits from the original model's results, not HTML.
for(let j=2;j<d.note_tables.length;j++){
 const t=d.note_tables[j];
 let parse=v=>{if(typeof v!=='string')return v;let x=v.replaceAll('−','-').replaceAll(',','').replace(/[¹²³]/g,'');return /^[-+]?\d+(\.\d+)?$/.test(x)?Number(x):v==='—'?null:v};
 tab(chartwb,'Table '+(j+1),t.title,['Component',...t.columns.slice(1)],t.rows.map(r=>[r[0],...r.slice(1).map(parse)]),55);
}
plot(chartwb,'Conditional 12m','Conditional projected fiscal impulse to demand (pp GDP)',['Period','Own','Treasury'],d.scenario_rolling.filter(r=>r[0]==='Own').map(r=>[r[1],r[7],d.scenario_rolling.find(x=>x[0]==='Treasury'&&x[1]===r[1])[7]]));
tab(chartwb,'Revenue revision','Conditional revenue model revisions (not house forecasts)',['Treatment','Year','Measure','Old balance','New balance','Old impulse','New impulse','Revision pp'],d.followup.conditional,49);
tab(chartwb,'Dividend bridge','Dividend cash coverage and classification (BRL bn)',['Item','BRL bn','Evidence','Source'],d.followup.bridge,55).getRange('E:E').format.columnWidth=90;
tab(chartwb,'Sensitivity','Conditional revisions to fiscal impulse (pp GDP)',['Scenario','Measure','2026 impulse revision','2027 impulse revision','Treatment'],d.impulse_sensitivity,48);
chartwb.recalculate();
for(const name of ['01 Rolling impulse','03 Annual impulse','06 Stabilizing primary','07 Debt trajectory','08 Spending','11 Maturities']){
 try{let p=await chartwb.render({sheetName:name,range:'B2:Q26',scale:.8});await fs.writeFile(path.join(out,'preview_'+name.slice(0,2)+'.png'),new Uint8Array(await p.arrayBuffer()))}catch(e){console.log('Preview issue',name,String(e))}
}
let x=await SpreadsheetFile.exportXlsx(chartwb);await x.save(path.join(out,'Brazil_Fiscal_Outlook_Charts.xlsx'));
console.log('Chart workbook exported');
// Add review schedules to exact operational workbook. Only source-verified BNDES detailed entries
// are staged on a separate tab: do not replace locked vintage or stale target-month actuals.
const wb=await SpreadsheetFile.importXlsx(await FileBlob.load(base));
const ms=wb.worksheets.getItem('Monthly');
// Exact observed values replace previous proxy inputs. Never fill November headline with estimates.
for(const [period,col,previous,value,source] of d.followup.actual_updates){
 const [year,month]=period.split('-').map(Number);const r=9+(year-1997)*12+month-1;
 ms.getRange(col+r).values=[[value]];
 if(col==='G')ms.getRange('X'+r).values=[['BNDES detail']];
}
let status=tab(wb,'Review status','Monthly refresh | publication gate',['Measure','Status'],[['Publication',d.publication_status],['Critical failures',d.critical_failures],['Pending releases',d.pending_releases],['Reference date',d.as_of],['Historical master','Previous model preserved; official RTN November and historical revisions applied; full November impulse awaits BCB and other inputs'],['New forecast','Conditional 2026/27 allocations; edit Scenario inputs and refresh Python JSON/HTML'],['Debt','RPF complete annual series; conditional simulation explicitly separate'],['Conditional rolling','Python-generated conditional monthly rolling outputs; rerun pipeline after editing drivers'],['Central method','Beta, elasticity and reference linked from existing Methodology tab']],32);status.getRange('C:C').format.columnWidth=100;
let keys=Object.keys(d.assumptions.scenarios[Object.keys(d.assumptions.scenarios)[0]]);
let names=Object.keys(d.assumptions.scenarios);
let ins=tab(wb,'Scenario inputs','Centralized annual scenario assumptions',['Driver',...names,'Unit','Source','Date'],keys.map(k=>[k,...names.map(n=>d.assumptions.scenarios[n][k]),d.assumptions.metadata[k].unit,d.assumptions.metadata[k].source,d.as_of]),24);
ins.getRange('C6:F'+(5+keys.length)).format.fill='#FFF2CC';ins.getRange('C6:F'+(5+keys.length)).format.font={name:'Arial',size:10,color:'#1F4E79'};ins.getRange('H:H').format.columnWidth=60;
const common=[['BNDES beta',d.assumptions.beta],['Credit benchmark (fraction GDP)',d.assumptions.credit_reference],['Revenue elasticity',d.assumptions.revenue_elasticity],['Oil elasticity',d.assumptions.oil_elasticity]];
ins.getRange('B40:C43').values=common;ins.getRange('C40:C43').formulas=[['=Methodology!C7'],['=Methodology!C17'],['=Methodology!C9'],['=Methodology!C10']];ins.getRange('C40:C43').setNumberFormat('0.000000');
const idx=Object.fromEntries(keys.map((k,i)=>[k,i+6]));
const mt=tab(wb,'Monthly projection','Monthly conditional scenario allocation (BRL bn except gap and Brent)',['Scenario','Month','Status',...keys],d.monthly.map(r=>[r.scenario,r.month,r.status,...keys.map(k=>r[k])]),28);mt.getRange('D:D').format.columnWidth=48;
if(d.followup.rtn_headline){tab(wb,'RTN cash actuals','Official RTN monthly above-line cash (BRL bn)',['Month','Net revenues','Expenditure','Primary balance'],d.followup.rtn_headline,24);}
const fixed=new Set(['rev','expense','primary','div']);
// Formula-driven proportional allocation from editable assumptions. Timing weights from calibrated base; 2026 observed anchors retain their own values.
for(let ni=0;ni<names.length;ni++){
 const n=names[ni],year=Number(n.slice(0,4)),ds=d.assumptions.scenarios[n],ac=letter(3+ni);
 for(let i=0;i<12;i++){
  const r=d.monthly[ni*12+i], row=ni*12+i+6;
  for(let j=0;j<keys.length;j++){
   const k=keys[j],col=letter(5+j),anchor="'Scenario inputs'!"+ac+idx[k],baseVal=ds[k];let f;
   if(['gap','price','ref'].includes(k))f='='+anchor+(Math.abs(r[k]-baseVal)>1e-10?(r[k]-baseVal>=0?'+':'')+(r[k]-baseVal):'');
   else if(year===2026&&fixed.has(k)&&i<(d.followup.scenario_anchor_counts?.[k]??10))continue;
   else if(year===2026&&fixed.has(k)){
    const count=d.followup.scenario_anchor_counts?.[k]??10;
    const sum=d.monthly.slice(ni*12,ni*12+count).reduce((s,x)=>s+x[k],0);
    const rem=baseVal-sum;let weight=Math.abs(rem)>1e-10?r[k]/rem:1/(12-count);
    f='=('+anchor+'-SUM('+col+(ni*12+6)+':'+col+(ni*12+5+count)+'))*'+weight;
   }else if(baseVal!==0)f='='+anchor+'*'+(r[k]/baseVal);
   else if(k==='extra'&&year===2027)f='='+anchor+'*'+(i===0?1:0);
   else if(k==='export'&&year===2027)f='='+anchor+'*'+(i===0?1:0);
   else f='='+anchor+'/12';
   mt.getRange(col+row).formulas=[[f]];
  }
 }
}
const roll=tab(wb,'Scenario rollup','Annual scenario results calculated from monthly allocations',['Metric',...names],keys.map(k=>[k,...names.map((n,ni)=>d.annual_scenarios[ni+2][k])]),36);
for(let ni=0;ni<names.length;ni++){
 let c=letter(3+ni),r1=ni*12+6,r2=r1+11;
 for(let j=0;j<keys.length;j++){
  let k=keys[j],mc=letter(5+j);
  roll.getRange(c+(j+6)).formulas=[['='+(['gap','price','ref'].includes(k)?'AVERAGE':'SUM')+"('Monthly projection'!"+mc+r1+':'+mc+r2+')']];
 }
 let ref=k=>c+idx[k];
 let cycle='=('+ref('rev')+'-'+ref('reclass')+')*(1-EXP(-\'Scenario inputs\'!$C$42*'+ref('gap')+'/100))';
 let oil='='+ref('roy')+'*(EXP(-\'Scenario inputs\'!$C$42*'+ref('gap')+'/100)-('+ref('ref')+'/'+ref('price')+')^\'Scenario inputs\'!$C$43)';
 roll.getRange(c+'40').formulas=[[cycle]];roll.getRange(c+'41').formulas=[[oil]];
 const sum=k=>k.map(ref).join('+');
 roll.getRange(c+'42').formulas=[['='+ref('primary')+'-'+c+'40-'+c+'41-('+sum(['export','atyp','install','relief','cancel','divdev','deposits','balances','concessions','other_rev'])+')+('+sum(['extra','election','aid','other_exp'])+')-'+ref('cal')]];
 roll.getRange(c+'43').formulas=[['='+ref('primary')+'+'+ref('cash_bridge')+'-'+c+'40-'+c+'41-('+sum(['div','claimcash','other_fin'])+')-\'Scenario inputs\'!$C$40*('+ref('credit')+'-\'Scenario inputs\'!$C$41*'+ref('gdp')+')']];
 roll.getRange(c+'44').formulas=[['=100*'+ref('primary')+'/'+ref('gdp')]];roll.getRange(c+'45').formulas=[['=100*'+c+'42/'+ref('gdp')]];roll.getRange(c+'46').formulas=[['=100*'+c+'43/'+ref('gdp')]];
 const pri=ni===1?'C':ni===3?'E':null;
 for(let j=0;j<3;j++){let rr=44+j;let prev=pri?pri+rr:("'Annual Comparison'!D"+[12,31,50][j]);roll.getRange(c+(47+j)).formulas=[['='+prev+'-'+c+rr]]}
}
roll.getRange('B40:B49').values=[['Cyclical revenues (BRL bn)'],['Oil adjustment (BRL bn)'],['Structural primary balance (BRL bn)'],['Demand-equivalent balance (BRL bn)'],['Headline balance (% GDP)'],['Structural balance (% GDP)'],['Demand-equivalent balance (% GDP)'],['Headline impulse (pp GDP)'],['Structural fiscal impulse (pp GDP)'],['Fiscal impulse to demand (pp GDP)']];
roll.getRange('B40:F49').format.font={name:'Arial',size:10,bold:true,color:blue};
const legacy=wb.worksheets.getItem('Annual Comparison');
const akeys=['gdp','rev','expense','primary','cycle','oil','export','atyp','install','relief','cancel','divdev','deposits','balances','concessions','other_rev','extra','election','aid','other_exp','cal','div','claimcash','other_fin','credit','cash_bridge','gap','price','ref','roy','reclass','bridge','struct','demand'];
for(let ni=0;ni<names.length;ni++){
 let dest=letter(5+ni),src=letter(3+ni);
 for(let i=0;i<akeys.length;i++){
  let k=akeys[i],r=57+i,ri=idx[k]||({cycle:40,oil:41,struct:42,demand:43}[k]);
  if(ri)legacy.getRange(dest+r).formulas=[["='Scenario rollup'!"+src+ri]];
  if(k==='bridge')legacy.getRange(dest+r).formulas=[['='+dest+'60-'+dest+'58+'+dest+'59']];
 }
}
for(let col of ['D','E','F','G','H']){
 let prior=({D:'C',E:'D',F:'E',G:'D',H:'G'})[col];
 legacy.getRange(col+'49').formulas=[["=Methodology!$C$7*100*("+col+'81/'+col+'57-'+prior+'81/'+prior+'57)']];
}
tab(wb,'Conditional rolling','Projected rolling 12m balances and impulses (% GDP / pp GDP)',['Scenario','Period','Headline','Structural','Demand eq.','Headline impulse','Structural impulse','Demand impulse','Status'],d.scenario_rolling,22).getRange('J:J').format.columnWidth=55;
let raw=tab(wb,'Verified source data','Official recent data, 2024 to latest available',['Series','Period','Value','Unit','Source'],d.raw_recent,35);raw.getRange('F:F').format.columnWidth=100;
tab(wb,'November sources','November observations / estimates (do not mix scopes)',['Period','Measure','Value','Unit','Status','Source'],d.november,22).getRange('C:C').format.columnWidth=48;
const dv=tab(wb,'Debt funding','Treasury full-year trajectory and conditional own simulation',['Year','Reference DBGG','Initial DBGG','Conditional DBGG','Primary expenditure','Mandatory groups','Discretionary','Required primary','Reference primary'],d.debt.map(r=>[r.year,r.reference,r.initial,r.conditional,r.total,r.mandatory,r.discretionary,r.required,r.central_primary]),20);
dv.getRange('B24:D24').values=[['Scenario','Primary balance','Net financing needs']];dv.getRange('B25:D29').values=d.finance;
const fu=d.followup;
tab(wb,'Source coverage','Data coverage by source and accounting perimeter',['Series','Latest verified','Target','Treatment','Gate'],fu.coverage,42).getRange('E:E').format.columnWidth=88;
tab(wb,'SPE vintage bridge','SPE structural benchmark vintage reconciliation',['Measure','Value'],fu.spe_bridge,60);
tab(wb,'Dividend bridge','Cash reconciliation and extraordinary distribution evidence (BRL bn)',['Item','BRL bn','Evidence','Source'],fu.bridge,59).getRange('E:E').format.columnWidth=100;
tab(wb,'Actual revisions','Verified input upserts to Monthly',['Month','Column','Previous','Actual','Source'],fu.actual_updates,24).getRange('F:F').format.columnWidth=80;
tab(wb,'Rolling revisions','Reconciliation of changed actual rolling metrics',['Month','Royalty delta mn','Credit delta mn','Oil adj pp','Credit adj pp','Old structural','New structural','Old demand bal','New demand bal','Old struct impulse','New struct impulse','Old demand impulse','New demand impulse'],fu.rolling_revision,18);
tab(wb,'Revenue revised scenarios','Conditional revenue revision; prior house scenarios preserved',['Treatment','Year','Measure','Old balance','New balance','Old impulse','New impulse','Revision pp'],fu.conditional,48);
tab(wb,'Revenue model components','Revenue revision decomposition (BRL bn)',['Treatment','Year','Measure','Old','New','Revision'],fu.decomposition,48);
tab(wb,'Revenue monthly inputs','Pinned line-by-line revenue model (BRL bn)',['Treatment','Month','Status','Net revenue','Dividends'],fu.monthly_revenue_view,48);
tab(wb,'Fuel carryover','Treasury 2027 January carryover sensitivity',['Treatment','Cash BRL bn','Structural impulse delta pp','Demand impulse delta pp'],fu.carryover,80);
if(fu.camara){
 const sourceTabs=[
 ['CONOF preliminary','November primary balance, preliminary CONOF (BRL bn)',['Code','Rubric','November','Jan-Nov','Status'],fu.camara,14,[['C',57],['F',55]]],
 ['November RTN bridge','November preliminary to reported RTN (BRL bn)',['Rubric','CONOF / reconstructed','Reported RTN','Difference','Treatment'],fu.november_bridge,57,[['F',90]]],
 ['RTN dividend issuers','Official cash dividend detail through latest RTN (BRL bn)',['Month','Issuer','Cash','Evidence','Classification'],fu.dividend_payer,18,[['C',62],['E',45],['F',65]]],
 ['Dividend event matches','Issuer evidence and aggregated CGU postings (BRL bn)',['Date','Issuer / scope','Cash','Evidence','Treatment'],fu.dividend_events,18,[['C',36],['E',60],['F',120]]],
 ['Fuel evidence','Fuel subsidies by source and accounting treatment (BRL bn)',['Item','Cash / estimate','Evidence'],fu.fuel_evidence,70,[['D',95]]],
 ['SPE forensic','SPE published ledger and ratio discrepancies (BRL bn)',['Year','GDP','Revenue','Expense','Ledger net','Ratio-implied','Residual','Petrobras extra','Residual ex Petrobras'],fu.spe_forensic,16,[]]
 ];
 for(const [name,title,headers,rows,width,widths] of sourceTabs){
   const sh=tab(wb,name,title,headers,rows,width);for(const [c,w] of widths)sh.getRange(c+':'+c).format.columnWidth=w;
 }
}

let audit=tab(wb,'Audit review','Executed tests — publication blocked when critical inputs fail',['Test','Status','Severity','Expected','Observed','Difference','Source','Reference','Action'],d.audit.map(t=>[t.test,t.status,t.severity,String(t.expected??''),String(t.observed??''),t.difference,t.source,t.reference_date,t.action]),48);
audit.getRange('H:H').format.columnWidth=60;audit.getRange('J:J').format.columnWidth=90;
let sm=tab(wb,'Source manifest','Official source retrieval and integrity record',['File','Status','Bytes','SHA256','URL','Error'],d.source_manifest.map(s=>[s.name,s.status,s.bytes??null,s.sha256??null,s.url,s.error??null]),30);sm.getRange('E:E').format.columnWidth=70;sm.getRange('F:F').format.columnWidth=90;
wb.recalculate();
console.log((await wb.inspect({kind:'table',range:'Scenario rollup!B40:F49',include:'values,formulas',tableMaxRows:10,tableMaxCols:5,maxChars:5000})).ndjson);
try{let p=await wb.render({sheetName:'Scenario rollup',range:'B37:F50',scale:1});await fs.writeFile(path.join(out,'preview_rollup.png'),new Uint8Array(await p.arrayBuffer()))}catch(e){console.log('Preview issue',String(e))}
let b=await SpreadsheetFile.exportXlsx(wb);await b.save(path.join(out,'Brasil_Impulso_Fiscal_12m.xlsx'));console.log('Operational review workbook exported');
const before=roll.getRange('D49').values[0][0];
const beta=wb.worksheets.getItem('Methodology').getRange('C7');const old=beta.values[0][0];beta.values=[[old+.01]];wb.recalculate();
const after=roll.getRange('D49').values[0][0];beta.values=[[old]];wb.recalculate();
const restored=roll.getRange('D49').values[0][0];if(Math.abs(after-before)<1e-9||Math.abs(restored-before)>1e-9)throw new Error('Editable driver propagation failed');
await fs.writeFile(path.join(out,'excel_driver_test.json'),JSON.stringify({driver:'Methodology!C7',original:old,changed:old+.01,output:'Scenario rollup!D49',before,after,restored,status:'PASS'},null,2));

