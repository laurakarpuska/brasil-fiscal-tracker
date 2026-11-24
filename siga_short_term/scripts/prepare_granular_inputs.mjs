// Declarative CSV adapter; no automatic guessing of headers, locale or fiscal classification.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
export function parseCSV(text,delimiter=","){
 if(![",",";","\t"].includes(delimiter))throw Error("Unsupported CSV delimiter");text=text.replace(/^\uFEFF/,"");
 let records=[],record=[],cell="",quoted=false,closed=false,atStart=true;
 const finishCell=()=>{record.push(cell);cell="";atStart=true;closed=false};
 const finishRow=()=>{finishCell();if(record.some(v=>v!==""))records.push(record);record=[]};
 for(let i=0;i<text.length;i++){const ch=text[i];if(quoted){if(ch==='"'&&text[i+1]==='"'){cell+='"';i++}else if(ch==='"'){quoted=false;closed=true}else cell+=ch;continue}
  if(closed&&ch!==delimiter&&ch!=="\r"&&ch!=="\n")throw Error("Unexpected characters after CSV quote");
  if(ch==='"'){if(!atStart)throw Error("Unexpected CSV quote");quoted=true;atStart=false}
  else if(ch===delimiter)finishCell();
  else if(ch==="\n"||ch==="\r"){if(ch==="\r"&&text[i+1]==="\n")i++;finishRow()}
  else{cell+=ch;atStart=false}
 }
 if(quoted)throw Error("Unterminated CSV quote");if(record.length||cell||closed)finishRow();if(!records.length)throw Error("CSV empty");
 const header=records.shift();if(header.some(v=>!v)||new Set(header).size!==header.length)throw Error("Empty or duplicate headers");
 return records.map((r,i)=>{if(r.length!==header.length)throw Error("CSV width mismatch record "+(i+2));return {row_number:i+2,fields:Object.fromEntries(header.map((h,j)=>[h,r[j]]))}})
}
function transformValue(v,op){
 if(typeof v!=="string"||!v.trim())throw Error("Missing source field");
 v=v.trim();
 if(op==="text"||op===undefined)return v;
 if(op==="code"){let a=v.split(/\s+-\s+/)[0];if(!/^[A-Za-z0-9_.-]+$/.test(a))throw Error("Cannot extract code "+v);return a}
 if(op==="month"){let y,m;if(/^\d{4}[-/]\d{2}$/.test(v))[y,m]=v.split(/[-/]/);else if(/^\d{2}\/\d{4}$/.test(v))[m,y]=v.split("/");else throw Error("Unknown month format "+v);if(+m<1||+m>12)throw Error("Invalid civil month "+v);return y+"-"+m}
 if(op==="year"){if(!/^\d{4}$/.test(v))throw Error("Invalid year");return v}
 if(op==="brl_en"||op==="brl_pt"||op==="brl_plain"){let re=op==="brl_pt"?/^-?(?:\d+|\d{1,3}(?:\.\d{3})+)(?:,\d{1,2})?$/:op==="brl_en"?/^-?(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d{1,2})?$/:/^-?\d+(?:\.\d{1,2})?$/;
  if(!re.test(v))throw Error("Invalid monetary string "+v+" "+op);
  let clean=op==="brl_pt"?v.replaceAll(".","").replace(",","."):op==="brl_en"?v.replaceAll(",",""):v;const [whole,dec=""]=clean.split(".");return whole+"."+dec.padEnd(2,"0")
 }
 if(op==="mn_number"){if(!/^-?\d+(?:\.\d+)?$/.test(v)||!Number.isFinite(+v))throw Error("Invalid R$ million value");return +v}
 throw Error("Unsupported transformation "+op)
}
export function normalizeExport(csvText,recipe){
 const data=parseCSV(csvText,recipe.delimiter??",");if(!recipe.source_id||!recipe.id||!["rows","crosswalk_records","history"].includes(recipe.target))throw Error("Invalid recipe identifiers");if(!recipe.fields||!Object.keys(recipe.fields).length)throw Error("Field map missing");
 const result=[];let skipped=0;
 for(const r of data){const fields=r.fields;
  if((recipe.filters||[]).some(f=>{if(!Object.hasOwn(fields,f.column))throw Error("Filter header missing "+f.column);return !f.values.includes(fields[f.column])})){skipped++;continue}
  const o={};for(const [k,f] of Object.entries(recipe.fields)){if(Object.hasOwn(f,"literal")){if(Object.hasOwn(f,"column"))throw Error("Choose literal or column");o[k]=f.literal;continue}
   if(!Object.hasOwn(fields,f.column))throw Error("Missing exact header "+f.column);o[k]=transformValue(fields[f.column],f.op)}
  if(recipe.target==="rows"){o.raw_id=recipe.source_id+":"+recipe.id+":"+r.row_number;o.source_id=recipe.source_id}
  if(recipe.target==="crosswalk_records"){o.evidence_source=recipe.source_id;o.evidence_locator=recipe.source_id+":record "+r.row_number}
  result.push(o)
 }
 if(!result.length)throw Error("No rows after filters: "+recipe.id);
 return {id:recipe.id,source_id:recipe.source_id,target:recipe.target,input_rows:data.length,filtered_rows:skipped,output_rows:result.length,rows:result}
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 const [recipePath,outPath]=process.argv.slice(2);if(!recipePath||!outPath)throw Error('Usage: node prepare_granular_inputs.mjs RECIPE.json NEW_DIRECTORY');
 const out=path.resolve(outPath);if(fs.existsSync(out))throw Error('Refusing overwrite');const read=p=>fs.readFileSync(p),hash=x=>crypto.createHash('sha256').update(x).digest('hex'),load=p=>JSON.parse(read(p).toString('utf8'));
 const recipe=load(recipePath),templatePath=path.resolve(path.dirname(recipePath),recipe.bundle_template),bundle=load(templatePath),diagnostics=[],records=[],ids=new Set();
 if(!bundle.sources||!recipe.exports?.length)throw Error('No sources or exports');
 if(bundle.rows?.length||bundle.history?.length)throw Error('Bundle template rows/history must be empty; use recipe for normalized exports');bundle.rows=[];bundle.history=[];
 for(const ex of recipe.exports){if(ids.has(ex.id))throw Error('Duplicate recipe id');ids.add(ex.id);const s=bundle.sources[ex.source_id];if(!s)throw Error('Source not declared '+ex.source_id);const bytes=read(path.resolve(path.dirname(templatePath),s.local_path));if(hash(bytes)!==s.sha256)throw Error('Source hash mismatch '+ex.source_id);
 const result=normalizeExport(new TextDecoder(ex.encoding??'utf-8',{fatal:true}).decode(bytes),ex),{rows,...diag}=result;diagnostics.push(diag);if(ex.target==='crosswalk_records')records.push(...rows);else bundle[ex.target].push(...rows)}
 if(!bundle.rows.length||!records.length)throw Error('Both raw rows and evidence records required');
 for(const s of Object.values(bundle.sources))s.local_path=path.relative(out,path.resolve(path.dirname(templatePath),s.local_path));
 fs.mkdirSync(out,{recursive:true});for(const [file,obj] of [['bundle.json',bundle],['crosswalk_records.json',records],['import_diagnostics.json',{recipe_sha256:hash(read(recipePath)),template_sha256:hash(read(templatePath)),exports:diagnostics}]])fs.writeFileSync(path.join(out,file),JSON.stringify(obj,null,2)+'\n',{flag:'wx'});
 console.log('Normalized inputs written — inspect diagnostics, source semantics and mappings before forecast.');
}
