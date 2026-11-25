import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import assert from 'node:assert/strict';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
const parse=x=>{const [hd,...lines]=x.trim().split(/\r?\n/);const keys=hd.split(',');return lines.map(l=>{const v=l.split(',');assert.equal(v.length,keys.length);return Object.fromEntries(v.map((s,i)=>[keys[i],i===0?s:s===''?null:Number(s)]))})};
const rtn=parse(read('siga_short_term/data/rtn/2026-09/rtn_monthly.csv'));
const bcb=parse(read('siga_short_term/data/bcb/bcb_monthly.csv'));
const monthIndex=m=>{assert.match(m,/^\d{4}-(0[1-9]|1[0-2])$/);const [y,n]=m.split('-').map(Number);return y*12+n};
assert.equal(new Set(bcb.map(x=>x.month)).size,bcb.length);
const bm=new Map(bcb.map(x=>[x.month,x]));
const sum=(s,k)=>s.reduce((a,x)=>{assert.ok(Number.isFinite(x[k]),'Missing '+k+' '+x.month);return a+x[k]},0);
for(let i=0;i<rtn.length;i++){const x=rtn[i];if(i)assert.equal(monthIndex(x.month)-monthIndex(rtn[i-1].month),1);for(const k of ['gross_revenue_brl_mn','revenue_sharing_brl_mn','net_revenue_brl_mn','primary_expenditure_brl_mn','primary_balance_above_line_brl_mn'])assert.ok(Number.isFinite(x[k]));assert.ok(Math.abs(x.gross_revenue_brl_mn-x.revenue_sharing_brl_mn-x.net_revenue_brl_mn)<1e-6);assert.ok(Math.abs(x.net_revenue_brl_mn-x.primary_expenditure_brl_mn-x.primary_balance_above_line_brl_mn)<1e-6)}
const rows=[], byMonth=new Map();
for(let i=11;i<rtn.length;i++){const s=rtn.slice(i-11,i+1),m=rtn[i].month,g=bm.get(m)?.gdp_12m_brl_million;assert.ok(Number.isFinite(g)&&g>0,'Missing GDP '+m);const rev=100*sum(s,'net_revenue_brl_mn')/g,exp=100*sum(s,'primary_expenditure_brl_mn')/g,pb=100*sum(s,'primary_balance_above_line_brl_mn')/g;assert.ok(Math.abs(rev-exp-pb)<1e-8);const prev=byMonth.get(monthIndex(m)-12),ri=prev?prev.rev-rev:null,ei=prev?exp-prev.exp:null,imp=prev?prev.pb-pb:null;if(prev)assert.ok(Math.abs(ri+ei-imp)<1e-8);const row={m,rev,exp,pb,ri,ei,imp};rows.push(row);byMonth.set(monthIndex(m),row)}
const fmt=x=>x===null?'':x.toFixed(8);
const header='month,net_revenue_12m_pct_gdp,primary_expenditure_12m_pct_gdp,primary_balance_12m_pct_gdp,revenue_contribution_yoy_pp,expenditure_contribution_yoy_pp,headline_impulse_yoy_pp';
const csv=header+'\n'+rows.map(x=>[x.m,...[x.rev,x.exp,x.pb,x.ri,x.ei,x.imp].map(fmt)].join(',')).join('\n')+'\n';
if(process.argv[2])fs.writeFileSync(process.argv[2],csv,{flag:'wx'});else process.stdout.write(csv);
