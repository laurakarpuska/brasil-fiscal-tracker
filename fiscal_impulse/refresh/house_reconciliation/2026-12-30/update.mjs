import fs from 'node:fs/promises';
import {FileBlob,SpreadsheetFile} from '@oai/artifact-tool';
const [oldFile,input,outDir]=process.argv.slice(2);
const {exhibits,rows}=JSON.parse(await fs.readFile(input,'utf8'));
const w=await SpreadsheetFile.importXlsx(await FileBlob.load(oldFile));
const get=n=>w.worksheets.getItem(n);
const old=get('fig4');
old.name='fig5';
for(const ser of old.charts.items[0].series.items){
 ser.formula=ser.formula.replace('fig4','fig5');
 ser.categoryFormula=ser.categoryFormula.replace('fig4','fig5');
}
const fig=exhibits.charts[3], model=exhibits.initiatives;
const put=(s,a,v)=>s.getRange(a).values=[[v]];
const fx=(s,a,f)=>s.getRange(a).formulas=[['='+f]];
const col=n=>'ABCDEFGHIJKLMNOPQRSTUVWXYZ'[n-1];
const navy='#163E65',teal='#007975',gray='#50697A',ink='#142E42',gold='#BD793A',wine='#86516B',ice='#E1ECF5';
const font=(color=ink,bold=false,size=10)=>({name:'Arial',size,bold,color});
put(old,'B2',exhibits.charts[4].title);put(old,'B3','fig5');
put(get('fig1'),'G26',exhibits.charts[0].source.replace('Dashed lines show','The last two points show'));
const f=w.worksheets.add('fig4'), s=w.worksheets.add('Register'), l=w.worksheets.add('Evidence');
function band(t,r,a,b,str,ht,fill,clr=ink,sz=10,bold=false){
 const q=t.getRange(a+r+':'+b+r); q.merge();put(t,a+r,str);
 q.format={font:font(clr,bold,sz),wrapText:true,verticalAlignment:'center',horizontalAlignment:'left',rowHeight:ht,...(fill?{fill}:{})};
}
function init(t,title,desc,sizes,end,limit,rmax){
 t.showGridLines=false;t.tabColor=t===f?navy:teal;
 const core=t.getRange('B2:'+end+rmax);
 core.format={font:font(),rowHeight:18,verticalAlignment:'center'};
 [2.83203125,...sizes].forEach((x,i)=>{t.getRange(col(i+1)+'1').format.columnWidth=x});
 band(t,2,'B',limit,title,24,null,navy,14,true);band(t,3,'B',limit,desc,28,null,gray);
 t.getRange('B2:'+limit+'2').format.borders={bottom:{style:'thin',color:'#9CACBA'}};
}
function head(t,n,cols,ht=36){
 const r=t.getRange('B'+n+':'+col(cols.length+1)+n);
 r.values=[cols];r.format={fill:navy,font:font('#FFFFFF',true),rowHeight:ht,verticalAlignment:'center',horizontalAlignment:'center',wrapText:true};
}
const last=5+rows.length;
init(s,'Fiscal initiatives by year of announcement','December 30, 2026   •   Filter by cohort, decision or direction. The three provisions outside the launch are shown for reference and excluded from Figure 4.',[9,10,40,15,14,14,15,29,29,13,25],'L','I',last);
head(s,5,['ID','Year','Initiative','Cohort','Passed Congress','Adopted','Mandatory spending','Type','Decision','Old year','Channel']);
init(l,'Evidence and legal references','Each ID matches the Register. Open the sources at right to check the enacted text, legislative history or official releases. Blank dates indicate no separately coded start date.',[9,36,74,34,14,14,14,15],'I','E',last);
head(l,5,['ID','Instrument or provision','Basis for classification','Timing or condition','Primary source','Additional source','Cross-check','Act date']);
const status=v=>v.split('_').join(' ').replace(/^./,x=>x.toUpperCase());
const scope=r=>r.scope==='legacy'?'Nov 16':r.scope==='legislation_only'?'Outside':'Dec 7';
const labels=r=>r.direction==='None'?'No change':r.direction;
s.getRange('B6:L'+last).values=rows.map(r=>[r.id,r.year,r.measure,scope(r),r.approved_by_congress,r.adopted,labels(r),r.category,status(r.status),r.previous_year||null,status(r.channel)]);
l.getRange('B6:I'+last).values=rows.map(r=>[r.id,r.legal_reference,r.decision_basis,r.effect_from||null,...[r.source_url,r.support_url,r.further_url].map(u=>u?'Open':null),r.act_date||null]);
for(const [tab,right,h] of [[s,'L',44],[l,'I',76]]){
 const rr=tab.getRange('B6:'+right+last);rr.format.wrapText=true;rr.format.rowHeight=h;
 for(const [ix,r] of rows.entries()){
  const n=ix+6,q=tab.getRange('B'+n+':'+right+n);
  if(r.direct||ix%2||scope(r)==='Outside')q.format.fill=r.direct?(r.direction==='Higher'?'#F4E8EF':'#E0F2EE'):scope(r)==='Outside'?'#F3EADA':'#F2F6FA';
 }
 tab.freezePanes.freezeRows(5);tab.freezePanes.freezeColumns(2);
}
s.getRange('K6:K'+last).format.horizontalAlignment='center';s.getRange('E6:H'+last).format.horizontalAlignment='center';s.getRange('C6:C'+last).format.horizontalAlignment='center';
s.getRange('F6:G'+last).setNumberFormat('0');s.getRange('C6:C'+last).setNumberFormat('0');
s.getRange('C6:C'+last).format.font=font('#205992');s.getRange('E6:I'+last).format.font=font('#205992');
l.getRange('F6:H'+last).format.font=font('#135E95',true);l.getRange('F6:H'+last).format.horizontalAlignment='center';
init(f,fig.title,'Counts by year of announcement   •   The December subset is part of 2026. Amounts and eligibility are assessed against the previous rule.',[15,15,15,15,15,15,15,3,11,11,11,11,11,11,11,11,11],'R','H',41);
head(f,5,['Cohort','Announced','Passed Congress','Adopted','Direct changes','Lower','Higher']);
head(f,15,['Cohort',...model.categories,'Total'],57);
const arr=k=>"'Register'!$"+k+"$6:$"+k+'$'+last;
function count(n,key,crit){
 let t=n===10?arr('E')+',"Dec 7"':arr('C')+',$B'+n+','+arr('E')+',"<>'+'Outside"';
 if(key)t+=','+arr(key)+','+crit;
 return 'COUNTIFS('+t+')';
}
for(let j=0;j<5;j++){
 const n=6+j; put(f,'B'+n,j===4?'Dec 2026':Number(model.cohorts[j].label));fx(f,'B'+(n+10),'B'+n);
 fx(f,'C'+n,count(n));fx(f,'D'+n,count(n,'F','1'));fx(f,'E'+n,count(n,'G','1'));
 fx(f,'F'+n,'SUM(G'+n+':H'+n+')');fx(f,'G'+n,count(n,'H','"Lower"'));fx(f,'H'+n,count(n,'H','"Higher"'));
 for(let j=3;j<=7;j++)fx(f,col(j)+(n+10),count(n,'I',col(j)+'$15'));
 fx(f,'H'+(n+10),'SUM(C'+(n+10)+':G'+(n+10)+')');
}
for(let start of [6,16]){
 put(f,'B'+(start+5),'2023–26');
 for(let c=3;c<=8;c++)fx(f,col(c)+(start+5),'SUM('+col(c)+start+':'+col(c)+(start+3)+')');
 f.getRange('B'+start+':H'+(start+5)).format.horizontalAlignment='center';
 f.getRange('C'+start+':H'+(start+5)).setNumberFormat('0');
 for(const [j,clr,txt] of [[1,'#F2F6FA',ink],[3,'#F2F6FA',ink],[4,'#E4F3EF',teal],[5,ice,navy]]){
  const b=f.getRange('B'+(start+j)+':H'+(start+j));b.format.fill=clr;b.format.font=font(txt,j>3);
 }
}
band(f,13,'B','H','Composition by type',23,teal,'#FFFFFF',11,true);
band(f,23,'B','H','Reconciliation with the original 10 Questions exhibit',23,teal,'#FFFFFF',11,true);
head(f,24,['Cohort','Original','Moved in','Moved out','December','Revised','Difference']);
for(let j=0;j<4;j++){
 const n=25+j;
 fx(f,'B'+n,'B'+(6+j));
 fx(f,'C'+n,'COUNTIF('+arr('K')+',B'+n+')');
 fx(f,'D'+n,'COUNTIFS('+arr('C')+',B'+n+','+arr('K')+',"<>"&B'+n+','+arr('E')+',"Nov 16")');
 fx(f,'E'+n,'-COUNTIFS('+arr('K')+',B'+n+','+arr('C')+',"<>"&B'+n+')');
 fx(f,'F'+n,'COUNTIFS('+arr('C')+',B'+n+','+arr('E')+',"Dec 7")');
 fx(f,'G'+n,'SUM(C'+n+':F'+n+')');fx(f,'H'+n,'G'+n+'-C'+(6+j));
}
f.getRange('B25:H28').format.horizontalAlignment='center';f.getRange('C25:H28').setNumberFormat('0;(0);0');
band(f,30,'B','H','Selected IFI estimates for benefit administration   •   R$ billion',23,teal,'#FFFFFF',11,true);
for(const [c,v] of [['B','ID'],['G','2027'],['H','2028']])put(f,c+'31',v);
band(f,31,'C','F','Initiative',20,ice,navy,10,true);
f.getRange('B31:H31').format.fill=ice;
model.scores.forEach((x,i)=>{put(f,'B'+(32+i),x.id);band(f,32+i,'C','F',x.measure,20,null);put(f,'G'+(32+i),Number(x.ifi_2027_bn));put(f,'H'+(32+i),Number(x.ifi_2028_bn));});
f.getRange('G32:H33').setNumberFormat('0.0');
band(f,34,'B','H','IFI, December 2026 report, Table 6. These are prospective savings under the IFI scenario. They are excluded from the counts and add no further adjustment to our forecast.',37,null,gray);
band(f,36,'B','H','Reading the results',23,navy,'#FFFFFF',11,true);
band(f,37,'B','H','Congressional passage and adoption overlap. Adoption covers partial enactment and measures taken under existing authority. The budget guidelines bill awaits assent.',34,null,gray);
band(f,38,'B','H','A direct change alters a recurring federal pay scale, benefit level, indexation rule or eligibility parameter. The direction describes spending relative to previous rules.',34,null,gray);
band(f,39,'B','H','The November register and December 7 announcement form a selected sample. Each measure counts once. See Register and Evidence for the underlying classifications and sources.',37,null,gray);
function chart(first,keys,names,colors,title,stacked,pos){
 const c=f.charts.add('bar',{});
 c.title=title;c.titleTextStyle.fontSize=13;c.titleTextStyle.typeface='Arial';
 c.barOptions={direction:'column',grouping:stacked?'stacked':'clustered',gapWidth:stacked?90:50,overlap:stacked?100:0};
 c.hasLegend=true;c.legend={position:'bottom',textStyle:{typeface:'Arial',fontSize:10}};
 c.xAxis={axisType:'textAxis',tickLabelPosition:'low',majorGridlines:null,textStyle:{typeface:'Arial',fontSize:11}};
 c.yAxis={min:0,numberFormatCode:'0',numberFormatSourceLinked:false,majorGridlines:{fill:'#E2EAEE',width:1},textStyle:{typeface:'Arial',fontSize:10}};
 keys.forEach((k,j)=>{
  const ser=c.series.add(names[j]);ser.categoryFormula="'fig4'!$B$"+first+':$B$'+(first+3);
  ser.formula="'fig4'!$"+k+'$'+first+':$'+k+'$'+(first+3);ser.fill=colors[j];
 });
 c.setPosition(...pos);
}
chart(6,['C','D','E','F'],['Announced','Passed Congress','Adopted','Direct changes'],[navy,gold,'#8BA8BD',teal],'Fiscal initiatives by outcome',false,['J5','R21']);
chart(16,['C','D','E','F','G'],['Revenue','Spending rules','Fiscal institutions','Administrative and temporary','Expansion and financing'],[navy,teal,gold,'#8BA8BD',wine],'Fiscal initiatives by type',true,['J23','R39']);
const d=w.worksheets.add('December');
init(d,'December package   •   From announcement to enactment','December 7 proposals only. Read the launch presentation against Constitutional Amendment 143 and Law 15,588. Amendments and other provisions outside this perimeter are listed below.',[18,33,16,16,16,16,17],'H','H',27);
head(d,5,['Decision','Treatment','Measures','Adopted','Direct changes','Lower','Higher']);
const treatments=['Core design retained','Design changed','Only part survived','Proposal excluded'];
['Enacted','Modified','Partial','Dropped'].forEach((val,j)=>{
 const n=6+j;put(d,'B'+n,val);put(d,'C'+n,treatments[j]);
 const t=arr('E')+',"Dec 7",'+arr('J')+',$B'+n;
 fx(d,'D'+n,'COUNTIFS('+t+')');fx(d,'E'+n,'COUNTIFS('+t+','+arr('G')+',1)');
 fx(d,'F'+n,'SUM(G'+n+':H'+n+')');
 for(const [c,x] of [['G','Lower'],['H','Higher']])fx(d,c+n,'COUNTIFS('+t+','+arr('H')+',"'+x+'")');
});
put(d,'B10','December 7');
for(const k of 'DEFGH')fx(d,k+'10','SUM('+k+'6:'+k+'9)');
d.getRange('B10:H10').format.fill=ice;d.getRange('B10:H10').format.font=font(navy,true);
d.getRange('D6:H10').format.horizontalAlignment='center';d.getRange('D6:H10').setNumberFormat('0');
band(d,12,'B','H','Proposals removed from the final text',23,teal,'#FFFFFF',11,true);
band(d,17,'B','H','Other provisions in the legislation outside the December 7 announcement',23,teal,'#FFFFFF',11,true);
for(const [j,k] of ['D06','D09','D23','D24','D25','D26'].entries()){
 const r=rows.find(v=>v.id===k),n=j<3?13+j:18+j-3;
 put(d,'B'+n,k);band(d,n,'C','H',r.measure+'. '+r.decision_basis,51,j%2?null:'#F1F6F9');
}
band(d,22,'B','H','How to interpret the count',23,navy,'#FFFFFF',11,true);
band(d,23,'B','H','Changes in verification, court procedures and the conditional payroll ceiling may affect cash payments. They do not automatically reset an existing benefit amount, salary scale or income threshold.',37,null,gray);
band(d,24,'B','H','M050 to M053 already cover Complementary Law 239. D08, D13 and D14 count only the incremental December provisions. See the Evidence tab for the legal text and timing by ID.',37,null,gray);
band(d,25,'B','H','The expenditure ceiling overlaps with spending cuts inside it. Do not add those estimates, translate counts into reais or add a second package adjustment to the fiscal projections.',37,null,gray);
w.recalculate();
const chk=async()=>console.log((await w.inspect({kind:'table',range:'fig4!B5:H11',include:'values,formulas',maxChars:600})).ndjson);
await chk();
const test=s.getRange('H'+(6+rows.findIndex(r=>r.id==='M049')));
test.values=[['No change']];w.recalculate();
if(f.getRange('F11').values[0][0]!==model.all.direct-1)throw Error('Register mutation did not reach chart');
test.values=[['Higher']];w.recalculate();
if(f.getRange('F11').values[0][0]!==model.all.direct)throw Error('Input restoration failed');
console.log((await w.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:4},maxChars:280})).ndjson);
if(process.env.PREVIEW)for(const [sheetName,range] of [['fig4','A1:R39'],['Register','A1:L12'],['Evidence','A1:I9'],['December','A1:H25'],['fig5','A1:N26'],['fig1','A1:N27']]){
 const v=await w.render({sheetName,range,scale:.8,format:'png'});await fs.writeFile(outDir+'/'+sheetName+'.png',new Uint8Array(await v.arrayBuffer()));
}
await (await SpreadsheetFile.exportXlsx(w)).save(outDir+'/export.xlsx');
