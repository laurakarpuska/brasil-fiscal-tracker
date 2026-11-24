import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {calculate} from './run_monthly.mjs';
export function projectMonthly(input,ref,benchmark){
 const check=(v,s)=>{if(!v)throw Error(s)},shift=(m,n)=>{const [y,k]=m.split("-").map(Number);return new Date(Date.UTC(y,k-1+n,1)).toISOString().slice(0,7)},med=a=>{check(a.length,"Empty sample");a=[...a].sort((x,y)=>x-y);return(a[Math.floor((a.length-1)/2)]+a[Math.floor(a.length/2)])/2};
 const [h,...ls]=ref.trim().split(/\r?\n/),cols=h.split(","),a=Object.fromEntries(ls.map(l=>{const v=l.split(",");return[v[0],Object.fromEntries(cols.map((k,i)=>[k,v[i]===""?NaN:Number(v[i])]))]}));
 const {closed_month:c,partial_month:t,last_published_month:end}=input;check(shift(c,1)===t&&shift(end,1)===c&&input.as_of.slice(0,7)===t,"Invalid monthly sequence");check(input.history_kind==="revised_transaction_dates"||input.history_kind==="archived_vintages","History kind required");check(Number.isInteger(input.launch_day)&&input.launch_day>=1&&input.launch_day<=31,"Invalid cut day");
 const hist=Object.keys(a).filter(m=>m<=end).sort(),recent=hist.slice(-3),cash=hist.slice(-12);check(cash.length===12,"Insufficient cash history");
 const ct=med(cash.map(m=>a[m].sharing_cash_adjustment)),cg=med(cash.map(m=>a[m].expense_cash_adjustment));
 const train=Object.entries(input.revenue_cut).filter(([m,v])=>m<=end&&a[m]&&v.day===input.launch_day&&v.amount>0).sort(([x],[y])=>x.localeCompare(y));check(train.length>=6,"Need six comparable revenue cuts");const ratios=train.map(([m,v])=>a[m].rt_total/v.amount);check(ratios.every(x=>Number.isFinite(x)&&x>0),"Invalid ratio");
 const target=input.revenue_cut[t];check(target?.day===input.launch_day&&target.amount>0,"Target revenue cut missing");
 const revenue=target.amount*med(ratios),rubrics=cols.filter(k=>/^[tg]_/.test(k));check(rubrics.length===25,"Expected 25 expense/transfer rubrics");check(Object.keys(input.partial).every(k=>rubrics.includes(k)),"Unknown rubric");
 const components=rubrics.map(k=>{check(Object.hasOwn(input.partial,k)&&Number.isFinite(input.partial[k]),"Missing partial "+k);const baseline=a[shift(t,-12)][k]+med(recent.map(m=>a[m][k]-a[shift(m,-12)][k]));check(Number.isFinite(baseline),"Missing seasonal history");return {rubric:k,partial:input.partial[k],baseline,forecast:Math.max(input.partial[k],baseline)}});
 const T=components.filter(x=>x.rubric.startsWith("t_")).reduce((s,x)=>s+x.forecast,0)+ct,G=components.filter(x=>x.rubric.startsWith("g_")).reduce((s,x)=>s+x.forecast,0)+cg;
 const closed=benchmark.results[c]?.forecast;check(closed?.mode==="aggregate_siga_reconciliation","Closed SIGA benchmark missing");const sharing=input.closed_cgu_sharing+ct;
 const lo=target.amount*Math.min(...ratios),hi=target.amount*Math.max(...ratios);
 return {status:"experimental_hybrid_not_certified",history_kind:input.history_kind,closed:{month:c,revenue:closed.revenue,sharing,expense:closed.expense_plus_sharing-sharing,primary:closed.primary},partial:{month:t,revenue,sharing:T,expense:G,primary:revenue-T-G,components,revenue_ratio:med(ratios),revenue_ratio_months:train.map(([m])=>m),sensitivity:{revenue_min:lo,revenue_max:hi,primary_min:lo-T-G,primary_max:hi-T-G,note:"Observed historical ratio extrema, not confidence interval; expense fixed"}},cash:{sharing:ct,expense:cg}}
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 const [inputPath,refPath,cfgPath,outPath]=process.argv.slice(2);if(!outPath)throw Error('Usage: node project_hybrid_monthly.mjs INPUT REFERENCE MONTHLY_CONFIG NEW_OUTPUT');
 const root=new URL('../',import.meta.url),read=p=>fs.readFileSync(p,'utf8'),input=JSON.parse(read(inputPath)),ref=read(refPath),cfg=JSON.parse(read(cfgPath));if(input.as_of!==cfg.as_of||input.last_published_month!==cfg.last_published_month)throw Error('Vintage mismatch');const files=Object.fromEntries(Object.entries(cfg.paths).map(([k,v])=>[k,read(new URL(v,root))]));const result=projectMonthly(input,ref,calculate(files,cfg));result.hashes=Object.fromEntries([['input',read(inputPath)],['reference',ref],['config',read(cfgPath)],...Object.entries(files)].map(([k,v])=>[k,crypto.createHash('sha256').update(v).digest('hex')]));fs.writeFileSync(outPath,JSON.stringify(result,null,2)+'\n',{flag:'wx'});
}
