import fs from 'node:fs/promises';
import path from 'node:path';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';

const [jsonPath, benchmarkPath, output, previewDir] = process.argv.slice(2);
const data = JSON.parse(await fs.readFile(jsonPath,'utf8'));
const {columns,rows,prior,cutoff,house}=data;
const frozen=data.prior_basis+' | '+data.prior_vintage;
const status=y=>String(y)+(y+'-12'>cutoff?'E':'A');
const cutLabel=new Date(cutoff+'-01T00:00:00Z').toLocaleDateString('en-GB',{month:'short',year:'2-digit',timeZone:'UTC'}).replace(' ','-');
const workbook=Workbook.create();
const names=['Dashboard','2026-27','Monthly','Rolling 12m','% of GDP','Calendar year','Forecast variance','Benchmarks','Source data','Prior forecast','Methodology'];
const S=Object.fromEntries(names.map(n=>[n,workbook.worksheets.add(n)]));
const navy='#163B54', teal='#27617B', pale='#EAF4FA', light='#DCEAF0', gray='#536A76', green='#176B44', blue='#1557A0', black='#193747';
const fmt='#,##0.0;[Red](#,##0.0);"–"';
const pct='0.00%;[Red](0.00%);"–"';
const intfmt='0';
const col=n=>{let z='';for(;n;n=Math.floor((n-1)/26))z=String.fromCharCode(65+(n-1)%26)+z;return z;};
const letter=Object.fromEntries(columns.map((c,i)=>[c.key,col(i+4)]));
const last=col(columns.length+3), start=9;
const rowIndex=Object.fromEntries(rows.map((r,i)=>[r.month,start+i]));
const dateSerial=m=>Math.round((Date.parse(m+'-01T00:00:00Z')-Date.UTC(1899,11,30))/86400000);
const q=n=>`'${n}'`;
const fref=(sheet,k,r)=>`${q(sheet)}!${letter[k]}${r}`;
const yearRows=rows.filter(r=>r.month.endsWith('-12'));
const focused=rows.filter(r=>r.month>='2026-01');
const actualLast=rowIndex[cutoff];
const groupList=[];
for(let i=0;i<columns.length;i++){let g=columns[i].group;if(!groupList.length||groupList.at(-1).g!==g)groupList.push({g,a:i,b:i});else groupList.at(-1).b=i;}
function textCell(s,a,value){s.getRange(a).values=[[value]];}
function wide(s,title,subtitle,n,options={}){
  const {percent=false,source=false,date=true,forecastStart=null,short=false}=options;
  s.showGridLines=false;
  const end=start+n-1, all=s.getRange(`B2:${last}${end}`);
  all.format.font={name:'Arial',size:10,color:black};
  s.getRange('A:A').format.columnWidth=2.5;
  s.getRange('B:B').format.columnWidth=14;
  s.getRange('C:C').format.columnWidth=22;
  s.getRange(`D:${last}`).format.columnWidth=17;
  s.getRange(`B2:${last}2`).format.fill=navy;
  s.getRange('B2:K2').merge();textCell(s,'B2',title);
  s.getRange('B2').format.font={name:'Arial',size:16,color:'#FFFFFF',bold:true};
  s.getRange('B2').format.rowHeight=27;
  s.getRange('B3:K3').merge();textCell(s,'B3',s.name+' | Brazil central government (RTN, above the line)');
  s.getRange('B3').format.font={name:'Arial',size:11,color:teal,bold:true};
  s.getRange('B5:Q5').merge();textCell(s,'B5',subtitle);
  s.getRange('B5').format.font={name:'Arial',size:10,color:gray,italic:true};
  s.getRange('B5').format.rowHeight=19;
  s.getRange(`B7:${last}7`).format.fill=navy;
  s.getRange(`B7:${last}7`).format.font={name:'Arial',size:10,bold:true,color:'#FFFFFF'};
  textCell(s,'B7',date?'Period':'Comparison');
  for(const g of groupList){const a=col(g.a+4),b=col(g.b+4);if(a!==b)s.getRange(`${a}7:${b}7`).merge();textCell(s,`${a}7`,g.g);}
  s.getRange(`B8:${last}8`).values=[[date?'Month / year':'Series','Status',...columns.map(c=>c.label.replace(/\n/g,' '))]];
  const hdr=s.getRange(`B8:${last}8`);hdr.format.fill=light;hdr.format.font={name:'Arial',size:10,bold:true,color:navy};hdr.format.wrapText=true;hdr.format.verticalAlignment='center';hdr.format.rowHeight=44;
  s.getRange(`B9:${last}${end}`).format.rowHeight=14;
  if(date)s.getRange(`B9:B${end}`).setNumberFormat('mmm-yy');
  s.getRange(`D9:${last}${end}`).setNumberFormat(percent?pct:fmt);
  s.getRange(`${letter.gdp}9:${letter.gdp}${end}`).setNumberFormat(fmt);
  if(source)s.getRange(`D9:${last}${end}`).format.font={name:'Arial',size:10,color:blue};
  else s.getRange(`D9:${last}${end}`).format.font={name:'Arial',size:10,color:green};
  if(forecastStart!==null&&forecastStart<=end){s.getRange(`B${forecastStart}:${last}${end}`).format.fill=pale;s.getRange(`C${forecastStart}:C${end}`).format.font={name:'Arial',size:10,color:blue,bold:true};}
  for(const k of ['primary','net','expense','gross','transfers','admin','nonadmin','pension','personnel','other_mand','flow','disc']){
    s.getRange(`${letter[k]}8`).format.fill='#BAD3DF';
    s.getRange(`${letter[k]}9:${letter[k]}${end}`).format.font={name:'Arial',size:10,color:source?blue:black,bold:true};
  }
  s.freezePanes.freezeRows(8);s.freezePanes.freezeColumns(3);
}
function periods(s, rr, statusFn=r=>r.status){s.getRange(`B9:C${8+rr.length}`).values=rr.map(r=>[dateSerial(r.month),statusFn(r)]);}
function writeValues(s,rr){periods(s,rr);s.getRange(`D9:${last}${8+rr.length}`).values=rr.map(r=>columns.map(c=>r.values[c.key]??null));}
function writeFormulas(s,matrix){s.getRange(`D9:${last}${8+matrix.length}`).formulas=matrix;}
function sourceLink(c,r,sheet='Source data'){
  const ref=fref(sheet,c.key,r);return c.kind==='memo'?`=IF(COUNT(${ref})=0,"",${ref})`:`=${ref}`;
}

wide(S['Source data'],'Brazil | Fiscal source data','R$ million, nominal. Extracted RTN table 1.2 through '+cutLabel+'; calibrated estimates thereafter. Blue values = inputs.',rows.length,{source:true,forecastStart:actualLast+1});
writeValues(S['Source data'],rows);
wide(S['Prior forecast'],'Brazil | Prior fiscal vintage','R$ million. Frozen prior | '+frozen+'. Company dividends not estimated.',prior.length,{source:true,forecastStart:start+prior.filter(r=>r.status==='Actual').length});
writeValues(S['Prior forecast'],prior);
console.log('source inputs written');

wide(S.Monthly,'Brazil | Central government primary accounts','R$ million, nominal. Jan-1997 to Dec-2027 | Actual through '+cutLabel+'; blue band = forecast. Positive expenditure and transfers.',rows.length,{forecastStart:actualLast+1});
periods(S.Monthly,rows);
writeFormulas(S.Monthly,rows.map((r,i)=>columns.map(c=>{
  const rn=start+i;
  if(!c.parts)return sourceLink(c,rn);
  return '='+c.parts.map((k,j)=>(k.startsWith('-')?'-':j?'+':'')+letter[k.replace(/^-/,'')]+rn).join('');
})));
wide(S['2026-27'],'Brazil | Monthly forecast 2026–27','R$ million. Same columns and definitions as Monthly, focused on current forecast years. Latest release: '+cutLabel+'.',focused.length,{forecastStart:start+focused.filter(r=>r.month<=cutoff).length});
periods(S['2026-27'],focused);
writeFormulas(S['2026-27'],focused.map(r=>columns.map(c=>sourceLink(c,rowIndex[r.month],'Monthly'))));
console.log('monthly views written');

wide(S['Rolling 12m'],'Brazil | Central government rolling 12 months','R$ million, nominal. Sum of twelve monthly flows; GDP is the 12-month nominal GDP level. Forecast = window contains projected months.',rows.length,{forecastStart:actualLast+1});
periods(S['Rolling 12m'],rows,(r)=>r.status==='Forecast'?'Mixed / forecast':r.status);
writeFormulas(S['Rolling 12m'],rows.map((r,i)=>columns.map(c=>{
  const rn=start+i,cl=letter[c.key];
  if(c.kind==='gdp')return `=Monthly!${cl}${rn}`;
  if(i<11)return null;
  const range=`Monthly!${cl}${rn-11}:${cl}${rn}`;
  return c.kind==='memo'?`=IF(COUNT(${range})=12,SUM(${range}),"")`:`=SUM(${range})`;
})));
wide(S['% of GDP'],'Brazil | Central government (% of GDP)','Rolling 12-month fiscal flows divided by 12-month nominal GDP. GDP column remains R$ million, not a ratio.',rows.length,{percent:true,forecastStart:actualLast+1});
periods(S['% of GDP'],rows,r=>r.status==='Forecast'?'Mixed / forecast':r.status);
writeFormulas(S['% of GDP'],rows.map((r,i)=>columns.map(c=>{
  const rn=start+i,rf=fref('Rolling 12m',c.key,rn),g=fref('Rolling 12m','gdp',rn);
  if(c.kind==='gdp')return `=${g}`;
  if(i<11)return null;
  return c.kind==='memo'?`=IF(COUNT(${rf})=0,"",${rf}/${g})`:`=${rf}/${g}`;
})));
console.log('rolling and GDP views written');

wide(S['Calendar year'],'Brazil | Calendar-year fiscal accounts','R$ million, nominal. December 12-month reading = calendar-year total. Status reflects whether any fiscal month is projected.',yearRows.length,{forecastStart:9+yearRows.filter(r=>r.month<=cutoff).length});
periods(S['Calendar year'],yearRows,r=>r.month>cutoff?'Actual + forecast':r.status);
S['Calendar year'].getRange(`B9:B${8+yearRows.length}`).setNumberFormat('yyyy');
writeFormulas(S['Calendar year'],yearRows.map(r=>columns.map(c=>sourceLink(c,rowIndex[r.month],'Rolling 12m'))));

wide(S['Forecast variance'],'Brazil | Changes versus frozen prior vintage','R$ million. Latest less frozen prior | '+frozen+'. GDP held fixed. Higher expenditure or transfers lower the primary balance.',prior.length+3,{forecastStart:start+prior.filter(r=>r.month<=cutoff).length});
periods(S['Forecast variance'],prior,r=>r.month<=cutoff?(r.status==='Actual'?'Actual revision':r.status==='Provisional'?'Provisional → actual':'Actual vs forecast'):'Forecast revision');
writeFormulas(S['Forecast variance'],prior.map((r,i)=>columns.map(c=>{
 const now=fref('Monthly',c.key,rowIndex[r.month]),old=fref('Prior forecast',c.key,start+i);
 return c.kind==='memo'?`=IF(COUNT(${now},${old})=2,${now}-${old},"")`:`=${now}-${old}`;
})));

const vs=S['Forecast variance'];
for(let y=2026;y<=2027;y++){
 const r=34+y-2026,a=9+(y-2026)*12,b=a+11;
 vs.getRange(`B${r}:C${r}`).values=[[`${y} total`,'Annual revision']];
 vs.getRange(`D${r}:${last}${r}`).formulas=[columns.map(c=>{
  const cl=letter[c.key],range=`${cl}${a}:${cl}${b}`;
  return c.kind==='gdp'?`=${cl}${b}`:c.kind==='memo'?`=IF(COUNT(${range})=12,SUM(${range}),"")`:`=SUM(${range})`;
 })];
 vs.getRange(`B${r}:${last}${r}`).format.fill=light;
 vs.getRange(`B${r}:${last}${r}`).format.font={name:'Arial',size:10,bold:true,color:navy};
}

// Source benchmark cells are only populated at the published matching aggregation.
const benchmarkLines=(await fs.readFile(benchmarkPath,'utf8')).trim().split(/\r?\n/).slice(1).map(r=>r.split(','));
const bmap=new Map(benchmarkLines.map(r=>[`${r[0]}|${r[1]}|${r[2]}`,r]));
const smLines=(await fs.readFile(path.join(path.dirname(benchmarkPath),'summary.csv'),'utf8')).trim().split(/\r?\n/).map(r=>r.split(','));
const summary=new Map(smLines.slice(1).map(r=>[r[0],Object.fromEntries(smLines[0].map((k,i)=>[k,r[i]]))]));
const bvalue=(y,c,which)=>{
 if(which===4&&['primary','net','expense'].includes(c.key)){const k={primary:'IFI_reported_primary',net:'IFI_net',expense:'IFI_spend'}[c.key],v=summary.get(String(y))?.[k];if(v!=null&&v!=='')return +v*1000;}
 if(which===5&&c.key in house[y].treasury)return house[y].treasury[c.key]*1000;
 if(!c.model)return null;const r=bmap.get(`${y}|${c.model[0]}|${c.model[1]}`);return r&&r[which]!==''?+r[which]*1000:null;
};
const bs=S.Benchmarks;
wide(bs,'Brazil | Model and benchmark comparison','R$ million. The Treasury reports its primary balance separately. Rounded net revenue less spending can differ from the published balance.',10,{source:true,date:false});
for(let year of [2026,2027]){
 const rn=9+(year-2026)*5, ar=9+year-1997;
 bs.getRange(`B${rn}:C${rn+4}`).values=[[String(year),year+'-12'>cutoff?'Calibrated forecast':'RTN outturn'],[String(year),'IFI'],[String(year),'Government RPF'],[String(year),'Latest less IFI'],[String(year),'Latest less RPF']];
 bs.getRange(`D${rn}:${last}${rn}`).formulas=[columns.map(c=>sourceLink(c,ar,'Calendar year'))];
 bs.getRange(`D${rn+1}:${last}${rn+2}`).values=[columns.map(c=>bvalue(year,c,4)),columns.map(c=>bvalue(year,c,5))];
 bs.getRange(`D${rn+3}:${last}${rn+4}`).formulas=[1,2].map(j=>columns.map(c=>`=IF(COUNT(${letter[c.key]}${rn},${letter[c.key]}${rn+j})=2,${letter[c.key]}${rn}-${letter[c.key]}${rn+j},"")`));
 bs.getRange(`B${rn}:${last}${rn}`).format.fill=pale;
}

console.log('annual, variance, and benchmark views written');

function narrow(s,title,sub,widths){
 s.showGridLines=false;s.getRange('A:A').format.columnWidth=2.5;
 for(const [cl,w] of Object.entries(widths))s.getRange(`${cl}:${cl}`).format.columnWidth=w;
 const end=Object.keys(widths).at(-1);
 s.getRange(`B2:${end}2`).merge();s.getRange(`B2:${end}2`).format.fill=navy;textCell(s,'B2',title);s.getRange('B2').format.font={name:'Arial',size:17,color:'#FFFFFF',bold:true};s.getRange('B2').format.rowHeight=28;
 s.getRange(`B4:${end}4`).merge();textCell(s,'B4',sub);s.getRange('B4').format.font={name:'Arial',size:10,color:gray,italic:true};s.getRange('B4').format.rowHeight=20;
}
const ds=S.Dashboard;
narrow(ds,'Brazil | Central government fiscal forecast','RTN release: '+cutLabel+' | Updated '+data.asof+' | R$ billion unless indicated',{B:38,C:17,D:17,E:26,F:17,G:20});
ds.getRange('B6:G6').values=[['Fiscal metric',cutLabel,'12m '+cutLabel,'2025',status(2026),status(2027)]];
const dashKeys=[['Primary balance','primary'],['Net revenue','net'],['Primary expenditure','expense'],['Gross revenue','gross'],['RFB-administered revenue','admin'],['RGPS contributions','rgps_rev'],['Non-administered revenue','nonadmin'],['Dividends','dividends'],['Natural resources','natural_resources'],['Revenue sharing','transfers'],['RGPS benefits','pension'],['Personnel and payroll','personnel'],['Other mandatory expenditure','other_mand'],['Mandatory flow-controlled','flow'],['Discretionary expenditure','disc']];
const y25=9+2025-1997,y26=y25+1,y27=y25+2;
ds.getRange(`B7:B${6+dashKeys.length}`).values=dashKeys.map(([l])=>[l]);
ds.getRange(`C7:G${6+dashKeys.length}`).formulas=dashKeys.map(([l,k])=>[`=${fref('Monthly',k,actualLast)}/1000`,`=${fref('Rolling 12m',k,actualLast)}/1000`,...[y25,y26,y27].map(r=>`=${fref('Calendar year',k,r)}/1000`)]);
ds.getRange('B22:G22').values=[['Primary balance (% GDP)',null,null,null,null,null]];
ds.getRange('D22:G22').formulas=[[`=${fref('% of GDP','primary',actualLast)}`,...[y25,y26,y27].map(r=>`=${fref('Calendar year','primary',r)}/${fref('Calendar year','gdp',r)}`)]];
ds.getRange('B25:G25').values=[['Forecast review',status(2026),status(2027),'Primary bridge (R$ bn)',status(2026),status(2027)]];
ds.getRange('B26:B34').values=[['Latest primary (R$ bn)'],['Frozen prior primary (R$ bn)'],['Revision (R$ bn)'],['IFI primary (R$ bn)'],['House anchor (% GDP)'],['House anchor (R$ bn)'],['Latest less anchor (R$ bn)'],['Prior house reference, pre-PEC'],['GDP at approval (R$ bn)']];
ds.getRange('E26:E33').values=[['Bottom-up'],['Recurring taxes'],['RGPS benefits'],['BPC'],['Tax reconciliation'],['Net adjustment'],['After adjustment'],['Check vs latest']];
ds.getRange('C26:D26').formulas=[[`=F7`,`=G7`]];
ds.getRange('C27:D27').formulas=[[`=SUM('Prior forecast'!D9:D20)/1000`,`=SUM('Prior forecast'!D21:D32)/1000`]];
ds.getRange('C28:D28').formulas=[['=C26-C27','=D26-D27']];
ds.getRange('C29:D29').formulas=[[`='Benchmarks'!D10/1000`,`='Benchmarks'!D15/1000`]];
textCell(ds,'D33',-.006);
for(const [y,left,right] of [[2026,'C','F'],[2027,'D','G']]){
 const p=house[y];
 textCell(ds,left+'30',p.anchor);
 textCell(ds,left+'34',p.gdp);
 ds.getRange(left+'31:'+left+'32').formulas=[['='+left+'30*'+left+'34'],['=ROUND('+left+'26-'+left+'31,6)']];
 ds.getRange(right+'26:'+right+'30').values=[[p.baseline],[p.tax],[p.pension],[p.bpc],[p.revision]];
 ds.getRange(right+'31:'+right+'33').formulas=[['=SUM('+right+'27:'+right+'30)'],['='+right+'26+'+right+'31'],['=ROUND('+right+'32-'+left+'26,6)']];
}
ds.getRange('B35:G35').merge();textCell(ds,'B35','Frozen prior | '+frozen);
ds.getRange('B36:G36').merge();textCell(ds,'B36','Adjustments apply only to forecast cash. Closed years show RTN outturns and the difference from the original call.');
ds.getRange('B38:G38').merge();textCell(ds,'B38','All totals are above-the-line RTN; do not mix with BCB below-the-line primary series.');
ds.getRange('B6:G38').format.font={name:'Arial',size:10,color:black};
ds.getRange('B6:G38').format.rowHeight=14;
for(const r of [6,25]){ds.getRange(`B${r}:G${r}`).format.fill=navy;ds.getRange(`B${r}:G${r}`).format.font={name:'Arial',size:10,color:'#FFFFFF',bold:true};ds.getRange(`B${r}:G${r}`).format.rowHeight=20;}
for(const r of [7,22,26,28,32]){ds.getRange(`B${r}:G${r}`).format.fill=light;ds.getRange(`B${r}:G${r}`).format.font={name:'Arial',size:10,color:navy,bold:true};}
ds.getRange('F8:G21').format.fill=pale;ds.getRange('C7:G21').setNumberFormat(fmt);ds.getRange('D22:G22').setNumberFormat(pct);ds.getRange('C26:D34').setNumberFormat(fmt);ds.getRange('F26:G33').setNumberFormat(fmt);ds.getRange('C30:D30').setNumberFormat(pct);ds.getRange('D33').setNumberFormat(pct);
ds.getRange('C30:D30').format.font={name:'Arial',size:10,color:blue};ds.getRange('D33').format.font={name:'Arial',size:10,color:blue};

const ms=S.Methodology;
narrow(ms,'Brazil | Source notes and reconciliation','Definitions, sources and controls for updating the tracker each month.',{B:38,C:32,D:28,E:28,F:28});
const notes=[
 ['Source / definition','Details'],
 ['Fiscal actuals','Tesouro Nacional, Resultado do Tesouro Nacional (RTN), historical table 1.2, release '+cutLabel+'; original XLSX: '+data.rtn_name+'.'],
 ['Coverage','Central government, above the line; current prices, R$ million. Actual months Jan-1997 to '+cutLabel+'. No below-the-line BCB primary data mixed in.'],
 ['GDP','BCB SGS 4382 rolling nominal GDP through '+data.gdp_cutoff+'.'],
 ['GDP projections','Use the GDP assumptions in the dashboard until reported GDP is available. Interim rolling GDP follows the approved monthly allocation shares.'],
 ['Calibrated forecast','Updated '+data.asof+'. Tax, RGPS and BPC adjustments apply only to projected cash. Tax reconciliation separately offsets RTN and model revisions in open years.'],
 ['Prior vintage',''+frozen+'. GDP held fixed for fiscal revisions.'],
 ['IFI / RPF','IFI and RPF detail from the integrated release. Treasury totals from the December 2026 RPF scenario in inputs/assumptions.json. Primary reported separately.'],
 ['Reconciliation columns','Preserve RTN historical classification and differences between available subtotals and lower-level rubrics, including legacy programmed expenditure.'],
 ['Revenue sharing','Displayed as positive outflow deducted from gross revenue. Expenditure also positive. Memo series overlap totals and must not be added.'],
 ['Dividends','Company-level actuals from RTN. Company-level forecast not allocated; blank instead of zero. Aggregate dividends are projected.'],
 ['Rolling windows','Fiscal amounts sum the most recent 12 months. First 11 months have no complete 12-month window. Memo series blank if any monthly observation missing.'],
 ['Monthly update','Run fiscal_refresh/run.py to update, recalculate and validate both workbooks.'],
 ['Status','Actual = RTN. Forecast = calibrated estimate. Mixed / forecast = rolling window with at least one forecast month.'],
 ['House anchors','Central government before exclusions. Dashboard rows 30–31 use policy.json (29 Dec 2026) and GDP at approval. Observed GDP replaces the proxy for reported ratios.'],
 ['Source links','https://www.tesourotransparente.gov.br/publicacoes/resultado-do-tesouro-nacional-rtn/ ; https://api.bcb.gov.br/dados/serie/bcdata.sgs.4382/dados?formato=json']
];
for(let i=0;i<notes.length;i++){const r=i+6;textCell(ms,`B${r}`,notes[i][0]);ms.getRange(`C${r}:F${r}`).merge();textCell(ms,`C${r}`,notes[i][1]);ms.getRange(`B${r}:F${r}`).format.rowHeight=i===0?20:34;}
ms.getRange('B6:F21').format.font={name:'Arial',size:10,color:black};ms.getRange('B6:F21').format.wrapText=true;ms.getRange('B6:F6').format.fill=navy;ms.getRange('B6:F6').format.font={name:'Arial',size:10,color:'#FFFFFF',bold:true};
ms.getRange('B24:F24').values=[['Reconciliation checks (R$ mn)','Actual','Calculated','Difference','Status']];
ms.getRange('B25:B29').values=[[cutLabel+' primary'],[cutLabel+' net revenue'],[cutLabel+' spending'],['2026 total balance'],['2027 total balance']];
const checks=[['primary',actualLast],['net',actualLast],['expense',actualLast]];
for(let i=0;i<checks.length;i++){const r=25+i,[k,rr]=checks[i];ms.getRange(`C${r}:D${r}`).formulas=[[`=${fref('Source data',k,rr)}`,`=${fref('Monthly',k,rr)}`]];}
for(let y=2026;y<=2027;y++){const r=28+y-2026,a=rowIndex[`${y}-01`],b=rowIndex[`${y}-12`];ms.getRange(`C${r}:D${r}`).formulas=[[`=SUM('Source data'!D${a}:D${b})`,`=${fref('Calendar year','primary',9+y-1997)}`]];}
for(let r=25;r<=29;r++)ms.getRange(`E${r}:F${r}`).formulas=[[`=D${r}-C${r}`,`=IF(ABS(E${r})<0.05,"PASS","CHECK")`]];
ms.getRange('B24:F24').format.fill=navy;ms.getRange('B24:F24').format.font={name:'Arial',size:10,color:'#FFFFFF',bold:true};ms.getRange('B25:F29').format.font={name:'Arial',size:10,color:black};ms.getRange('B25:F29').format.rowHeight=14;ms.getRange('C25:E29').setNumberFormat('0.000;[Red](0.000);"–"');

console.log('recalculating');
workbook.recalculate();
console.log('dashboard',JSON.stringify(ds.getRange('B26:D33').values));
console.log('checks',JSON.stringify(ms.getRange('B25:F29').values));
const outfile=await SpreadsheetFile.exportXlsx(workbook);await outfile.save(output);
console.log('exported',output);
if(previewDir){
 await fs.mkdir(previewDir,{recursive:true});
 const ranges={'Dashboard':'B2:G38','2026-27':'B2:K20','Monthly':'B2:K20','Rolling 12m':'B2:K25','% of GDP':'B2:K25','Calendar year':'B2:K20','Forecast variance':'B2:K20','Benchmarks':'B2:K18','Source data':'B2:K20','Prior forecast':'B2:K20','Methodology':'B2:F29'};
 for(const name of names){try{const blob=await workbook.render({sheetName:name,range:ranges[name],scale:1,format:'png'});await fs.writeFile(path.join(previewDir,name.replaceAll('/','_').replaceAll('%','pct')+'.png'),new Uint8Array(await blob.arrayBuffer()));}catch(e){console.error('preview',name,e.message);}}
}
