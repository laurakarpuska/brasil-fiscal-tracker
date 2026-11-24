import fs from 'node:fs';
import {buildCrosswalk,estimateBridge,granular} from '../scripts/granular_engine.mjs';
const tax=JSON.parse(fs.readFileSync(new URL('../config/rubrics_v1.json',import.meta.url),'utf8'));
function synthetic(tax){
 const month="2026-10",as_of="2026-11-24",src={url:"synthetic",captured_on:"2026-11-20",sha256:"0".repeat(64),local_path:"synthetic"},rows=[],training=[],zero_rubrics=[];
 const mk=(id,kind,rubric,amount,financial=false)=>{let row={kind,month,raw_id:id,source_id:"s",sphere:"F",uo:"001",source_code:"001",nature:id,exercise:"2026",primary_id:financial?"F":"P",origin_year:"2026",eof:financial?"0":"1",action:"0001",function:"01",subfunction:"001",gnd:"3",modality:"90",payment_type:"pago",gross_brl:amount,deduction_signed_brl:"0",net_brl:amount,amount_brl:amount};rows.push(row);training.push({...row,disposition:"include",rubric_id:rubric,evidence_source:"s",evidence_locator:"synthetic",reason:"synthetic",rtn_account:tax.rubrics.find(r=>r.id===rubric)?.rtn_paid_accounts?.[0],financial_impact_evidence:financial?"synthetic":null})};
 mk("rev","revenue","r_irpj","100000000");mk("transfer","expense","t_fpe_fpm","20000000");mk("expense","expense","g_personnel","30000000");mk("fin","expense","t_constitutional","5000000",true);
 const used=new Set(training.map(r=>r.rubric_id));for(const r of tax.rubrics)if(!used.has(r.id))zero_rubrics.push({rubric_id:r.id,reason:"synthetic explicit zero",source_id:"s"});
 const input={month,as_of,mode:"closed",unit:"BRL",unit_confirmed:true,raw_coverage_reviewed:true,history_kind:"revised",allow_unvalidated_bridges:true,sources:{s:src},rows,zero_rubrics,known_adjustments_review:{source_id:"s",reason:"synthetic"},known_adjustments:[{id:"a",rubric_id:"g_currency",amount_brl_mn:1,reason:"synthetic",source_id:"s",basis:"value_paid"}],history:[],cash_bridge:{sharing_brl_mn:.2,expenditure_brl_mn:-.1,method:"synthetic",training_end:"2026-09",source_id:"s"},controls:Object.fromEntries(Object.entries({R_PRIMARY:"100000000",R_FINANCIAL:"0",E_PRIMARY:"50000000",E_FINANCIAL:"5000000"}).map(([k,v])=>[k,{amount_brl:v,source_id:"s"}]))};
 return {input,training,crosswalk:buildCrosswalk(tax,training)}
}
function tests(tax){
 const ok=(a,b)=>{if(!a)throw Error(b)},throws=(f,b)=>{let pass=false;try{f()}catch(e){pass=true}ok(pass,b)};
 const {input,training,crosswalk}=synthetic(tax),g=granular(tax,crosswalk,input);
 ok(Math.abs(g.primary-43.9)<1e-9,"Fiscal identity");ok(g.components.length===39,"39 rubrics");ok(g.unvalidated_rubrics.length===39,"Unvalidated corrections flagged");
 ok(granular(tax,{...crosswalk,rules:crosswalk.rules.slice(1)},input).status==="blocked_unmapped","Unmapped must block");
 throws(()=>granular(tax,crosswalk,{...input,controls:{...input.controls,E_PRIMARY:{amount_brl:"1",source_id:"s"}}}),"Wrong control");
 throws(()=>buildCrosswalk(tax,[...training,{...training[0],rubric_id:"r_irpf"}]),"Conflict");
 throws(()=>granular(tax,crosswalk,{...input,allow_unvalidated_bridges:false}),"Unvalidated opt-in");
 throws(()=>granular(tax,crosswalk,{...input,rows:[...input.rows,input.rows[0]]}),"Duplicate");
 throws(()=>granular(tax,crosswalk,{...input,zero_rubrics:input.zero_rubrics.slice(1)}),"Missing zero evidence");
 throws(()=>buildCrosswalk(tax,training.map(r=>r.raw_id==="fin"?{...r,financial_impact_evidence:null}:r)),"Financial evidence");
 const hs=[];for(let i=0;i<60;i++){const m=new Date(Date.UTC(2019,i,1)).toISOString().slice(0,7),next=new Date(Date.UTC(2019,i+1,1)).toISOString().slice(0,7);hs.push({rubric_id:"r_irpj",month:m,origin_date:next+"-01",available_on:next+"-20",mapped_plus_known_brl_mn:100+i,rtn_brl_mn:102+i})}
 const br=estimateBridge(hs,"r_irpj",200,"2026-10","2026-11-24",false);ok(br.method==="median12"&&br.adjustment===2&&br.n_eval>=24,"Walk forward bridge "+JSON.stringify(br));
 return {assertions:11,synthetic_primary:g.primary,bridge:br}
}
console.log(tests(tax));
