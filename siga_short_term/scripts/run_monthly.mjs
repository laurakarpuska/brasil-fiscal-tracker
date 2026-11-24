// Node >=18, no third-party packages. Monetary quantities in BRL millions.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
export function calculate(files,cfg,granularByMonth){
 const check=(ok,s)=>{if(!ok)throw Error(s)};
 const parse=s=>{const [h,...ls]=s.trim().split(/\r?\n/),cs=h.split(","),o={};for(const l of ls){const v=l.split(",");check(v.length===cs.length,"Invalid CSV width");check(!o[v[0]],"Duplicate key "+v[0]);o[v[0]]=Object.fromEntries(cs.map((c,i)=>[c,v[i]]))}return o};
 const val=(r,k)=>r?.[k]!=null&&r[k]!==""&&Number.isFinite(Number(r[k]))?Number(r[k]):NaN;
 const need=(v,s)=>{check(Number.isFinite(v),"Missing "+s);return v};
 const sum=a=>a.reduce((s,x)=>s+need(x,"sum member"),0);
 const med=a=>{check(a.length,"Empty median");a=a.map(x=>need(x,"median member")).sort((a,b)=>a-b);return (a[Math.floor((a.length-1)/2)]+a[Math.floor(a.length/2)])/2};
 const shift=(m,k)=>{const [y,mo]=m.split("-").map(Number);return new Date(Date.UTC(y,mo-1+k,1)).toISOString().slice(0,7)};
 const near=(a,b,t=.01)=>Math.abs(a-b)<=t;
 const d=Object.fromEntries(Object.entries(files).filter(([k])=>!k.startsWith("detail:")).map(([k,v])=>[k,parse(v)]));
 const n=(k,m,f)=>val(d[k]?.[m],f), R=m=>n("rev",m,"primary_net_brl_inferred")/1e6,E=m=>n("exp",m,"primary_cash_brl")/1e6;
 const last=cfg.last_published_month,targets=cfg.target_months,asMonth=cfg.as_of.slice(0,7);
 check(/^\d{4}-\d{2}-\d{2}$/.test(cfg.as_of)&&cfg.siga_extracted<=cfg.as_of&&cfg.siga_updated<=cfg.siga_extracted,"Invalid dates");
 check(targets.length&&targets.every((m,i)=>m===shift(last,i+1)&&m<=asMonth),"Targets must be consecutive after last published month");
 check(cfg.allow_inferred_unit_and_unverified_closure===true,"Explicit acknowledgement required");
 const hist=Object.keys(d.rtn).filter(m=>m<=last).sort();check(hist.at(-1)===last,"RTN last month missing");
 const h3=hist.slice(-3),h12=hist.slice(-12);
 const common=hist.filter(m=>m>="2019-01"&&Number.isFinite(R(m))&&Number.isFinite(E(m))&&Number.isFinite(n("paid",m,"primary_expenditure_paid_brl_mn"))).slice(-12);
 check(granularByMonth||common.length>=4,"Need four matched prior months");
 function bridges(ms){return {revenue:med(ms.map(m=>n("rtn",m,"gross_revenue_brl_mn")-R(m))),paid:med(ms.map(m=>n("paid",m,"primary_expenditure_paid_brl_mn")+n("paid",m,"revenue_sharing_paid_brl_mn")-E(m))),cash:med(ms.map(m=>n("paid",m,"revenue_sharing_effective_minus_paid_brl_mn")+n("paid",m,"primary_expenditure_effective_minus_paid_brl_mn")))}}
 const bridge=common.length>=4?bridges(common):null;
 const keys=["rfb_administered_revenue_brl_mn","tax_incentives_signed_brl_mn","rgps_net_collection_brl_mn","non_rfb_revenue_brl_mn","rgps_benefits_brl_mn","personnel_brl_mn","other_mandatory_expenditure_brl_mn","executive_expenditure_subject_to_programming_brl_mn","revenue_sharing_brl_mn"];
 function seasonal(m,end,k){let components={};for(const f of keys){const src=f===keys[8]?"rtn":"comp",ly=need(n(src,shift(m,-12),f),f+" lag12");let growth=hist.filter(t=>t<=end).slice(-k).map(t=>n(src,t,f)/n(src,shift(t,-12),f)).filter(v=>Number.isFinite(v)&&v>0);components[f]=k&&growth.length?ly*med(growth):ly}const revenue=sum(keys.slice(0,4).map(f=>components[f])),expenditure=sum(keys.slice(4,8).map(f=>components[f])),sharing=components[keys[8]];return {components,revenue,sharing,expenditure,primary:revenue-sharing-expenditure}}
 const metrics=e=>({n:e.length,rmse:Math.sqrt(sum(e.map(x=>x*x))/e.length),mae:sum(e.map(Math.abs))/e.length,bias:sum(e)/e.length});
 const backtest=Object.fromEntries([0,3,6].map(k=>[k,metrics(hist.slice(-24).map(m=>seasonal(m,shift(m,-2),k).primary-n("rtn",m,"primary_balance_above_line_brl_mn")))]));
 const bridgeBacktest=common.length>=4?metrics(common.slice(3).map((m,i)=>{const b=bridges(common.slice(0,i+3));return R(m)-E(m)+b.revenue-b.paid-b.cash-n("rtn",m,"primary_balance_above_line_brl_mn")})):null;
 function detailed(m,raw){const rows=Object.values(parse(raw)),control=cfg.detail_controls?.[m];check(rows.length&&control?.financial_source&&control?.extra_siafi_source,"Detail independent controls and sources required");let rev=0,broad=0,fin=0,rr=0,tt=0,gg=0,aa=0,extraCount=0;
  for(const a of rows){check(a.month===m&&a.id&&a.source&&a.rule&&a.status==="mapped","Invalid/unmapped detail row");let o=need(val(a,"observed_brl_mn"),a.id),rem=need(val(a,"remaining_brl_mn"),a.id),adj=need(val(a,"adjustment_brl_mn"),a.id),v=o+rem+adj;check(m>=asMonth||rem===0,"Closed month remainder must be zero");
   if(a.control==="revenue"){check(a.bucket==="revenue","Revenue bucket");rev+=o;rr+=v}
   else if(a.control==="broad_primary"||a.control==="financial_reclass"){check(["sharing","expenditure"].includes(a.bucket),"Expense bucket");if(a.control==="broad_primary")broad+=o;else fin+=o;if(a.bucket==="sharing")tt+=v;else gg+=v}
   else if(a.control==="extra_siafi"){check(a.bucket==="net_adjustment"&&o===0,"Extra-SIAFI is signed adjustment");aa+=v;extraCount++}
   else throw Error("Invalid control "+a.control)
  }
  check(near(rev,R(m))&&near(broad,E(m))&&near(fin,need(control.financial_reclass_brl_mn,"financial control"))&&extraCount&&near(aa,need(control.extra_siafi_net_brl_mn,"extra SIAFI control")),"Detail reconciliation failure");
  return {mode:"classified_input_provisional",revenue:rr,sharing:tt,expenditure:gg,net_adjustment:aa,primary:rr-tt-gg+aa,financial_reclass:fin,rows:rows.length}
 }
 const gcgap=med(h12.map(t=>n("bcb",t,"gc_primary_balance_brl_million")-n("rtn",t,"primary_balance_above_line_brl_mn")));
 const other=t=>n("bcb",t,"spc_primary_balance_brl_million")-n("bcb",t,"gc_primary_balance_brl_million");
 const otherChange=med(h3.map(t=>other(t)-other(shift(t,-12))));
 const gi=med(h3.map(t=>n("bcb",t,"gc_interest_brl_million"))),si=med(h3.map(t=>n("bcb",t,"spc_interest_brl_million")));
 const fxhist=hist.filter(t=>t>="2011-01"&&["spc_net_debt_brl_million","usd_brl_buy_eop"].every(f=>Number.isFinite(n("debt",t,f))&&Number.isFinite(n("debt",shift(t,-1),f))));
 const x=fxhist.map(t=>Math.log(n("debt",t,"usd_brl_buy_eop")/n("debt",shift(t,-1),"usd_brl_buy_eop"))),y=fxhist.map(t=>100*(n("debt",t,"spc_net_debt_brl_million")-n("debt",shift(t,-1),"spc_net_debt_brl_million")+n("bcb",t,"spc_nominal_balance_brl_million"))/n("bcb",t,"gdp_12m_brl_million"));
 const xm=sum(x)/x.length,ym=sum(y)/y.length,b=sum(x.map((v,i)=>(v-xm)*(y[i]-ym)))/sum(x.map(v=>(v-xm)**2)),a=ym-b*xm;
 const results={},monthRows=[];
 for(const m of targets){const partial=m>=asMonth,r=need(R(m),"revenue "+m),e=need(E(m),"expense "+m);
  check(d.rev[m].data_update_date===(cfg.siga_updated_by_month?.[m]??cfg.siga_updated),"Update date mismatch");
  check(near(n("rev",m,"primary_gross_brl_inferred")+n("rev",m,"primary_deduction_signed_brl_inferred"),n("rev",m,"primary_net_brl_inferred"),1),"Revenue identity");
  check(near(n("exp",m,"primary_paid_exercise_brl")+n("exp",m,"primary_rap_paid_brl"),n("exp",m,"primary_cash_brl"),1),"Payment identity");
  const seasons=Object.fromEntries([0,3,6].map(k=>[k,seasonal(m,last,k)]));let f;
  if(granularByMonth){
   const g=granularByMonth[m];check(g?.status==="granular_provisional"&&g.month===m&&g.as_of===cfg.as_of&&g.mode===(partial?"partial":"closed"),"Granular run absent, blocked or wrong vintage "+m);
   check(g.components?.length===39,"Granular v1 must have 39 components");
   const ids=new Set();for(const row of g.components){check(row.rubric_id&&!ids.has(row.rubric_id)&&["R","T","G"].includes(row.block),"Invalid granular component");ids.add(row.rubric_id)}
   const control=g.raw_controls;check(near(control?.R_PRIMARY,r)&&near(control?.E_PRIMARY,e)&&near(control?.R_FINANCIAL,n("rev",m,"financial_net_brl_inferred")/1e6)&&near(control?.E_FINANCIAL,n("exp",m,"financial_cash_brl")/1e6),"Granular and aggregate independent controls mismatch "+m);
   const s=b=>sum(g.components.filter(x=>x.block===b).map(x=>x.forecast_brl_mn));
   check(near(s("R"),g.revenue)&&near(s("T")+g.cash_bridge.sharing_brl_mn,g.sharing)&&near(s("G")+g.cash_bridge.expenditure_brl_mn,g.expenditure)&&near(g.revenue-g.sharing-g.expenditure,g.primary),"Granular identities "+m);
   f={mode:"granular_siga_provisional",revenue:g.revenue,sharing:g.sharing,expenditure:g.expenditure,net_adjustment:0,primary:g.primary,sharing_paid:g.sharing_paid,expense_paid:g.expense_paid,cash_bridge:g.cash_bridge,taxonomy_version:g.taxonomy_version,unvalidated_rubrics:g.unvalidated_rubrics};
  }else if(files["detail:"+m])f=detailed(m,files["detail:"+m]);
  else if(!partial){const revenue=r+bridge.revenue,total=e+bridge.paid+bridge.cash;f={mode:"aggregate_siga_reconciliation",revenue,sharing:null,expenditure:null,expense_plus_sharing:total,primary:revenue-total,net_adjustment:0}}
  else{const prev=Object.keys(d.rev).filter(t=>t<m&&t<asMonth&&Number.isFinite(R(t))&&Number.isFinite(E(t))&&Number.isFinite(E(shift(t,-12)))&&Number.isFinite(n("rtn",shift(t,-12),"gross_revenue_brl_mn"))).sort().slice(-3);check(prev.length===3,"Missing three earlier comparable SIGA months");
   const growthR=med(prev.map(t=>(R(t)+bridge.revenue)/n("rtn",shift(t,-12),"gross_revenue_brl_mn"))),growthE=med(prev.map(t=>E(t)/E(shift(t,-12))));
   const revenue=need(n("rtn",shift(m,-12),"gross_revenue_brl_mn"),"lag12 revenue")*growthR,broad=need(E(shift(m,-12)),"lag12 expense")*growthE,total=broad+bridge.paid+bridge.cash;
   f={mode:"siga_informed_seasonal_not_intramonth",revenue,sharing:null,expenditure:null,expense_plus_sharing:total,primary:revenue-total,net_adjustment:0,projected_broad_siga:broad,growthR,growthE,growth_months:prev,diagnostic_implied_unobserved_revenue:revenue-bridge.revenue-r,diagnostic_implied_unobserved_broad_expense:broad-e};
  }
  if(f.expense_plus_sharing===undefined)f.expense_plus_sharing=f.sharing+f.expenditure;
  const obs={revenue_before_sharing:r,broad_primary_paid:e,raw_difference:r-e,partial,coverage:d.rev[m].coverage,expense_coverage:d.exp[m].coverage};
  const otherForecast=need(other(shift(m,-12)),"other sectors lag12")+otherChange,gcPrimary=f.primary+gcgap,spcPrimary=gcPrimary+otherForecast;
  const gdpgrowth=()=>med(Object.keys(d.bcb).filter(t=>t<m&&Number.isFinite(n("bcb",t,"gdp_monthly_brl_million"))&&Number.isFinite(n("bcb",shift(t,-12),"gdp_monthly_brl_million"))).sort().slice(-3).map(t=>n("bcb",t,"gdp_monthly_brl_million")/n("bcb",shift(t,-12),"gdp_monthly_brl_million")));
  const monthlyGDP=Number.isFinite(n("bcb",m,"gdp_monthly_brl_million"))?n("bcb",m,"gdp_monthly_brl_million"):need(n("bcb",shift(m,-12),"gdp_monthly_brl_million"),"GDP lag12")*gdpgrowth();
  const prev=shift(m,-1),prevGDP=results[prev]?.bcb.gdp12??need(n("bcb",prev,"gdp_12m_brl_million"),"previous GDP12");
  const gdp12=Number.isFinite(n("bcb",m,"gdp_12m_brl_million"))?n("bcb",m,"gdp_12m_brl_million"):prevGDP+monthlyGDP-need(n("bcb",shift(m,-12),"gdp_monthly_brl_million"),"GDP roll off");
  const bcb={gc_primary:gcPrimary,spc_primary:spcPrimary,gc_interest:gi,spc_interest:si,gc_nominal:gcPrimary-gi,spc_nominal:spcPrimary-si,gdp12,monthlyGDP,gc_gap:gcgap,other_primary:otherForecast,gdp_projected:!Number.isFinite(n("bcb",m,"gdp_12m_brl_million"))};
  for(const key of ["gc_primary","spc_primary","gc_nominal","spc_nominal"]){let vals=[bcb[key]],field=key+"_balance_brl_million";for(let j=1;j<=11;j++){let t=shift(m,-j);vals.push(results[t]?.bcb[key]??need(n("bcb",t,field),field+" "+t))}bcb[key+"_12m_pct"]=100*sum(vals)/gdp12}
  const prevZero=results[prev]?.bcb.debt_zero_brl_mn??need(n("debt",prev,"spc_net_debt_brl_million"),"debt stock");
  bcb.debt_zero_brl_mn=prevZero-bcb.spc_nominal;bcb.debt_zero_pct=100*bcb.debt_zero_brl_mn/gdp12;
  const fx=n("debt",m,"usd_brl_buy_eop"),priorFx=n("debt",prev,"usd_brl_buy_eop"),prevFxStock=results[prev]?results[prev].bcb.debt_fx_brl_mn:prevZero;
  bcb.fx_observed=Number.isFinite(fx)?fx:null;bcb.debt_fx_brl_mn=Number.isFinite(fx)&&Number.isFinite(priorFx)&&prevFxStock!==null?prevFxStock-bcb.spc_nominal+gdp12*(a+b*Math.log(fx/priorFx))/100:null;bcb.debt_fx_pct=bcb.debt_fx_brl_mn===null?null:100*bcb.debt_fx_brl_mn/gdp12;
  check(near(bcb.spc_nominal,bcb.spc_primary-bcb.spc_interest)&&near(f.primary,f.revenue-f.expense_plus_sharing+f.net_adjustment),"Fiscal identities");
  results[m]={observation:obs,forecast:f,seasonal_rtn_comparisons:seasons,bcb};
  monthRows.push({month:m,mode:f.mode,revenue_brl_mn:f.revenue,expense_plus_sharing_brl_mn:f.expense_plus_sharing,primary_rtn_brl_mn:f.primary,gc_primary_12m_pct:bcb.gc_primary_12m_pct,spc_primary_12m_pct:bcb.spc_primary_12m_pct,spc_nominal_12m_pct:bcb.spc_nominal_12m_pct,spc_debt_zero_pct:bcb.debt_zero_pct,spc_debt_fx_pct:bcb.debt_fx_pct});
 }
 return {status:"exploratory_not_certified",config:cfg,bridge_months:common,bridge,bridge_backtest:bridgeBacktest,seasonal_backtest_2month_lag:backtest,fx_fit:{n:x.length,intercept:a,slope:b},results,monthRows};
}

const root=fileURLToPath(new URL('../',import.meta.url));
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 const args=process.argv.slice(2); const flag=k=>args[args.indexOf(k)+1];
 if(!args.includes('--config')||!args.includes('--out'))throw Error('Usage: node scripts/run_monthly.mjs --config CONFIG --out NEW_DIRECTORY');
 const config=JSON.parse(fs.readFileSync(flag('--config'),'utf8')),out=path.resolve(flag('--out')); if(fs.existsSync(out))throw Error('Refusing to overwrite vintage');
 const files={},hashes={}; for(const [k,p] of Object.entries(config.paths)){files[k]=fs.readFileSync(path.resolve(root,p),'utf8');hashes[k]=crypto.createHash('sha256').update(files[k]).digest('hex')}
 for(const [m,p] of Object.entries(config.detail_paths||{})){const k='detail:'+m;files[k]=fs.readFileSync(path.resolve(root,p),'utf8');hashes[k]=crypto.createHash('sha256').update(files[k]).digest('hex')}
 const result=calculate(files,config); result.input_sha256=hashes; fs.mkdirSync(out,{recursive:true});
 fs.writeFileSync(path.join(out,'summary.json'),JSON.stringify(result,null,2)+'\n');
 const keys=Object.keys(result.monthRows[0]);fs.writeFileSync(path.join(out,'forecast.csv'),[keys.join(','),...result.monthRows.map(r=>keys.map(k=>r[k]??'').join(','))].join('\n')+'\n');
 console.log(JSON.stringify(result.monthRows,null,2));
}
