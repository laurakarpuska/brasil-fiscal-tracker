// Node >=18. No dependencies. Reference-only RTN history and seasonal benchmark.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
export function reference(tax,src,cutoff,targetMonths){
 const ok=(a,b)=>{if(!a)throw Error(b)};
 const parse=s=>{const [header,...lines]=s.trim().split(/\r?\n/),h=header.split(",");const o={};for(const l of lines){const v=l.split(",");ok(v.length===h.length&&!o[v[0]],"Invalid csv or duplicate month");o[v[0]]=Object.fromEntries(h.map((x,i)=>[x,v[i]]))}return o};
 const d=Object.fromEntries(Object.entries(src).filter(([k])=>k!=="meta").map(([k,v])=>[k,parse(v)])),meta=JSON.parse(src.meta);
 const num=(r,k)=>{const v=r?.[k];ok(v!==undefined&&v!==""&&Number.isFinite(Number(v)),"Missing "+k+" at "+r?.month);return Number(v)};
 const sum=a=>a.reduce((s,v)=>s+v,0), med=a=>{ok(a.length,"Empty median");a=[...a].sort((a,b)=>a-b);return (a[Math.floor((a.length-1)/2)]+a[Math.floor(a.length/2)])/2};
 const shift=(m,k)=>{const [y,mo]=m.split("-").map(Number);return new Date(Date.UTC(y,mo-1+k,1)).toISOString().slice(0,7)};
 const key=c=>"account_"+c.replaceAll(".","_");
 const tg=tax.rubrics.filter(r=>r.block!=="R"),codes=tg.flatMap(r=>r.rtn_paid_accounts);
 ok(new Set(codes).size===codes.length,"Duplicate account");for(const c of codes){ok(meta.classification[key(c)]&&meta.classification[key(c)].section!=="memorandum","Unknown or memo account "+c);ok(!codes.some(b=>b!==c&&c.startsWith(b+".")),"Ancestor overlap "+c)}
 const hist=Object.keys(d.paid).filter(m=>m<=cutoff).sort(),rows=[];let max=0;
 for(const m of hist){const p=d.paid[m],r=d.rtn[m],c=d.components[m],b=d.bridge[m],values={r_rfb_group:num(c,"rfb_administered_revenue_brl_mn")+num(c,"tax_incentives_signed_brl_mn"),r_rgps:num(c,"rgps_net_collection_brl_mn"),r_non_rfb_group:num(c,"non_rfb_revenue_brl_mn")};
  for(const rub of tg)values[rub.id]=sum(rub.rtn_paid_accounts.map(c=>num(p,key(c))));
  const R=values.r_rfb_group+values.r_rgps+values.r_non_rfb_group,T=sum(tg.filter(x=>x.block==="T").map(x=>values[x.id])),G=sum(tg.filter(x=>x.block==="G").map(x=>values[x.id])),ct=num(b,"revenue_sharing_effective_minus_paid_brl_mn"),cg=num(b,"primary_expenditure_effective_minus_paid_brl_mn");
  const checks=[R-num(r,"gross_revenue_brl_mn"),T-num(p,"account_1"),G-num(p,"account_2"),T+ct-num(r,"revenue_sharing_brl_mn"),G+cg-num(r,"primary_expenditure_brl_mn"),R-T-G-ct-cg-num(r,"primary_balance_above_line_brl_mn")];max=Math.max(max,...checks.map(Math.abs));ok(checks.every(v=>Math.abs(v)<.01),"Hierarchy or bridge mismatch "+m+" "+checks);
  rows.push({month:m,...values,sharing_cash_adjustment:ct,expense_cash_adjustment:cg,rt_total:R,sharing_paid:T,expense_paid:G,primary_rtn:num(r,"primary_balance_above_line_brl_mn")});
 }
 const map=Object.fromEntries(rows.map(r=>[r.month,r])),fields=Object.keys(rows[0]).filter(k=>k!=="month"&&!["rt_total","sharing_paid","expense_paid","primary_rtn","sharing_cash_adjustment","expense_cash_adjustment"].includes(k));
 const coarse=["r_rfb_group","r_rgps","r_non_rfb_group","sharing_paid","expense_paid"];
 function predictOne(f,m,end,method){
  const ly=map[shift(m,-12)]?.[f];ok(Number.isFinite(ly),"Missing lag12 "+f+" "+m);
  if(method==="seasonal")return ly;
  const sample=rows.filter(r=>r.month<=end&&map[shift(r.month,-12)]).slice(-3);
  ok(sample.length===3,"Missing three prior years");
  const pairs=sample.map(r=>[r[f],map[shift(r.month,-12)][f]]);
  if(method==="growth3"&&ly>0&&pairs.every(([a,b])=>a>0&&b>0&&a/b>=.5&&a/b<=2))return ly*med(pairs.map(([a,b])=>a/b));
  return ly+med(pairs.map(([a,b])=>a-b));
 }
 function forecast(m,end,method,gran){
  const cols=gran?fields:coarse,values=Object.fromEntries(cols.map(f=>[f,predictOne(f,m,end,method)]));
  const R=sum(coarse.slice(0,3).map(f=>values[f])),T=gran?sum(tg.filter(r=>r.block==="T").map(r=>values[r.id])):values.sharing_paid,G=gran?sum(tg.filter(r=>r.block==="G").map(r=>values[r.id])):values.expense_paid;
  const train=rows.filter(r=>r.month<=end).slice(-12),ct=med(train.map(r=>r.sharing_cash_adjustment)),cg=med(train.map(r=>r.expense_cash_adjustment));
  return {values,revenue:R,sharing_paid:T,expense_paid:G,sharing_cash_adjustment:ct,expense_cash_adjustment:cg,primary:R-T-G-ct-cg}
 }
 const methods=["seasonal","additive3","growth3"];const hold=rows.slice(-36),errors=[];
 for(const r of hold){const m=r.month,end=shift(m,-2);for(const gran of [false,true])for(const method of methods){const f=forecast(m,end,method,gran);errors.push({month:m,training_end:end,granularity:gran?"28_components":"5_components",method,actual:r.primary_rtn,forecast:f.primary,error:f.primary-r.primary_rtn})}}
 const metrics=[];for(const granularity of ["28_components","5_components"])for(const method of methods){const es=errors.filter(r=>r.granularity===granularity&&r.method===method).map(r=>r.error);metrics.push({granularity,method,n:es.length,rmse:Math.sqrt(sum(es.map(v=>v*v))/es.length),mae:sum(es.map(Math.abs))/es.length,bias:sum(es)/es.length})}
 const forecasts=Object.fromEntries(targetMonths.map(m=>[m,Object.fromEntries(methods.map(method=>[method,forecast(m,cutoff,method,true)]))]));
 return {status:"RTN_reference_only_not_SIGA_granular_nowcast",history:rows,metrics,errors,forecasts,checks:{months:rows.length,first:rows[0].month,last:rows.at(-1).month,identities:rows.length*6,max_identity_difference_brl_mn:max,granular_expense_sharing:tg.length,available_revenue_groups:3,target_rubrics:tax.rubrics.length}}
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 const [configPath,out]=process.argv.slice(2);if(!configPath||!out)throw Error('Usage: node build_granular_reference.mjs CONFIG NEW_OUT');if(fs.existsSync(out))throw Error('Refusing overwrite');
 const root=fileURLToPath(new URL('../',import.meta.url)),config=JSON.parse(fs.readFileSync(configPath,'utf8')),tax=JSON.parse(fs.readFileSync(path.resolve(root,config.taxonomy),'utf8'));
 const src=Object.fromEntries(Object.entries(config.paths).map(([k,p])=>[k,fs.readFileSync(path.resolve(root,p),'utf8')]));const r=reference(tax,src,config.cutoff,config.target_months);r.input_sha256=Object.fromEntries(Object.entries(src).map(([k,v])=>[k,crypto.createHash('sha256').update(v).digest('hex')]));
 const csv=rows=>{const h=Object.keys(rows[0]);return [h.join(","),...rows.map(r=>h.map(k=>r[k]??"").join(","))].join("\n")+"\n"};fs.mkdirSync(out,{recursive:true});for(const [k,rows] of [['history',r.history],['metrics',r.metrics],['errors',r.errors]])fs.writeFileSync(path.join(out,k+'.csv'),csv(rows));const {history,errors,...summary}=r;fs.writeFileSync(path.join(out,'summary.json'),JSON.stringify(summary,null,2)+'\n');console.log(r.checks);
}
