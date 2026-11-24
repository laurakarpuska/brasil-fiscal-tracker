import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
export function estimateRemaining(input){
 const fail=(ok,msg)=>{if(!ok)throw Error(msg)};
 const median=values=>{const a=[...values].sort((x,y)=>x-y);return (a[Math.floor((a.length-1)/2)]+a[Math.floor(a.length/2)])/2};
 const finite=x=>typeof x==="number"&&Number.isFinite(x);
 const date=s=>typeof s==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(s)&&Number.isFinite(Date.parse(s));
 const month=s=>typeof s==="string"&&/^\d{4}-(0[1-9]|1[0-2])$/.test(s);
 const min=input.min_comparable_months??6;fail(Number.isInteger(min)&&min>=6,"Minimum comparable months must be >=6");
 fail(date(input.as_of)&&month(input.target_month)&&input.as_of.slice(0,7)===input.target_month,"Partial-month vintage required");
 function valid(r){return r.rubric_id&&r.source&&r.calendar_phase&&month(r.month)&&date(r.snapshot_date)&&date(r.data_through)&&r.data_through<=r.snapshot_date&&r.data_through.slice(0,7)===r.month&&r.snapshot_date.slice(0,7)===r.month&&r.coverage_confirmed===true&&Number.isInteger(r.business_days_remaining)&&r.business_days_remaining>=0&&finite(r.observed_brl_mn)&&finite(r.scale_brl_mn)&&r.scale_brl_mn>0&&r.scale_source&&date(r.scale_as_of)&&r.scale_as_of<=r.snapshot_date}
 const seen=new Set();for(const r of input.history){fail(valid(r)&&finite(r.final_brl_mn)&&date(r.final_available_date)&&r.final_available_date.slice(0,7)>r.month&&r.final_source,"Invalid historical snapshot");const k=[r.rubric_id,r.month,r.snapshot_date,r.calendar_phase].join("|");fail(!seen.has(k),"Duplicate historical snapshot");seen.add(k)}
 function eligible(t,cutoff){
  // Strictly older months, published final data at origin, exact phase and remaining business days.
  const rows=input.history.filter(r=>r.rubric_id===t.rubric_id&&r.month<t.month&&r.final_available_date<=cutoff&&r.snapshot_date<cutoff&&r.business_days_remaining===t.business_days_remaining&&r.calendar_phase===t.calendar_phase);
  const byMonth=new Map();for(const r of rows){const old=byMonth.get(r.month);if(!old||r.snapshot_date>old.snapshot_date)byMonth.set(r.month,r)}
  return [...byMonth.values()].sort((a,b)=>a.month.localeCompare(b.month))
 }
 function predict(t,cutoff){
  const rows=eligible(t,cutoff);if(rows.length<min)return {status:"insufficient_comparable_vintages",n:rows.length,remaining_brl_mn:null,forecast_brl_mn:null};
  const ratio=median(rows.map(r=>(r.final_brl_mn-r.observed_brl_mn)/r.scale_brl_mn)),remaining=ratio*t.scale_brl_mn;
  return {status:"estimated",n:rows.length,remaining_ratio:ratio,remaining_brl_mn:remaining,forecast_brl_mn:t.observed_brl_mn+remaining,training_months:rows.map(r=>r.month)}
 }
 const targetIds=new Set(),results=[];for(const t of input.targets){fail(valid(t)&&t.month===input.target_month&&t.snapshot_date<=input.as_of,"Unverified target coverage or invalid record");fail(!targetIds.has(t.rubric_id),"Duplicate target rubric");targetIds.add(t.rubric_id);results.push({rubric_id:t.rubric_id,observed_brl_mn:t.observed_brl_mn,...predict(t,input.as_of)})}
 fail(results.length>0,"No target rubrics");
 const errors=[];for(const t of input.history.filter(r=>targetIds.has(r.rubric_id)&&r.final_available_date<=input.as_of)){const p=predict(t,t.snapshot_date);if(p.status==="estimated")errors.push({rubric_id:t.rubric_id,month:t.month,snapshot_date:t.snapshot_date,error_brl_mn:p.forecast_brl_mn-t.final_brl_mn})}
 return {as_of:input.as_of,target_month:input.target_month,status:results.every(r=>r.status==="estimated")?"component_remainders_estimated":"incomplete_no_total",results,retrospective_errors:errors,notes:"No interpolation or automatic aggregation across signed fiscal buckets. Source vintages and independently reconciled mapping required."}
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 const [input,out]=process.argv.slice(2);if(!input||!out)throw Error('Usage: node estimate_daily_remainder.mjs INPUT.json NEW_OUTPUT.json');
 if(fs.existsSync(out))throw Error('Refusing to overwrite vintage');const r=estimateRemaining(JSON.parse(fs.readFileSync(input,'utf8')));fs.writeFileSync(out,JSON.stringify(r,null,2)+'\n',{flag:'wx'});console.log(r.status);
}
