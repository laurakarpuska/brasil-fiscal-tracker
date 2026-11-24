// Node >=18. Strict granular orchestrator. No download or silent fallback.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {buildCrosswalk,granular} from './granular_engine.mjs';
import {calculate} from './run_monthly.mjs';
const root=fileURLToPath(new URL('../',import.meta.url));
const [configPath,outPath]=process.argv.slice(2);
if(!configPath||!outPath)throw Error('Usage: node siga_short_term/scripts/run_granular_monthly.mjs RUN_CONFIG.json NEW_OUTPUT_DIR');
const out=path.resolve(outPath);if(fs.existsSync(out))throw Error('Refusing to overwrite vintage');
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const read=p=>fs.readFileSync(p);
const load=p=>JSON.parse(read(p).toString('utf8'));
const project=p=>path.resolve(root,p);
const save=(name,obj)=>fs.writeFileSync(path.join(out,name),JSON.stringify(obj,null,2)+'\n',{flag:'wx'});
const csv=rows=>{const h=Object.keys(rows[0]);const q=v=>v===null||v===undefined?'':typeof v==='string'?'"'+v.replaceAll('"','""')+'"':String(v);return [h.map(q).join(','),...rows.map(r=>h.map(k=>q(r[k])).join(','))].join('\n')+'\n'};
fs.mkdirSync(out,{recursive:true});
try{
 const cfg=load(configPath),monthly=load(project(cfg.monthly_config)),tax=load(project(cfg.taxonomy)),manifest={config_sha256:hash(read(configPath)),monthly_config_sha256:hash(read(project(cfg.monthly_config))),taxonomy_sha256:hash(read(project(cfg.taxonomy))),code_sha256:Object.fromEntries(['run_granular_monthly.mjs','granular_engine.mjs','run_monthly.mjs'].map(f=>[f,hash(read(project('scripts/'+f)))])),aggregate_inputs:{},granular_inputs:{}};
 const files={};for(const [k,p] of Object.entries(monthly.paths)){files[k]=read(project(p)).toString('utf8');manifest.aggregate_inputs[k]={path:p,sha256:hash(read(project(p)))}}
 const results={};
 for(const m of monthly.target_months){
  const v=cfg.vintages?.[m];if(!v)throw Error('Missing granular bundle '+m);
  const bundlePath=project(v.bundle),recordsPath=project(v.crosswalk_records),bundle=load(bundlePath);
  if(bundle.month!==m||bundle.as_of!==monthly.as_of)throw Error('Bundle cutoff mismatch '+m);
  const release=cfg.release_calendar?.[m];
  if(!release?.source_id||!bundle.sources[release.source_id])throw Error('Calendar evidence required '+m);
  for(const name of ['rtn','bcb']){const d=release[name];if(d===null&&bundle.mode==='partial'&&release.reason)continue;if(typeof d!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(d)||d<=monthly.as_of)throw Error('Forecast must precede release date or be explicitly unknown partial: '+m+' '+name)}
  for(const [id,s] of Object.entries(bundle.sources)){const bytes=read(path.resolve(path.dirname(bundlePath),s.local_path));if(hash(bytes)!==s.sha256)throw Error('Source SHA mismatch '+m+' '+id)}
  const cw=buildCrosswalk(tax,load(recordsPath));save('crosswalk_'+m+'.json',cw);
  const g=granular(tax,cw,bundle);save('granular_'+m+'.json',g);
  manifest.granular_inputs[m]={bundle:v.bundle,bundle_sha256:hash(read(bundlePath)),records:v.crosswalk_records,records_sha256:hash(read(recordsPath)),raw_sources:bundle.sources,release_calendar:release};
  if(g.status!=='granular_provisional')throw Error('Granular run blocked: '+m+' '+g.status);
  results[m]=g;
 }
 const run=calculate(files,monthly,results);let benchmark=null,benchmark_error=null;try{benchmark=calculate(files,monthly)}catch(e){benchmark_error=String(e.message)}
 const comps=Object.entries(results).flatMap(([month,g])=>g.components.map(({bridge,...r})=>({month,...r,bridge_method:bridge.method,bridge_status:bridge.status,n_train:bridge.n_train,n_eval:bridge.n_eval})));
 const rows=run.monthRows.map(r=>{const b=benchmark?.monthRows.find(v=>v.month===r.month);return {...r,aggregate_benchmark_rtn_brl_mn:b?.primary_rtn_brl_mn??null,granular_minus_aggregate_brl_mn:b?r.primary_rtn_brl_mn-b.primary_rtn_brl_mn:null}});
 save('manifest.json',manifest);save('summary.json',{...run,aggregate_benchmark:benchmark?.monthRows??null,aggregate_benchmark_error:benchmark_error});fs.writeFileSync(path.join(out,'components.csv'),csv(comps),{flag:'wx'});fs.writeFileSync(path.join(out,'forecast.csv'),csv(rows),{flag:'wx'});
 console.log('Granular provisional output written; review coverage and residual validation before use.');
}catch(e){save('blocked.json',{status:'blocked',reason:String(e.message),note:'No new forecast published. Inspect inputs; do not substitute aggregate benchmark.'});console.error(e.message);process.exitCode=2}
