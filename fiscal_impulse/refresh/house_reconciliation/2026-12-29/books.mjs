// Fiscal tracker workbook refresh. Extends the original monthly model and preserves
// the annual formula layout of fiscal_impulse/refresh/build_workbooks.mjs.
import fs from 'node:fs/promises';
import {Workbook, FileBlob, SpreadsheetFile} from '@oai/artifact-tool';
const d=JSON.parse(await fs.readFile('inputs.json','utf8'));
const {prior,flow,keys,policy,monthly_plan:plan,monthly_scenarios:monthly,exhibits}=d;
const blue='#163E65', teal='#007975', brown='#A35E33', gray='#596879', black='#142E42';
const numeric='#,##0.0000;(#,##0.0000);0.0000',nominal='#,##0.000;(#,##0.000);0.000';
const letter=n=>{let s='';while(n){n--;s=String.fromCharCode(65+n%26)+s;n=Math.floor(n/26)}return s};
const cell=(s,a,v)=>s.getRange(a).values=[[v]];
const fx=(s,a,f)=>s.getRange(a).formulas=[['='+f]];
const width=(s,c,n)=>s.getRange(c+'2').format.columnWidth=n;
const font=(color=black,bold=false,size=10)=>({name:'Arial',size,bold,color});
const error=(ok,s)=>{if(!ok)throw new Error(s)};
const sr=(name,ref)=>`'${name}'!${ref}`;
const preview=process.env.BOOKS_PREVIEW;
async function finish(w,path,name,area){
 w.recalculate();
 const check=await w.inspect({kind:'table',range:name+'!'+area,include:'values,formulas',maxChars:650});
 console.log(check.ndjson);
 const errors=await w.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:5},maxChars:320});
 console.log(errors.ndjson);
 if(preview){
   await fs.mkdir(preview,{recursive:true});
   for(const s of w.worksheets.items){
    const img=await w.render({sheetName:s.name,range:s.name.startsWith('fig')?'A1:N25':s.name==='bridge'?'A1:C26':s.name==='method'?'A1:D14':s.name==='Calibration'?'A1:E25':'A1:H15',scale:.8});
    await fs.writeFile(preview+'/'+s.name+'.png',new Uint8Array(await img.arrayBuffer()));
   }
 }
 const f=await SpreadsheetFile.exportXlsx(w);
 await f.save(path);
 console.log(path+' exported');
}
function tab(w,name,title,headers,rows,widths=[],last=letter(headers.length+1)){
 const s=w.worksheets.add(name),lc=letter(headers.length+1),n=rows.length+5;
 s.showGridLines=false;
 width(s,'A',2.83203125);
 s.getRange('B2:'+last+Math.max(n,6)).format={font:font(),verticalAlignment:'center',rowHeight:14};
 cell(s,'B2',title);cell(s,'B3',name);
 s.getRange('B2:'+last+'2').format.borders={bottom:{style:'thin',color:'#9CACBA'}};
 s.getRange('B2').format.font=font(blue,true,14);s.getRange('B2').format.rowHeight=22;
 s.getRange('B3').format.font=font(gray);
 const head=s.getRange('B5:'+lc+'5');
 head.values=[headers];head.format={fill:blue,font:font('#FFFFFF',true),wrapText:true,rowHeight:32,horizontalAlignment:'center',verticalAlignment:'center'};
 headers.forEach((_,i)=>width(s,letter(i+2),widths[i]??16));
 if(rows.length){
  s.getRange('B6:'+lc+n).values=rows;
  if(headers.length>1){
   const body=s.getRange('C6:'+lc+n);
   body.setNumberFormat(numeric);body.format.horizontalAlignment='right';
  }
 }
 if(n>26){s.freezePanes.freezeRows(5);s.freezePanes.freezeColumns(2)}
 return s;
}
function band(s,r,c,last){
 const b=s.getRange(c+r+':'+last+r);
 b.format.fill='#E1ECF5';b.format.font=font(blue,true);
}
function note(s,row,text,from='B',to='H',height=28){
 const r=s.getRange(from+row+':'+to+row);
 r.merge();cell(s,from+row,text);
 r.format={font:{...font(gray),italic:true},wrapText:true,verticalAlignment:'center',horizontalAlignment:'left',rowHeight:height};
}
function chart(s,t){
 const n=t.rows.length+5,lc=letter(t.columns.length+1),bar=t.kind==='bar';
 const c=s.charts.add(t.kind,s.getRange('B5:'+lc+n));
 const labels={fig1:'Fiscal impulses, pp of GDP',fig2:'Gross general government debt, % of GDP',fig3:'Central government primary balances, % of GDP',fig4:'Federal debt maturities, R$bn'};
 c.title=labels[t.id];c.titleTextStyle.fontSize=13;c.titleTextStyle.typeface='Arial';
 c.legend={position:'top',textStyle:{typeface:'Arial',fontSize:11}};
 c.hasLegend=t.columns.length>2;
 c.xAxis={axisType:'textAxis',textStyle:{typeface:'Arial',fontSize:10},majorGridlines:null,tickLabelInterval:Math.max(1,Math.ceil(t.rows.length/12)),tickLabelPosition:'low'};
 c.yAxis={numberFormatCode:t.id==='fig4'?'0':'0.0',numberFormatSourceLinked:false,textStyle:{typeface:'Arial',fontSize:11},majorGridlines:{fill:'#EAEFF2',width:1},...(t.id==='fig2'?{min:75}:{}),...(t.id==='fig4'?{min:0}:{})};
 if(bar)c.barOptions={direction:'column',grouping:'clustered',gapWidth:60,overlap:0};
 c.series.items.forEach((ser,i)=>{
   const color=[blue,brown,teal,gray][i%4];
   if(!bar)ser.line={fill:color,style:'solid',width:2.3};else ser.fill=color;
 });
 c.setPosition('G5','N23');
}
async function charts(){
 const w=Workbook.create({defaultFont:'Arial'});
 for(const item of [...exhibits.charts,...exhibits.tables]){
  const t=item,id=t.id,lc=letter(t.columns.length+1),n=t.rows.length+5;
  const sizes={method:[45,48,57],bridge:[91,21],t1:[51,15,15,15,15,15,15],t2:[51,15,15,15,15,15,15],t3:[31,18,18,18,18,18],fig1:[15,17,17,17],fig2:[14,17,17],fig3:[14,18,19],fig4:[14,20]};
  const s=tab(w,id,t.title,t.columns,t.rows,sizes[id],t.kind?'N':lc);
  s.tabColor=t.kind?blue:teal;
  if(t.kind){
    for(let k=7;k<=14;k++)width(s,letter(k),12);
    width(s,'F',3);chart(s,t);
    note(s,25,t.unit,'G','N',26);note(s,26,t.source.replace('Dashed lines show November','The last two points show November'),'G','N',64);
  }else{
    if(id==='method'){
      s.getRange('B6:D'+n).format.horizontalAlignment='left';
      s.getRange('B6:D'+n).format.wrapText=true;
      s.getRange('B6:D'+n).format.rowHeight=36;
    }else if(id==='bridge'){
      s.getRange('C6:C'+n).setNumberFormat(numeric);
      for(const j of t.totals||[])band(s,j+6,'B','C');
    }else{
      const short='#,##0.0;(#,##0.0);0.0';
      s.getRange('C6:'+lc+'6').setNumberFormat(short);
      if(id==='t3'){
        s.getRange('C7:G7').setNumberFormat(short);
        for(const c of ['D','E','F','G']) fx(s,c+'7','$C7+$C6-'+c+'6');
      }else{
        s.getRange('C7:H'+n).setNumberFormat('#,##0.00;(#,##0.00);0.00');
        s.getRange('C'+n+':H'+n).setNumberFormat(numeric);
        s.getRange('B6:B'+n).format.wrapText=true;
        for(const [i,r] of t.rows.entries())if(r[0].length>43)s.getRange('B'+(i+6)).format.rowHeight=27;
      }
    }
    for(const j of t.totals||[])band(s,j+6,'B',lc);
    const caption=id==='t1'?t.source+' ¹ The historical bridge reconciles RTN cash data with the central bank balance. Treasury totals reflect rounding. Our calibration is included in recurring flows.':t.source;
    note(s,n+2,t.unit,'B',lc,30);note(s,n+3,caption,'B',lc,Math.max(36,18*Math.ceil(caption.length/(id==='bridge'?88:100))));
  }
 }
 // One common headline block, with each impulse linked to the preceding balance
 // in its own scenario. The 2026 STN comparison also uses the actual 2025 level.
 const a=w.worksheets.getItem('t1'),b=w.worksheets.getItem('t2');
 for(let j=3;j<=8;j++){
  const col=letter(j),last=j===7?'D':letter(j-1);
  fx(a,col+'10',col+'7-'+col+'8+'+col+'9');
  for(let r=6;r<=(j===3?10:13);r++)fx(b,col+r,sr('t1',col+r));
  if(j===3)continue;
  fx(a,col+'11',last+'10-'+col+'10');
  for(const [sheet,row] of [[a,29],[b,19]]){
   fx(sheet,col+row,last+row+'-SUM('+col+'11:'+col+(row-1)+')');
   fx(sheet,col+(row+1),last+row+'-'+col+row);
  }
 }
 await finish(w,'Brazil_Fiscal_Outlook_Charts.xlsx','t1','B28:H30');
}
const years=['2026','2027'], months=[...new Set(plan.map(r=>r.month))].sort();
const byMonth=new Map(months.map(m=>[m,new Map(plan.filter(r=>r.month===m).map(r=>[r.block+'.'+r.rubric,r]))]));
const lines=[...byMonth.get(months[0]).keys()];
const lc=letter(lines.length+3),cat=k=>letter(4+lines.indexOf(k));
const pcs={revenue:'revenue.net',rgps:'expenditure.rgps',bpc:'expenditure.bpc'};
const amounts=Object.fromEntries(years.map(year=>[year,Object.fromEntries(Object.entries(pcs).map(([k,key])=>[k,months.filter(m=>m.startsWith(year)).reduce((a,m)=>a+byMonth.get(m).get(key).calibration,0)]))]));
const driver=(m,k)=>k==='expenditure.rgps'?'rgps':k==='expenditure.bpc'?'bpc':k.startsWith('revenue.')?'revenue':null;
const forecast=m=>byMonth.get(m).get('balance.primary').status!=='RTN_actual';
function calibration(w){
 const cal=tab(w,'Calibration','Annual calibration and recurring adjustments',['House assumptions','2026E','2027E','Treatment'],[
 ['Nominal GDP (R$bn)',...years.map(y=>policy.years[y].gdp),'Denominator for the primary balance before target exclusions.'],
 ['Primary balance (% GDP)',...years.map(y=>policy.years[y].primary_pct),'Forecast anchor, before exclusions.'],
 ['Tax revenue reduction (R$bn)',...years.map(y=>policy.years[y].revenue),'Only recurring tax receipts enter the allocation.'],
 ['Pension benefits increase (R$bn)',...years.map(y=>policy.years[y].rgps),'RGPS. Judicial payments keep their original timing.'],
 ['BPC increase (R$bn)',...years.map(y=>policy.years[y].bpc),'Ordinary means-tested benefits.'],
 ['Tax reduction after revisions (R$bn)',null,null,'Approved reduction plus the reconciliation for new inputs.'],
 ['Of which revisions (R$bn)',...years.map(y=>-amounts[y].revenue-policy.years[y].revenue),'Includes source precision at the annual anchor.'],
 ['Recurring dividends (R$bn)',policy.dividend_reference,null,'The benchmark applies only to 2026. All dividends come out of demand.'],
 ['BNDES additionality',null,null,'Shared with Methodology, cell C7.'],
 ['BNDES reference (GDP fraction)',null,null,'Normalization of the level. It cancels in the impulse.'],
 ['Revenue elasticity',null,null,'Applied once, using the pre-calibration cyclical base.'],
 ['Oil elasticity',null,null,'Applies to selected oil receipts.'],
 ['Required inputs missing',null,null,'Zero means all five annual drivers are present.']
 ],[39,18,18,78]);
 cal.tabColor=brown;
 cal.getRange('E6:E18').format.horizontalAlignment='left';cal.getRange('E6:E18').format.wrapText=true;
 cal.getRange('E6:E18').format.rowHeight=25;
 for(const r of ['C6:D10','C12:D12','C13']){cal.getRange(r).format.fill='#FFF2CC';cal.getRange(r).format.font=font('#124BA1')}
 cal.getRange('C8:D13').setNumberFormat('#,##0.000000;(#,##0.000000);0.000000');
 for(const c of ['C','D']){
  fx(cal,c+'11',c+'8+'+c+'12');fx(cal,c+'18','5-COUNT('+c+'6:'+c+'10)');
 }
 for(const [i,j] of [[14,7],[15,17],[16,9],[17,10]])fx(cal,'C'+i,'Methodology!C'+j);
 cal.getRange('C18:D18').setNumberFormat('0');
 cal.getRange('C18:D18').conditionalFormats.add('cellIs',{operator:'greaterThan',formula:0,format:{fill:'#FEE2E2',font:{color:'#A51C29',bold:true}}});
 note(cal,20,'Monthly weights use the recurring tax base and its elasticity. Benefit weights follow the payment schedule. Realized months receive no adjustment.','B','E',29);
 cal.getRange('B22:E22').values=[['Tax code','Elasticity','Weight in 2027','Tax base']];
 band(cal,22,'B','E');
 let idx=23;
 for(const [k,item] of Object.entries(policy.taxes)){
   const key='revenue.'+k;
   if(!lines.includes(key))continue;
   cell(cal,'B'+idx,k);cell(cal,'C'+idx,item.elasticity);cell(cal,'E'+idx,item.base);
   const col=cat(key);fx(cal,'D'+idx,`SUM('Allocation'!${col}18:${col}29)`);
   idx++;
 }
 if(idx>23){cal.getRange('D23:D'+(idx-1)).setNumberFormat('0.000%');cal.getRange('E23:E'+(idx-1)).format.wrapText=true;cal.getRange('E23:E'+(idx-1)).format.rowHeight=25}
 note(cal,idx+1,'To revise tax elasticities or eligibility, update policy.json and regenerate the monthly weights. Use the audit tab to check the annual targets.','B','E',28);
 return cal;
}
function detail(w){
 const names=lines.map(k=>k.split('.')[1].replaceAll('_',' '));
 for(let j=0;j<names.length;j++){
  if(names[j]==='rgps')names[j]=lines[j].startsWith('revenue')?'RGPS receipts':'RGPS benefits';
  if(names[j]==='total')names[j]='Total spending';
 }
 const block=lines.map(k=>k.split('.')[0]);
 const heads=['Month','Cash data',...names];
 const base=months.map(m=>[m,forecast(m)?'Estimate':'RTN actual',...lines.map(k=>byMonth.get(m).get(k).bottom_up)]);
 const weights=months.map(m=>[m,forecast(m)?'Estimate':'RTN actual',...lines.map(k=>{
   const it=byMonth.get(m).get(k),kind=driver(m,k);
   return it.role==='leaf'&&kind&&it.calibration!==0?it.calibration/amounts[m.slice(0,4)][kind]:null;
 })]);
 const result=months.map(m=>[m,forecast(m)?'Estimate':'RTN actual',...lines.map(()=>null)]);
 const s=tab(w,'By category','Monthly revenue, spending and primary balance after calibration (R$bn)',heads,result,[15,15]);
 const raw=tab(w,'Bottom up','Unadjusted monthly model by budget category (R$bn)',heads,base,[15,15]);
 const weightsTab=tab(w,'Allocation','Monthly share of each annual adjustment by budget category',heads,weights,[15,15]);
 for(const t of [s,raw,weightsTab]){
   const last=5+months.length;
   t.getRange('D5:'+lc+'5').format.rowHeight=44;
   t.getRange('D6:'+lc+last).setNumberFormat(t===weightsTab?'0.00000%':nominal);
   t.getRange('D6:'+lc+last).format.font=font(t===s?'#006645':'#164D9E');
   t.getRange('C6:C'+last).format.horizontalAlignment='left';
   for(let j=0;j<lines.length;j++){
    const it=byMonth.get(months[0]).get(lines[j]),cellCol=letter(j+4);
    if(it.role!=='leaf'&&it.role!=='memo'){
      const rr=t.getRange(cellCol+'6:'+cellCol+last);rr.format.fill='#E2EDF5';rr.format.font=font(blue,true);
    }
    if(block[j]==='expenditure')t.getRange(cellCol+'5').format.fill=teal;
   }
   t.getRange(lc+'5').format.fill=brown;
 }
 const catalog=byMonth.get(months[0]);
 const formulas=months.map((m,index)=>lines.map(k=>{
  const it=byMonth.get(m).get(k),r=index+6,year=m.slice(0,4),driverCol=year==='2026'?'C':'D';
  const key=name=>cat(name)+r;
  const v=keyName=>key('revenue.'+keyName);
  const e=keyName=>key('expenditure.'+keyName);
  const sum=(a,b)=>'SUM('+a+':'+b+')';
  const subtotals={
   'revenue.admin':sum(v('import'),v('selective')),
   'revenue.nonadmin':sum(v('concessions'),v('other_nonrfb')),
   'revenue.gross':v('admin')+'+'+v('incentives')+'+'+v('rgps')+'+'+v('nonadmin'),
   'revenue.transfers':sum(v('fpe_fpm_ipi'),v('other_transfer')),
   'revenue.net':v('gross')+'-'+v('transfers')+'+'+v('net_reconciliation'),
   'revenue.ir_total':sum(v('irpf'),v('irrf_other')),
   'revenue.vat_basket':['ipi','cofins','pis','cbs','selective'].map(v).join('+'),
   'revenue.vat_iof_combined':v('vat_basket')+'+'+v('iof'),
   'revenue.irpj_csll':v('irpj')+'+'+v('csll'),
   'revenue.natural_resources_net':v('natural_resources')+'-'+v('natural_resources_transfer'),
   'expenditure.other_mand_total':sum(e('abono'),e('other_mandatory')),
   'expenditure.flow_total':sum(e('flow_staff'),e('flow_other')),
   'expenditure.discretionary':sum(e('disc_health'),e('disc_other')),
   'expenditure.total':e('rgps')+'+'+e('personnel')+'+'+sum(e('other_mand_total'),e('discretionary'))+'+'+e('unallocated'),
   'balance.primary':v('net')+'-'+e('total')
  };
  if(subtotals[k])return '='+subtotals[k];
  const original=sr('Bottom up',key(k)),kind=driver(m,k);
  if(!forecast(m)||!kind||it.calibration===0)return '='+original;
  const coef={revenue:11,rgps:9,bpc:10}[kind];
  return '='+original+(kind==='revenue'?'-':'+')+sr('Allocation',key(k))+'*Calibration!$'+driverCol+'$'+coef;
 }));
 s.getRange('D6:'+lc+(months.length+5)).formulas=formulas;
 const roll=tab(w,'Annual categories','Annual totals by budget category (R$bn)',['Block','Category','Role','2026 base','2026 change','2026 final','2027 base','2027 change','2027 final'],lines.map((k,j)=>[block[j],names[j],catalog.get(k).role,...Array(6).fill(null)]),[20,33,15]);
 roll.getRange('C6:D'+(lines.length+5)).format.horizontalAlignment='left';
 const split=lines.map((k,j)=>{
  const t=cat(k),r=j+6;
  return years.flatMap((year,i)=>{
   const p=months.indexOf(year+'-01')+6;
   return [`=SUM('Bottom up'!${t}${p}:${t}${p+11})`,i===0?'=G'+r+'-E'+r:'=J'+r+'-H'+r,`=SUM('By category'!${t}${p}:${t}${p+11})`];
  });
 });
 roll.getRange('E6:J'+(lines.length+5)).formulas=split;
 for(const [j,k] of lines.entries()) if(['revenue.net','expenditure.total','balance.primary'].includes(k))band(roll,j+6,'B','J');
}


const series=['Nominal GDP','Net revenue','Spending','Primary balance','Activity cycle','Oil cycle','Oil export tax','Other atypical taxes','Special installments','Fuel tax relief','Cancelled claims','Excess dividends','Judicial deposits','Unclaimed balances','Concessions','Other temporary revenue','Extraordinary spending','Election spending','State aid','Other temporary spending','Court payment timing','All dividends','Cancelled claims, cash','Net other financial receipts','BNDES cash','Cash bridge','Output gap (%)','Brent ($/bbl)','Reference ($/bbl)','Oil revenue','IPI reclassification','Accounting bridge','Structural balance','Demand balance','Revenue exposed to cycle','Temporary revenue','Temporary spending','Recurring revenue','Recurring spending'];
const avg=['gap','price','ref'];
const proj=k=>letter(flow.indexOf(k)+5);
const op=k=>avg.includes(k)?'AVERAGE':'SUM';
const historicalRow=m=>8+12*(+m.slice(0,4)-1997)+Number(m.slice(-2));
const catalog=prior.annual_titles;
const yearStart=name=>6+catalog.indexOf(name)*12;
function projection(w){
 error(series.length===flow.length,'Inconsistent series');
 const s=tab(w,'Monthly projection','Monthly flows and adjustments (R$bn except where marked)',['Scenario','Month','Classification',...series],monthly.map(r=>[r.scenario,r.month,r.status,...flow.map(k=>r[k])]),[20,14,50]);
 s.getRange('C6:D77').format.horizontalAlignment='left';
 s.getRange('E5:AQ5').format.rowHeight=43;
 cell(s,'B3','The 2026 and 2027 house forecasts link to By category. The annual activity and oil corrections use calendar-year averages and pre-calibration exposure.');
 const formulas={};
 function put(i,k,f){
  if(!formulas[k])formulas[k]=[];
  formulas[k].push([i+6,'='+f]);
 }
 for(const [i,x] of monthly.entries()){
   const row=i+6,yr=yearStart(x.scenario),v=k=>proj(k)+row;
   const full=k=>op(k)+'('+proj(k)+yr+':'+proj(k)+(yr+11)+')';
   const u='EXP(-Calibration!$C$16*'+full('gap')+'/100)';
   if(x.scenario.endsWith('Own')){
     for(const [k,key] of Object.entries({rev:'revenue.net',expense:'expenditure.total',primary:'balance.primary',div:'revenue.dividends',extra:'expenditure.extraordinary',election:'expenditure.election_funding',reclass:'expenditure.ipi_is_compensation'})){
       error(lines.includes(key),'Unknown category '+key);
       put(i,k,sr('By category',cat(key)+(months.indexOf(x.month)+6)));
     }
     const year=x.month.slice(0,4),c=year==='2026'?'C':'D';
     put(i,'gdp','Calibration!$'+c+'$6*'+(x.gdp/policy.years[year].gdp));
     if(year==='2026')put(i,'divdev','('+full('div')+'-Calibration!$C$13)*'+v('div')+'/'+full('div'));
   } else if(x.scenario.endsWith('A')){
     const r=historicalRow(x.month);
     for(const [k,c] of Object.entries({rev:'E',expense:'AW',primary:'C',atyp:'BQ',divdev:'BR',deposits:'BS',balances:'BT',concessions:'BU',cancel:'BV',extra:'BK',election:'AJ',aid:'AK',cal:'CE',div:'AP',credit:'O',roy:'U',claimcash:'CM',cash_bridge:'BP'})){
       put(i,k,'Monthly!'+c+r+'/1000');
     }
     put(i,'cycle_base',v('rev'));
   }
   put(i,'cycle',v('cycle_base')+'*(1-'+u+')');
   put(i,'oil',v('roy')+'*('+u+'-('+full('ref')+'/'+full('price')+')^Calibration!$C$17)');
   put(i,'bridge',v('primary')+'-'+v('rev')+'+'+v('expense'));
   put(i,'temporary_revenue','SUM('+v('export')+':'+v('other_rev')+')');
   put(i,'temporary_expense','SUM('+v('extra')+':'+v('other_exp')+')');
   put(i,'recurring_revenue',v('rev')+'-'+v('reclass')+'-'+v('cycle')+'-'+v('oil')+'-'+v('temporary_revenue'));
   put(i,'recurring_expense',v('expense')+'-'+v('reclass')+'-'+v('temporary_expense')+'+'+v('cal'));
   put(i,'struct',v('recurring_revenue')+'-'+v('recurring_expense')+'+'+v('bridge'));
   put(i,'demand',v('primary')+'+'+v('cash_bridge')+'-'+v('cycle')+'-'+v('oil')+'-SUM('+v('div')+':'+v('other_fin')+')-Calibration!$C$14*('+v('credit')+'-Calibration!$C$15*'+v('gdp')+')');
 }
 for(const [k,arr] of Object.entries(formulas)){
   const c=proj(k),start=arr[0][0],end=arr.at(-1)[0];
   error(end-start+1===arr.length,'Noncontiguous formula '+k);
   s.getRange(c+start+':'+c+end).formulas=arr.map(a=>[a[1]]);
 }
 const roll=tab(w,'Scenario rollup','Annual flows and corrections by scenario (R$bn except where marked)',['Metric',...catalog],series.map(name=>[name,...Array(6).fill(null)]),[36,16,16,16,16,18,18]);
 roll.getRange('C6:H44').formulas=flow.map(k=>catalog.map(y=>{
  const a=yearStart(y),c=proj(k);
  return '='+op(k)+'('+sr('Monthly projection',c+a+':'+c+(a+11))+')';
 }));
 for(const k of ['primary','struct','demand','recurring_revenue','recurring_expense'])band(roll,6+flow.indexOf(k),'B','H');
 note(roll,46,'Output gaps, Brent prices and their references are monthly averages. The other rows sum monthly flows. The accounting bridge reconciles the BCB and RTN primary balances.','B','H',35);
 const annual=w.worksheets.getItem('Annual Comparison');
 annual.getRange('E57:H90').formulas=keys.map((k,i)=>['E','F','G','H'].map(c=>'='+sr('Scenario rollup',c+(i+6))));
 for(const [c,p] of Object.entries({D:'C',E:'D',F:'E',G:'D',H:'G'})){
   fx(annual,c+'49',`Methodology!$C$7*100*(${c}81/${c}57-${p}81/${p}57)`);
 }
 for(const c of ['C','D'])fx(annual,c+'90',`${c}60+${c}82-${c}61-${c}62-SUM(${c}78:${c}80)-Methodology!$C$7*(${c}81-Methodology!$C$17*${c}57)`);
 const notes=[
 'History uses RTN net revenue and spending and the BCB primary balance. The bridge reconciles these reporting bases.',
 'The house forecast combines monthly revenue and spending projections with the approved calibration. Treasury projections use the December RPF before exclusions.',
 'The historical atypical tax line includes identified temporary taxes net of relief. Other temporary spending includes the SPE reconciliation.',
 'Only 2026 dividends above the recurring benchmark are temporary revenue. The demand balance excludes total dividends in each year.',
 'Calendar adjustments normalize court-ordered payments for the structural balance. The demand balance retains cash timing.',
 'Lower extraordinary outlays improve the reported balance. The structural balance removes these outlays in both years.',
 'The oil export tax is temporary. The separate oil price correction covers designated royalties only.',
 'The BNDES adjustment uses cash disbursements and the additionality parameter on Methodology. The reference level cancels in annual changes.',
 'The IPI compensation reclassification affects both revenue and spending. Recurring flows exclude both entries.',
 'See Scenario rollup for the annual bridge and Forecast 12m for rolling projections. Positive impulses indicate easing.',
 'November RTN cash data are available. The BCB primary and detailed BNDES disbursements have separate publication calendars.'
 ];
 notes.forEach((x,i)=>cell(annual,'B'+(94+i),x));
 cell(annual,'B49','BNDES additionality × change in disbursements / GDP');
 return annual;
}
function windows(w){
 const ks=['gdp','primary','cycle_base','roy','gap','price','ref','temporary_revenue','temporary_expense','cal','div','claimcash','other_fin','credit','cash_bridge','cycle','oil'];
 const rows=d.rolling.map(x=>[x.scenario,x.period,null,null,null,null,null,null,x.status,...ks.map(()=>null)]);
 const s=tab(w,'Forecast 12m','Rolling balances and impulses by scenario',['Scenario','Period','Headline % GDP','Structural % GDP','Demand % GDP','Headline impulse (pp)','Structural impulse (pp)','Demand impulse (pp)','Source status',...ks.map(k=>series[flow.indexOf(k)])],rows,[16,14,16,16,16,16,16,16,58]);
 const n=rows.length+5;
 s.getRange('C6:C'+n).format.horizontalAlignment='left';s.getRange('J6:J'+n).format.horizontalAlignment='left';
 s.getRange('G5:I5').format.fill=teal;s.getRange('K5:AA5').format.rowHeight=44;
 cell(s,'B3','Positive impulses indicate easing. Historical data use the existing tracker. Trailing flows from November 2026 appear in columns K onward (R$bn).');
 const ratios=[];
 for(const [i,x] of d.rolling.entries()){
   const r=i+6,m=x.period,year=+m.slice(0,4),month=+m.slice(-2);
   if(m<='2026-10'){
     const line=historicalRow(m);
     ratios.push(['C','H','K'].map(c=>'=100*'+sr('% of GDP',c+line)).concat(['C','H','K'].map(c=>'='+sr('Fiscal Impulse',c+line))));
     continue;
   }
   const a=yearStart(year+'E '+x.scenario),b=yearStart(year===2026?'2025A':'2026E '+x.scenario),nov=m==='2026-11';
   const sum=k=>{
     const c=proj(k),parts=[sr('Monthly projection',c+a+':'+c+(a+month-1))];
     if(month<12)parts.push(sr('Monthly projection',c+(b+month)+':'+c+(b+11)));
     return op(k)+'('+parts.join(',')+')';
   };
   const v=k=>letter(ks.indexOf(k)+11)+r;
   const u='EXP(-Calibration!$C$16*'+v('gap')+'/100)';
   const helpers=ks.map(k=>{
     if(nov&&k==='gdp')return '='+d.nov_gdp;
     if(nov&&k==='primary')return '='+sum('rev')+'-'+sum('expense');
     if(nov&&k==='cash_bridge')return '=0';
     if(k==='cycle')return '='+v('cycle_base')+'*(1-'+u+')';
     if(k==='oil')return '='+v('roy')+'*('+u+'-('+v('ref')+'/'+v('price')+')^Calibration!$C$17)';
     return '='+sum(k);
   });
   s.getRange('K'+r+':AA'+r).formulas=[helpers];
   const base=v('primary')+'-'+v('cycle')+'-'+v('oil');
   const balances=[v('primary'),base+'-'+v('temporary_revenue')+'+'+v('temporary_expense')+'-'+v('cal'),
     base+'+'+v('cash_bridge')+'-SUM('+v('div')+':'+v('other_fin')+')-Calibration!$C$14*('+v('credit')+'-Calibration!$C$15*'+v('gdp')+')'];
   ratios.push(balances.map(z=>'=100*('+z+')/'+v('gdp')).concat(['D','E','F'].map(c=>'='+c+(r-12)+'-'+c+r)));
 }
 s.getRange('D6:I'+n).formulas=ratios;
 for(const [i,x] of d.rolling.entries())if(x.period.endsWith('-12'))band(s,i+6,'B','J');
}

function controls(w){
 const names=['Primary less annual anchor (R$bn)','Net revenue calibration (R$bn)','RGPS calibration (R$bn)','BPC calibration (R$bn)','Primary accounting bridge (R$bn)','Structural impulse reconciliation (pp)','Demand impulse reconciliation (pp)','December structural ratio vs annual (pp)'];
 const audit=tab(w,'Audit','House forecast controls',['Expected value is zero','2026E','2027E','Reason for a difference'],names.map((x,i)=>[x,null,null,['The fiscal forecast does not match the nominal target.','The net revenue adjustment differs from the tax reduction.','The monthly pension schedule differs from the annual assumption.','The monthly BPC schedule differs from the annual assumption.','Net cash revenue less spending does not match the primary balance.','Structural contributions do not sum to the change in balance.','Demand contributions do not sum to the change in balance.','The trailing structural balance differs from the annual forecast.'][i]]),[46,16,16,65]);
 audit.getRange('E6:E13').format.horizontalAlignment='left';audit.getRange('E6:E13').format.wrapText=true;audit.getRange('E6:E13').format.rowHeight=27;
 for(const [i,year] of years.entries()){
   const c=i?'D':'C',a=i?'F':'E',b=i?'I':'F';
   const aa=n=>sr('Annual Comparison',a+n),catdelta=k=>sr('Annual categories',b+(6+lines.indexOf(k)));
   const r=6+d.rolling.findIndex(x=>x.scenario==='Own'&&x.period===year+'-12');
   const diffs=[aa(60)+'-Calibration!'+c+'6*Calibration!'+c+'7/100', catdelta(pcs.revenue)+'+Calibration!'+c+'11',catdelta(pcs.rgps)+'-Calibration!'+c+'9',catdelta(pcs.bpc)+'-Calibration!'+c+'10',aa(88),aa(33),aa(52),sr('Forecast 12m','E'+r)+'-'+aa(31)];
   audit.getRange(c+'6:'+c+'13').formulas=diffs.map(f=>['='+f]);
 }
 const rr=audit.getRange('C6:D13');
 rr.setNumberFormat('#,##0.000000;(#,##0.000000);0.000000');
 for(const [operator,formula] of [['greaterThan',2e-6],['lessThan',-2e-6]])rr.conditionalFormats.add('cellIs',{operator,formula,format:{fill:'#FDE2E2',font:{color:'#921E28',bold:true}}});
 note(audit,15,'Flags indicate a difference larger than 0.000002 in the units shown. The release process also checks monthly outturns, the full scenario panels, chart data and annual regressions.','B','E',30);
 const coverage=prior.followup.coverage.map(([k,last,scope,what,status])=>[k,last,scope,status==='BLOCKED'?'SCOPE CAVEAT':status,what]);
 const cov=tab(w,'Coverage','Release calendar and scope at 29 December 2026',['Series','Available','Reference','Status','Release notes'],coverage,[37,17,17,28,72]);
 cov.getRange('B6:F'+(5+coverage.length)).format.horizontalAlignment='left';
 cov.getRange('B6:F'+(5+coverage.length)).format.wrapText=true;
 cov.getRange('B6:F'+(5+coverage.length)).format.rowHeight=45;
 const src=tab(w,'Sources','Source files retained with the tracker vintage',['File','Status','Source URL','SHA-256'],prior.source_manifest.map(x=>[x.name,x.status,x.url,x.sha256??null]),[47,18,97,79]);
 src.getRange('B6:E'+(5+prior.source_manifest.length)).format.horizontalAlignment='left';
 src.getRange('B6:E'+(5+prior.source_manifest.length)).format.wrapText=true;
 src.getRange('B6:E'+(5+prior.source_manifest.length)).format.rowHeight=44;
 cell(src,'B3','The integrated November release and policy govern the forecasts. Earlier acquisition attempts and superseded vintages are shown for provenance.');
 const start=6+prior.source_manifest.length;
 src.getRange('B'+start+':E'+(start+2)).values=[
   ['Integrated November RTN model','Verified','https://github.com/laurakarpuska/brasil-fiscal-tracker/tree/'+policy.main+'/siga_short_term/annual_revenue/integrated/releases/'+policy.release, d.release.workbook_sha256],
   ['Integrated model parameters','Verified','Main commit '+policy.main, d.release.assumption_sha256],
   ['Approved calibration and annual comparison','Verified','https://github.com/laurakarpuska/brasil-fiscal-tracker/tree/'+policy.review+'/fiscal_impulse/refresh/house_reconciliation',d.policy_hash]
 ];
 const sourceRows=src.getRange('B'+start+':E'+(start+2));
 sourceRows.format.rowHeight=48;sourceRows.format.wrapText=true;sourceRows.format.font=font(blue);
}
async function operational(){
 console.log('Opening the existing tracker');
 const w=await SpreadsheetFile.importXlsx(await FileBlob.load(process.argv[2]));
 const ms=w.worksheets.getItem('Monthly');
 for(const [period,col,previous,value,source] of prior.followup.actual_updates){
  const r=historicalRow(period);
  cell(ms,col+r,value);if(col==='G')cell(ms,'X'+r,'BNDES detail');
 }
 const cal=calibration(w);
 detail(w);
 const annual=projection(w);
 windows(w);controls(w);
 cell(w.worksheets.getItem('Dashboard'),'B41','Annual Comparison shows the updated scenarios. Calibration sets the house assumptions. Forecast 12m includes November RTN cash flows.');
 console.log('Recalculating tracker');
 w.recalculate();
 const sample=()=>['E32','F32','F51'].map(ref=>annual.getRange(ref).values[0][0]);
 const before=sample(),pension=policy.years['2027'].rgps;
 cell(cal,'D9',pension+1);w.recalculate();const bumped=sample();
 cell(cal,'D9',pension);w.recalculate();const reset=sample();
 const test={change:'2027 RGPS +R$1bn',cells:['2026 structural','2027 structural','2027 demand'],before,bumped,reset,expected_delta:[0,100/policy.years['2027'].gdp,100/policy.years['2027'].gdp]};
 console.log(test);
 await fs.writeFile('excel_driver_test.json',JSON.stringify(test,null,2)+'\n');
 await finish(w,'Brasil_Impulso_Fiscal_12m.xlsx','Annual Comparison','B30:H33');
}
await charts();
await operational();
