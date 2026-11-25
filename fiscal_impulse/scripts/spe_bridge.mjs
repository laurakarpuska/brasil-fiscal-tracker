import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
function bridge(rtext,ctext,btext,stext){
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  const parse=s=>{const [h,...ls]=s.trim().split(/\r?\n/);const keys=h.split(",");return ls.map(l=>{const a=l.split(",");check(a.length===keys.length,"CSV width");return Object.fromEntries(keys.map((k,i)=>[k,i===0||k==="source_pages"?a[i]:a[i]===""?null:Number(a[i])]))})};
  const r=parse(rtext),c=parse(ctext),b=parse(btext),s=parse(stext),cm=new Map(c.map(x=>[x.month,x])),bm=new Map(b.map(x=>[x.month,x])),sm=new Map(s.map(x=>[Number(x.year),x]));
  const get=(x,k)=>{check(x&&Number.isFinite(x[k]),"Missing "+k+" "+x?.month);return x[k]};
  const near=(a,b,t,msg)=>check(Math.abs(a-b)<=t,msg+" "+a+" vs "+b);
  const sum=(a,k)=>a.reduce((v,x)=>v+get(x,k),0);
  check(new Set(r.map(x=>x.month)).size===r.length,"Duplicate RTN");check(cm.size===c.length&&bm.size===b.length,"Duplicate month");
  const rows=[];let maxGDP=0,maxBridge=0,maxBCB=0,maxPublished=0;const warnings=[];
  for(let y=Number(r[0].month.slice(0,4));y<=Number(r.at(-1).month.slice(0,4));y++){
    const months=Array.from({length:12},(_,i)=>`${y}-${String(i+1).padStart(2,"0")}`),a=months.map(m=>r.find(x=>x.month===m));if(a.some(x=>!x)){check(y===Number(r.at(-1).month.slice(0,4)),"Incomplete past year "+y);continue}
    const q=months.map(m=>cm.get(m)),p=months.map(m=>bm.get(m)),g=get(p[11],"gdp_12m_brl_million"),gSum=sum(p,"gdp_monthly_brl_million"),gDiff=gSum-g;check(g>0,"GDP nonpositive");
    const above=sum(a,"primary_balance_above_line_brl_mn"),ma=sum(q,"methodological_adjustments_brl_mn"),itaipu=sum(q,"methodological_itaipu_brl_mn"),cash=sum(q,"methodological_cash_accrual_brl_mn"),pis=sum(q,"methodological_pis_pasep_brl_mn"),lc=sum(q,"methodological_lc194_brl_mn"),disc=sum(q,"statistical_discrepancy_brl_mn"),below=sum(q,"primary_balance_below_line_brl_mn"),bcb=sum(p,"gc_primary_balance_brl_million"),published=get(p[11],"gc_primary_balance_12m_pct_gdp");
    near(ma,itaipu+cash+pis+lc,1e-5,"Methodological bridge "+y);near(above+ma+disc,below,1e-5,"RTN primary bridge "+y);maxBridge=Math.max(maxBridge,Math.abs(above+ma+disc-below));maxGDP=Math.max(maxGDP,Math.abs(gDiff));maxBCB=Math.max(maxBCB,Math.abs(below-bcb));
    const pct=x=>100*x/g;const abovePct=pct(above),belowPct=pct(below),bcbPct=pct(bcb),diffPublished=bcbPct-published;maxPublished=Math.max(maxPublished,Math.abs(diffPublished));if(Math.abs(diffPublished)>0.015)warnings.push({year:y,type:"BCB ratio mismatch",gap_pp:diffPublished});if(Math.abs(gDiff)>1)warnings.push({year:y,type:"monthly vs rolling GDP",gap_brl_mn:gDiff});if(Math.abs(below-bcb)>0.1)warnings.push({year:y,type:"RTN below vs BCB",gap_brl_mn:below-bcb});
    const prev=rows.at(-1),sp=sm.get(y),prevsp=sm.get(y-1);
    if(sp)near(published,sp.observed_pct_actual_gdp,0.000001,"SPE observed vs BCB "+y);
    if(sp&&prevsp)near(sp.structural_pct_potential_gdp-prevsp.structural_pct_potential_gdp,sp.structural_adjustment_pp_potential_gdp,0.000001,"SPE SPB change");
    rows.push({year:y,gdp_brl_mn:g,gdp_sum_monthly_gap_brl_mn:gDiff,rtn_above_brl_mn:above,method_adjustment_brl_mn:ma,itaipu_brl_mn:itaipu,cash_accrual_brl_mn:cash,pis_pasep_brl_mn:pis,lc194_brl_mn:lc,discrepancy_brl_mn:disc,rtn_below_brl_mn:below,bcb_below_brl_mn:bcb,above_pct_actual_gdp:abovePct,bcb_below_calc_pct_actual_gdp:bcbPct,bcb_below_published_pct_actual_gdp:published,bcb_calc_minus_published_pp:diffPublished,rtn_headline_pp:prev?prev.above_pct_actual_gdp-abovePct:null,bcb_headline_pp:prev?prev.bcb_below_calc_pct_actual_gdp-bcbPct:null,spe_observed_pct_actual_gdp:sp?.observed_pct_actual_gdp??null,spe_recurring_pct_actual_gdp:sp?.recurring_pct_actual_gdp??null,spe_structural_pct_potential_gdp:sp?.structural_pct_potential_gdp??null,spe_stance_pp_potential_gdp:sp?.stance_pp_potential_gdp??null,spe_structural_adjustment_pp_potential_gdp:sp?.structural_adjustment_pp_potential_gdp??null,spe_net_nonrecurring_pp_actual_gdp:sp?sp.observed_pct_actual_gdp-sp.recurring_pct_actual_gdp:null,spe_observed_change_pp:sp&&prevsp?sp.observed_pct_actual_gdp-prevsp.observed_pct_actual_gdp:null,spe_recurring_change_pp:sp&&prevsp?sp.recurring_pct_actual_gdp-prevsp.recurring_pct_actual_gdp:null});
  }
  const cols=Object.keys(rows[0]);const csv=cols.join(",")+"\n"+rows.map(row=>cols.map(k=>row[k]===null?"":k==="year"?String(row[k]):row[k].toFixed(8)).join(",")).join("\n")+"\n";
  return {csv,rows,diagnostics:{years:rows.length,first:rows[0].year,last:rows.at(-1).year,maxGDP,maxBridge,maxBCB,maxPublished,warnings}};
}
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
const out=bridge(read('siga_short_term/data/rtn/2026-09/rtn_monthly.csv'),read('siga_short_term/data/rtn/2026-09/reconciliation_monthly.csv'),read('siga_short_term/data/bcb/bcb_monthly.csv'),read('fiscal_impulse/data/spe/2026-11/spe_published_recent.csv'));
if(process.argv[2])fs.writeFileSync(process.argv[2],out.csv,{flag:'wx'});else process.stdout.write(out.csv);
console.error(JSON.stringify(out.diagnostics,null,2));
