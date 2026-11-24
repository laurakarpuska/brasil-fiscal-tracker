import fs from 'node:fs';
import {calculate} from './run_monthly.mjs';
function project(inputs,ref,benchmark){
 const parse=s=>{let [h,...ls]=s.trim().split(/\r?\n/);h=h.split(",");return Object.fromEntries(ls.map(l=>{let v=l.split(",");return[v[0],Object.fromEntries(h.map((k,i)=>[k,+v[i]]))]}))};
 const a=parse(ref),med=x=>{x=[...x].sort((a,b)=>a-b);return(x[Math.floor((x.length-1)/2)]+x[Math.floor(x.length/2)])/2};
 const months=Object.keys(a).filter(m=>m<="2026-09").sort().slice(-12);const cashT=med(months.map(m=>a[m].sharing_cash_adjustment)),cashG=med(months.map(m=>a[m].expense_cash_adjustment));
 const ratios=Object.entries(inputs.current_revenue).filter(([m])=>m<="09").map(([m,v])=>a["2026-"+m].rt_total/v[1]);const revenue=inputs.current_revenue["11"][1]*med(ratios);
 const fields=Object.keys(a["2025-11"]).filter(k=>/^[tg]_/.test(k));const components=fields.map(k=>{let partial=inputs.partial[k]??0,baseline=a["2025-11"][k]+med(["07","08","09"].map(m=>a["2026-"+m][k]-a["2025-"+m][k]));return {rubric:k,partial,baseline,forecast:Math.max(partial,baseline)}});
 const T=components.filter(x=>x.rubric.startsWith("t_")).reduce((s,x)=>s+x.forecast,0)+cashT,G=components.filter(x=>x.rubric.startsWith("g_")).reduce((s,x)=>s+x.forecast,0)+cashG;
 const oct=benchmark.results["2026-10"].forecast;const octT=inputs.oct.T+cashT;const octG=oct.expense_plus_sharing-octT;
 return {oct:{revenue:oct.revenue,sharing:octT,expense:octG,primary:oct.primary,method:"SIGA aggregate bridge, CGU sharing split indicative"},nov:{revenue,sharing:T,expense:G,primary:revenue-T-G,method:"CGU current revenue day19 ratio to RTN; expenditure seasonal by rubric constrained by partial CGU",revenue_ratios:ratios,components},cashT,cashG}
}
const root=new URL('../',import.meta.url),read=p=>fs.readFileSync(new URL(p,root),'utf8');const cfg=JSON.parse(read('config/run_2026-11-24.json')),files=Object.fromEntries(Object.entries(cfg.paths).map(([k,v])=>[k,read(v)]));const inputs=JSON.parse(read('data/hybrid_run/2026-11-24/inputs.json'));console.log(JSON.stringify(project(inputs,read('data/granular_reference/2026-11-24/history.csv'),calculate(files,cfg)),null,2));
