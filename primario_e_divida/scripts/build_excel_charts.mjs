import fs from 'node:fs/promises';
import path from 'node:path';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';

// Native, cell-linked Excel replicas of the archived model charts.
if(!process.argv[2] || !process.argv[3]) throw new Error('Usage: node build_excel_charts.mjs /absolute/path/primario_e_divida /absolute/output/directory');
const root=path.resolve(process.argv[2]);
const outputDir=path.resolve(process.argv[3]);
await fs.mkdir(outputDir,{recursive:true});
const csv=async rel=>(await fs.readFile(path.join(root,rel),'utf8')).trim().split(/\r?\n/).map(x=>x.split(','));
const debt=(await csv('data/results/debt_comparison.csv')).slice(1).map(r=>r.map(Number));
const assumptionsRaw=await csv('data/inputs/assumptions.csv');
const assumptions=assumptionsRaw.slice(1).map(r=>Object.fromEntries(assumptionsRaw[0].map((h,i)=>[h,Number(r[i])])));
const shocks=(await csv('data/inputs/shocks.csv')).slice(1).map(r=>r.map(Number));
const meta=JSON.parse(await fs.readFile(path.join(root,'data/inputs/metadata.json'),'utf8'));
const thresholdRows=(await csv('data/results/primary_probability_targets_2030.csv')).slice(1).map(r=>r.map(Number));
const grid=(await csv('data/results/primary_probability_curve_2030.csv')).slice(1).map(r=>r.map(Number));
const targets=[.70,.80,.825,.90];
const colors=['#C66B30','#173F5F','#7750A0','#087E8B'];
const required=targets.map(target=>shocks.map(shock=>{
  let G=1,H=0,J=0;
  for(let t=0;t<4;t++){
    const a=assumptions[t];
    const factor=(1+a.curve_nominal_cost)/(1+a.nominal_gdp_growth)*Math.exp(shock[t]);
    G*=factor;H=factor*H+1;J=factor*J+a.other_debt_flows_ratio;
  }
  return (meta.initial_debt_ratio*G+J-target)/H;
}).sort((a,b)=>a-b));
const steps=required.map(vals=>{
  const n=vals.length; const points=[[0,vals.filter(v=>v<=0).length/n]];
  let j=0;
  while(j<n){
    let k=j+1;while(k<n && vals[k]===vals[j])k++;
    if(vals[j]>0 && vals[j]<=.125)points.push([vals[j],j/n],[vals[j],k/n]);
    j=k;
  }
  points.push([.125,vals.filter(v=>v<=.125).length/n]);return points;
});
let maxGridError=0,maxThresholdError=0;
grid.forEach(row=>required.forEach((vals,i)=>{maxGridError=Math.max(maxGridError,Math.abs(vals.filter(v=>v<=row[0]).length/vals.length-row[i+1]));}));
thresholdRows.forEach(row=>{const vals=required[targets.indexOf(row[1])];maxThresholdError=Math.max(maxThresholdError,Math.abs(vals[Math.ceil(row[2]*vals.length)-1]-row[3]));});
if(maxGridError>1e-12 || maxThresholdError>1e-12)throw new Error('Source validation failed');

const wb=Workbook.create();
const navy='#19354B',gray='#59636E',light='#EDF1F5';
function merged(sh,range,text,size=11,color=gray,bold=false){sh.mergeCells(range);sh.getRange(range.split(':')[0]).values=[[text]];sh.getRange(range).format.font={name:'Arial',size,color,bold};sh.getRange(range).format.wrapText=true;}
function init(name,title,subtitle){
  const sh=wb.worksheets.add(name);sh.showGridLines=false;sh.tabColor=navy;
  sh.getRange('A:A').format.columnWidthPx=24;sh.getRange('B:I').format.columnWidthPx=140;
  sh.getRange('A1:I40').format.rowHeight=16.5;
  sh.getRange('B1:I2000').format.font={name:'Arial',size:10,color:'#000000'};
  merged(sh,'B1:I1',title,15,navy,true);merged(sh,'B2:I2',subtitle,10,gray);
  sh.freezePanes.freezeRows(2);return sh;
}
function header(sh,range){sh.getRange(range).format.fill=navy;sh.getRange(range).format.font={name:'Arial',size:10,bold:true,color:'#FFFFFF'};sh.getRange(range).format.wrapText=true;sh.getRange(range).format.rowHeight=34;}
function chartStyle(chart,title){
  chart.setPosition('B4','I30');chart.width=1120;chart.height=585;chart.title=title;chart.titleTextStyle.fontSize=20;chart.titleTextStyle.typeface='Arial';chart.titleTextStyle.bold=true;chart.titleTextStyle.fill=navy;
  chart.chartFill={type:'solid',color:'#FFFFFF'};chart.plotAreaFill={type:'solid',color:'#FFFFFF'};
  chart.plotArea.format.line.visible=false;chart.chartArea.format.line.visible=false;
  chart.legend={position:'top',textStyle:{typeface:'Arial',fontSize:12,fill:gray}};
  chart.xAxis={textStyle:{typeface:'Arial',fontSize:12,fill:gray},majorGridlines:null,minorGridlines:null,line:{fill:'#A8B1BB',width:1,style:'solid'},majorTickMark:'none',minorTickMark:'none'};
  chart.yAxis={textStyle:{typeface:'Arial',fontSize:12,fill:gray},majorGridlines:{fill:'#E3E7EB',width:.7,style:'solid'},minorGridlines:null,line:{fill:'#A8B1BB',width:1,style:'solid'},majorTickMark:'none',minorTickMark:'none'};
}

const sh1=init('Dinamica_divida','BRASIL | DINÂMICA DA DÍVIDA','Premissas de 9/11/2026 • séries replicadas do exercício original • gráfico editável');
merged(sh1,'B32:I33','Mesma trajetória de primário nos três modelos; inclui pressão ilustrativa de R$40 bi em 2027 e exclui ganhos do PLP.',10);
merged(sh1,'B34:I35','Dívida inicial: projeção de 82,5% do PIB para o fim de 2026. Juros e crescimento não reagem ao ajuste fiscal. P10 e P90 delimitam a faixa do modelo estocástico.',10);
merged(sh1,'B37:I37','SÉRIES DO GRÁFICO | Dívida bruta do governo geral (% do PIB)',12,navy,true);
sh1.getRange('B39:G50').values=[['Ano','Custo constante','Curva e vencimentos','Estocástico: mediana','Estocástico: P10','Estocástico: P90'],...debt];
header(sh1,'B39:G39');sh1.getRange('B40:B50').setNumberFormat('0');sh1.getRange('C40:G50').setNumberFormat('0.00');sh1.getRange('C40:G50').format.font.color='#0000FF';
merged(sh1,'B52:I53','Fonte: data/results/debt_comparison.csv. Valores armazenados em pontos percentuais do PIB: 82,5 significa 82,5% do PIB. Editar as séries atualiza o gráfico; não recalcula o modelo.',10);
merged(sh1,'B55:I56','Os limites P10 e P90 são linhas claras no Excel. As séries e o intervalo são os mesmos do PNG, cuja faixa é sombreada.',10);
const c1=sh1.charts.add('line',sh1.getRange('B39:G50'));chartStyle(c1,'Dinâmica da dívida nos três exercícios');
c1.xAxis={axisType:'textAxis',numberFormatCode:'0',numberFormatSourceLinked:false};
c1.yAxis={min:70,max:230,majorUnit:20,numberFormatCode:'0',numberFormatSourceLinked:false,title:{text:'Dívida (% do PIB)',textStyle:{typeface:'Arial',fontSize:12}}};
const linecolors=['#087E8B','#C66B30','#554284','#C6BDD8','#C6BDD8'];
const styles=['solid','dashed','dotted','solid','solid'];
c1.series.items.forEach((s,i)=>{const f=s.formula,cat=s.categoryFormula;s.values=debt.map(r=>r[i+1]);s.categories=debt.map(r=>String(r[0]));s.formula=f;s.categoryFormula=cat;s.line={fill:linecolors[i],style:styles[i],width:i<3?2.6:1.2};s.fill=linecolors[i];});

const sh2=init('Primario_probabilidade','BRASIL | PRIMÁRIO E PROBABILIDADE','Meta: dívida/PIB em 2030 igual ou inferior ao nível indicado • 2.000 trajetórias • gráfico editável');
merged(sh2,'B32:I33','O primário é constante em 2027–2030 e substitui a trajetória original; a pressão de R$40 bi não é adicionada novamente.',10);
merged(sh2,'B34:I35','Probabilidades condicionais às premissas e aos choques arquivados. Dívida inicial: 82,5% do PIB; juros e crescimento exógenos. A meta se aplica a 2030, não a todos os anos.',10);
merged(sh2,'B37:I37','SUPERÁVIT PRIMÁRIO NECESSÁRIO | % do PIB por ano, constante em 2027–2030',12,navy,true);
sh2.getRange('B39:E43').values=[['Meta de dívida/PIB em 2030','Probabilidade de 50%','Probabilidade de 80%','Probabilidade de 90%'],...targets.map(t=>[t,...[.5,.8,.9].map(p=>thresholdRows.find(r=>r[1]===t&&r[2]===p)[3])])];
header(sh2,'B39:E39');sh2.getRange('B40:B43').setNumberFormat('0.0%');sh2.getRange('C40:E43').setNumberFormat('0.00%');
merged(sh2,'F39:I41','Referência: para dívida ≤80% do PIB em 2030 com probabilidade de pelo menos 80%, o modelo exige primário de 8,28% do PIB ao ano.',11,navy,true);
merged(sh2,'B45:I45','COORDENADAS DO GRÁFICO | primário anual e probabilidade acumulada para cada meta',12,navy,true);
const union=[...new Set(required.flat().filter(v=>v>0&&v<=.125))].sort((a,b)=>a-b);
function cumulative(x,inclusive){return required.map(vals=>vals.filter(v=>inclusive?v<=x:v<x).length/vals.length);}
const rows=[[0,...cumulative(0,true)]];
for(const x of union)rows.push([x,...cumulative(x,false)],[x,...cumulative(x,true)]);
rows.push([.125,...cumulative(.125,true)]);
const pointCount=rows.length;
const headers=['Primário constante',...targets.map(t=>`Dívida ≤ ${(t*100).toLocaleString('pt-BR')}% do PIB`)];
sh2.getRange(`B47:F${47+pointCount}`).values=[headers,...rows];header(sh2,'B47:F47');
sh2.getRange(`B48:F${47+pointCount}`).setNumberFormat('0.00%');sh2.getRange(`B48:F${47+pointCount}`).format.font={name:'Arial',size:10,color:'#0000FF'};
for(let i=0;i<4;i++)sh2.getRange(`${['C','D','E','F'][i]}47`).format.fill=colors[i];
const c2=sh2.charts.add('scatter',sh2.getRange(`B47:F${47+pointCount}`));
c2.hasLegend=true;
chartStyle(c2,'Quanto primário é necessário para atingir a meta de dívida?');
c2.xAxis={min:0,max:.125,majorUnit:.02,numberFormatCode:'0%',numberFormatSourceLinked:false,title:{text:'Superávit primário constante em 2027–2030 (% do PIB por ano)',textStyle:{typeface:'Arial',fontSize:12}}};
c2.yAxis={min:0,max:1,majorUnit:.2,numberFormatCode:'0%',numberFormatSourceLinked:false};
c2.series.items.forEach((s,i)=>{s.xValues=rows.map(r=>r[0]);s.categories=rows.map(r=>r[0]);s.values=rows.map(r=>r[i+1]);s.line={fill:colors[i],style:'solid',width:2.4};s.fill=colors[i];});
merged(sh2,`B${pointCount+50}:I${pointCount+52}`,'Fonte: data/inputs/assumptions.csv, shocks.csv e metadata.json; conferido contra primary_probability_curve_2030.csv e primary_probability_targets_2030.csv. As abscissas repetidas preservam os degraus da distribuição empírica; não é uma curva suavizada.',10);

wb.recalculate();
const errors=await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:50}});
await fs.writeFile(path.join(outputDir,'inspection.txt'),errors.ndjson);
const bindings=[c1,c2].map(c=>({title:c.title.text,series:c.series.items.map(s=>({name:s.name,formula:s.formula,categoryFormula:s.categoryFormula}))}));
await fs.writeFile(path.join(outputDir,'validation.json'),JSON.stringify({maxGridError,maxThresholdError,steps:steps.map(s=>s.length),bindings},null,2));
for(const [sh,file] of [[sh1,'dinamica_excel.png'],[sh2,'probabilidade_excel.png']]){
  const png=await wb.render({sheetName:sh.name,range:'B1:K43',scale:1,format:'png'});
  await fs.writeFile(path.join(outputDir,file),new Uint8Array(await png.arrayBuffer()));
}
const out=await SpreadsheetFile.exportXlsx(wb);await out.save(path.join(outputDir,'Graficos_Primario_Divida.xlsx'));
console.log(JSON.stringify({outputDir,pointCounts:steps.map(s=>s.length),maxGridError,maxThresholdError,bindings}));
