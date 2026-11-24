// Granular fiscal engine — exact keys and signed BRL cents.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
function keyOf(row){
 const fields=row.kind==="revenue"?["exercise","sphere","primary_id","nature","uo","source_code"]:row.kind==="expense"?["origin_year","sphere","eof","uo","action","function","subfunction","source_code","gnd","nature","modality","payment_type"]:null;
 if(!fields)throw Error("Invalid kind");
 return JSON.stringify([row.kind,...fields.map(f=>{const v=row[f];if(typeof v!=="string"||!v||v.trim()!==v)throw Error("Missing/noncanonical key field "+f);return v})]);
}
export function buildCrosswalk(tax,records){
 const lookup=new Map(tax.rubrics.map(r=>[r.id,r])),rules=new Map();
 for(const row of records){const key=keyOf(row);if(!row.evidence_source||!row.evidence_locator||!row.reason)throw Error("Missing crosswalk evidence");
  let rubric=row.rubric_id??null;
  if(row.disposition==="include"&&row.kind==="expense"){const code=row.rtn_account;if(typeof code!=="string")throw Error("RTN account required");const matches=tax.rubrics.filter(r=>r.block!=="R"&&r.rtn_paid_accounts.some(a=>code===a||code.startsWith(a+".")));if(matches.length!==1)throw Error("Unknown or ambiguous RTN account "+code);if(rubric!==null&&rubric!==matches[0].id)throw Error("Supplied rubric contradicts RTN account");rubric=matches[0].id}
  if(row.disposition==="include"&&(!lookup.has(rubric)||(row.kind==="revenue")!==(lookup.get(rubric).block==="R")))throw Error("Invalid rubric");
  if(row.disposition==="exclude"){if(rubric!==null)throw Error("Excluded row cannot have fiscal rubric")}else if(row.disposition!=="include")throw Error("Explicit disposition required");
  if(row.disposition==="include"&&((row.kind==="expense"&&row.eof==="0")||(row.kind==="revenue"&&row.primary_id==="F"))&&!row.financial_impact_evidence)throw Error("Financial reclassification requires evidence");
  const rule={key,disposition:row.disposition,rubric_id:rubric,rtn_account:row.rtn_account??null,evidence_source:row.evidence_source,evidence_locator:row.evidence_locator,reason:row.reason,financial_impact_evidence:row.financial_impact_evidence??null};
  const prev=rules.get(key);if(prev){if(prev.disposition!==rule.disposition||prev.rubric_id!==rule.rubric_id)throw Error("Conflicting exact key "+key);continue}rules.set(key,rule)
 }
 return {taxonomy_version:tax.version,key_version:"v1",rules:[...rules.values()].sort((a,b)=>a.key.localeCompare(b.key))}
}
export function estimateBridge(history,rubric,x,month,asOf,allow){
 const median=v=>{let a=[...v].sort((a,b)=>a-b);return(a[Math.floor((a.length-1)/2)]+a[Math.floor(a.length/2)])/2};
 const fit=(method,train,value)=>{if(method==="zero")return 0;if(method==="median12")return median(train.slice(-12).map(a=>a.rtn_brl_mn-a.mapped_plus_known_brl_mn));const q=train.slice(-60),mean=a=>a.reduce((s,v)=>s+v,0)/a.length,mx=mean(q.map(a=>a.mapped_plus_known_brl_mn)),my=mean(q.map(a=>a.rtn_brl_mn-a.mapped_plus_known_brl_mn)),den=q.reduce((s,a)=>s+(a.mapped_plus_known_brl_mn-mx)**2,0);if(den<1e-10)return null;const b=q.reduce((s,a)=>s+(a.mapped_plus_known_brl_mn-mx)*(a.rtn_brl_mn-a.mapped_plus_known_brl_mn-my),0)/den;return my+b*(value-mx)};
 const eligible=history.filter(a=>a.rubric_id===rubric&&a.month<month&&a.available_on<=asOf).sort((a,b)=>a.month.localeCompare(b.month)),methods=["zero","median12","ols60"],tests=[];
 for(const a of eligible){const tr=eligible.filter(b=>b.month<a.month&&b.available_on<=a.origin_date);if(tr.length<24)continue;const p=methods.map(m=>fit(m,tr,a.mapped_plus_known_brl_mn)),actual=a.rtn_brl_mn-a.mapped_plus_known_brl_mn;tests.push({month:a.month,errors:Object.fromEntries(methods.map((m,i)=>[m,p[i]===null?null:p[i]-actual]))})}
 const evalRows=tests.slice(-36),metric=(rows,m)=>{const e=rows.map(r=>r.errors[m]);return {n:e.length,mae:e.length?e.reduce((s,v)=>s+Math.abs(v),0)/e.length:null,rmse:e.length?Math.sqrt(e.reduce((s,v)=>s+v*v,0)/e.length):null}};
 const metrics=Object.fromEntries(methods.map(m=>[m,metric(evalRows.filter(r=>r.errors[m]!==null),m)]));
 let method="zero",status="unvalidated_zero";
 if(evalRows.length>=24){status="retrospective_selected";for(const m of methods.slice(1)){const matched=evalRows.filter(r=>r.errors[m]!==null&&r.errors[method]!==null);if(matched.length>=24&&metric(matched,m).mae<.95*metric(matched,"zero").mae&&metric(matched,m).mae<metric(matched,method).mae&&fit(m,eligible,x)!==null)method=m}}
 if(status==="unvalidated_zero"&&!allow)throw Error("Insufficient bridge history for "+rubric+"; no validated bridge");
 return {method,status,adjustment:fit(method,eligible,x),n_train:eligible.length,n_eval:evalRows.length,metrics,eval_months:evalRows.map(a=>a.month)}
}
export function granular(tax,crosswalk,input){
 const ok=(a,b)=>{if(!a)throw Error(b)},finite=v=>typeof v==="number"&&Number.isFinite(v),iso=v=>typeof v==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(v)&&Number.isFinite(Date.parse(v)),month=v=>typeof v==="string"&&/^\d{4}-(0[1-9]|1[0-2])$/.test(v);
 const cents=v=>{ok(typeof v==="string"&&/^-?\d+(?:\.\d{1,2})?$/.test(v),"Noncanonical BRL amount "+v);const neg=v.startsWith("-");const [whole,dec=""]=v.replace(/^-/,"").split(".");return(neg?-1n:1n)*(BigInt(whole)*100n+BigInt(dec.padEnd(2,"0")))},mn=x=>Number(x)/1e8;
 const src=id=>{const s=input.sources?.[id];ok(s&&typeof s.url==="string"&&s.url&&iso(s.captured_on)&&s.captured_on<=input.as_of&&/^[a-f0-9]{64}$/.test(s.sha256)&&s.local_path,"Invalid/unavailable source "+id);return s};
 ok(tax.version===crosswalk.taxonomy_version&&crosswalk.key_version==="v1","Crosswalk/taxonomy mismatch");
 ok(month(input.month)&&iso(input.as_of)&&input.month<=input.as_of.slice(0,7),"Invalid target or cutoff");
 ok(input.mode===(input.month===input.as_of.slice(0,7)?"partial":"closed"),"Calendar/mode mismatch");
 ok(input.unit==="BRL"&&(input.unit_confirmed===true||input.allow_inferred_unit===true),"Unit unconfirmed");
 ok(input.raw_coverage_reviewed===true,"Coverage review required");
 ok(input.history_kind==="revised"||input.history_kind==="real_time","History vintage type required");
 const byRub=new Map(tax.rubrics.map(r=>[r.id,{...r,observed_cents:0n,observed_rap_cents:0n,observed_financial_cents:0n,rows:0,known:0,remaining:0}]));
 const rules=new Map();for(const r of crosswalk.rules){ok(!rules.has(r.key),"Duplicate rule");rules.set(r.key,r)}
 const totals={R_PRIMARY:0n,R_FINANCIAL:0n,E_PRIMARY:0n,E_FINANCIAL:0n},seen=new Set(),audit=[],unmapped=[],excluded=[];
 for(const row of input.rows){ok(row.month===input.month&&row.raw_id&&!seen.has(row.raw_id),"Duplicate row or wrong month");seen.add(row.raw_id);src(row.source_id);ok(["F","S"].includes(row.sphere),"Export must be restricted to fiscal/social security spheres");let g,v;
  if(row.kind==="revenue"){ok(row.exercise===input.month.slice(0,4),"Wrong revenue exercise");const gross=cents(row.gross_brl),ded=cents(row.deduction_signed_brl);v=cents(row.net_brl);ok(gross+ded===v,"Revenue identity failed "+row.raw_id);g=row.primary_id==="P"?"R_PRIMARY":row.primary_id==="F"?"R_FINANCIAL":null}
  else if(row.kind==="expense"){v=cents(row.amount_brl);ok(["pago","rap"].includes(row.payment_type),"Invalid payment type");ok(/^\d{4}$/.test(row.origin_year)&&((row.payment_type==="pago"&&row.origin_year===input.month.slice(0,4))||(row.payment_type==="rap"&&row.origin_year<input.month.slice(0,4))),"Wrong origin/payment period");g=["1","2","3","6","7","8","9"].includes(row.eof)?"E_PRIMARY":row.eof==="0"?"E_FINANCIAL":null}else throw Error("Invalid raw kind");
  if(g===null){ok(v===0n,"Nonzero unclassified fiscal flag "+row.raw_id);audit.push({id:row.raw_id,status:"unclassified_zero"});continue}
  totals[g]+=v;if(v===0n){audit.push({id:row.raw_id,group:g,status:"zero_raw",amount_brl_mn:0});continue}
  const key=keyOf(row),rule=rules.get(key);if(!rule){unmapped.push({id:row.raw_id,key,group:g,amount_brl_mn:mn(v)});continue}
  src(rule.evidence_source);ok(rule.evidence_locator&&rule.reason,"Missing applied mapping evidence");
  if(rule.disposition==="exclude"){excluded.push({id:row.raw_id,key,group:g,amount_brl_mn:mn(v),reason:rule.reason});audit.push({id:row.raw_id,group:g,status:"excluded",amount_brl_mn:mn(v),evidence:rule.evidence_source});continue}
  const rub=byRub.get(rule.rubric_id);ok(rule.disposition==="include"&&rub&&((row.kind==="revenue")===(rub.block==="R")),"Invalid applied mapping");
  if(g.endsWith("FINANCIAL"))ok(rule.financial_impact_evidence,"Unverified financial reclassification");
  rub.observed_cents+=v;rub.rows++;if(row.payment_type==="rap")rub.observed_rap_cents+=v;if(g.endsWith("FINANCIAL"))rub.observed_financial_cents+=v;audit.push({id:row.raw_id,group:g,status:"mapped",rubric_id:rub.id,amount_brl_mn:mn(v),evidence:rule.evidence_source})
 }
 for(const [g,v] of Object.entries(totals)){const c=input.controls?.[g];ok(c,"Missing independent control "+g);src(c.source_id);ok(cents(c.amount_brl)===v,"Independent control mismatch "+g)}
 ok(input.rows.length>0,"Empty raw export");
 const raw_controls=Object.fromEntries(Object.entries(totals).map(([g,v])=>[g,mn(v)]));
 if(unmapped.length)return {status:"blocked_unmapped",month:input.month,as_of:input.as_of,unmapped,unmapped_absolute_brl_mn:unmapped.reduce((s,r)=>s+Math.abs(r.amount_brl_mn),0),excluded,audit,raw_controls};
 const zeros=new Map();for(const z of input.zero_rubrics||[]){ok(byRub.has(z.rubric_id)&&!zeros.has(z.rubric_id)&&z.reason,"Invalid zero rubric");src(z.source_id);zeros.set(z.rubric_id,z)}
 for(const rub of byRub.values())if(!rub.rows)ok(zeros.has(rub.id),"No observed rows or explicit zero evidence for "+rub.id);else ok(!zeros.has(rub.id),"Mapped rubric also marked zero");
 const adjReview=input.known_adjustments_review;ok(adjReview?.reason,"Explicit known adjustment review required");src(adjReview.source_id);
 const adjIds=new Set();for(const a of input.known_adjustments||[]){ok(a.id&&!adjIds.has(a.id)&&byRub.has(a.rubric_id)&&finite(a.amount_brl_mn)&&a.reason,"Invalid known adjustment");adjIds.add(a.id);src(a.source_id);const rub=byRub.get(a.rubric_id);ok(a.basis===(rub.block==="R"?"revenue_effective":"value_paid"),"Adjustment wrong basis");rub.known+=a.amount_brl_mn}
 if(input.mode==="partial"){const daily=input.daily_remainders;ok(daily?.status==="component_remainders_estimated"&&daily.target_month===input.month&&daily.as_of===input.as_of,"Missing validated partial-month remainder bundle");const dailyRows=new Map();for(const d of daily.results){ok(!dailyRows.has(d.rubric_id),"Duplicate daily result");dailyRows.set(d.rubric_id,d)}ok(dailyRows.size===byRub.size,"Daily bundle must cover every rubric");for(const rub of byRub.values()){const d=dailyRows.get(rub.id);ok(d?.status==="estimated"&&d.n>=6&&finite(d.remaining_brl_mn)&&Math.abs(d.observed_brl_mn-mn(rub.observed_cents))<.000001,"Daily observed amount or coverage mismatch "+rub.id);rub.remaining=d.remaining_brl_mn}}else ok(!input.daily_remainders,"Closed month must not use partial remainder");
 const histKeys=new Set();for(const h of input.history){const rub=byRub.get(h.rubric_id),k=h.rubric_id+"|"+h.month;ok(rub&&!histKeys.has(k)&&month(h.month)&&h.month<input.month&&iso(h.available_on)&&h.available_on<=input.as_of&&iso(h.origin_date)&&h.origin_date.slice(0,7)>h.month&&h.origin_date<h.available_on&&iso(h.siga_snapshot_on)&&finite(h.rtn_brl_mn)&&finite(h.mapped_plus_known_brl_mn)&&h.basis===(rub.block==="R"?"revenue_effective":"value_paid"),"Invalid paired history "+k);histKeys.add(k);src(h.siga_source);src(h.rtn_source);if(input.history_kind==="real_time")ok(h.siga_snapshot_on<=h.origin_date,"Lookahead in real-time history")}
 const components=[];for(const rub of byRub.values()){const observed=mn(rub.observed_cents),base=observed+rub.remaining+rub.known,bridge=estimateBridge(input.history,rub.id,base,input.month,input.as_of,input.allow_unvalidated_bridges===true);components.push({rubric_id:rub.id,block:rub.block,label:rub.label,observed_brl_mn:observed,remaining_brl_mn:rub.remaining,known_adjustment_brl_mn:rub.known,estimated_residual_brl_mn:bridge.adjustment,forecast_brl_mn:base+bridge.adjustment,rap_observed_brl_mn:mn(rub.observed_rap_cents),financial_reclass_observed_brl_mn:mn(rub.observed_financial_cents),mapped_rows:rub.rows,bridge})}
 const cash=input.cash_bridge;ok(cash&&finite(cash.sharing_brl_mn)&&finite(cash.expenditure_brl_mn)&&cash.method&&month(cash.training_end)&&cash.training_end<input.month,"Invalid paid-to-effective bridge");src(cash.source_id);
 const total=b=>components.filter(x=>x.block===b).reduce((s,x)=>s+x.forecast_brl_mn,0),revenue=total("R"),sharing_paid=total("T"),expense_paid=total("G"),sharing=sharing_paid+cash.sharing_brl_mn,expenditure=expense_paid+cash.expenditure_brl_mn;
 return {status:"granular_provisional",mode:input.mode,month:input.month,as_of:input.as_of,taxonomy_version:tax.version,history_kind:input.history_kind,raw_controls,revenue,sharing,expenditure,sharing_paid,expense_paid,cash_bridge:cash,primary:revenue-sharing-expenditure,components,excluded,audit,unvalidated_rubrics:components.filter(x=>x.bridge.status==="unvalidated_zero").map(x=>x.rubric_id),limitations:["Actual input semantics require review; revised backtest is not real-time; paid-to-effective adjustment at block level."]}
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 const [mode,taxPath,inPath,out,crosswalkPath]=process.argv.slice(2);if(!mode||!taxPath||!inPath||!out)throw Error('Usage: node granular_engine.mjs crosswalk TAXONOMY RECORDS OUTPUT | forecast TAXONOMY BUNDLE OUTPUT CROSSWALK');
 if(fs.existsSync(out))throw Error('Refusing overwrite');const load=p=>JSON.parse(fs.readFileSync(p,'utf8')),tax=load(taxPath),input=load(inPath);
 let result;if(mode==='crosswalk')result=buildCrosswalk(tax,input);else if(mode==='forecast'){
 if(!crosswalkPath)throw Error('Crosswalk required');for(const [id,s] of Object.entries(input.sources)){const bytes=fs.readFileSync(path.resolve(path.dirname(inPath),s.local_path));if(crypto.createHash('sha256').update(bytes).digest('hex')!==s.sha256)throw Error('Source SHA256 mismatch '+id)}
 result=granular(tax,load(crosswalkPath),input);result.input_hashes=Object.fromEntries([['taxonomy',taxPath],['bundle',inPath],['crosswalk',crosswalkPath]].map(([k,p])=>[k,crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')]));
 }else throw Error('Unknown mode');fs.writeFileSync(out,JSON.stringify(result,null,2)+'\n',{flag:'wx'});console.log(result.status??'crosswalk_built');if(result.status==='blocked_unmapped')process.exitCode=2;
}
