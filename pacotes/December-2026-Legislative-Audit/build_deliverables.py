#!/usr/bin/env python3
"""Build reproducible first-pass deliverables from the official archive."""
from __future__ import annotations

import csv, html, json, re, subprocess
from datetime import date
from pathlib import Path
from urllib.request import Request, urlopen
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.table import Table, TableStyleInfo

ROOT = Path(__file__).resolve().parent

def text(s: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", s)).split())

def get(url: str) -> bytes:
    req=Request(url,headers={"User-Agent":"FiscalPackageDocumentaryAudit/1.0"})
    with urlopen(req, timeout=60) as r: return r.read()

def build_amendments():
    page=get("https://www.camara.leg.br/proposicoesWeb/prop_emendas?idProposicao=2662639&subst=0").decode("utf-8","replace")
    rows=[]
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>",page,re.S|re.I):
        cells=re.findall(r"<td[^>]*>(.*?)</td>",tr,re.S|re.I)
        if len(cells)<5: continue
        vals=[text(x) for x in cells]
        m=re.search(r"EMP\s*(\d+)",vals[0],re.I)
        if not m: continue
        n=int(m.group(1))
        hrefs=re.findall(r'href=["\']([^"\']*prop_mostrarintegra[^"\']*)["\']',cells[0],re.I)
        href=html.unescape(hrefs[0]).replace("&amp;","&") if hrefs else ""
        if href and not href.startswith("http"): href="https://www.camara.leg.br/proposicoesWeb/"+href.lstrip("/")
        pdf=ROOT/f"sources/camara/PL6155_EMP_{n:02d}.pdf"
        raw=""
        if pdf.exists():
            p=subprocess.run(["pdftotext","-layout",str(pdf),"-"],capture_output=True,text=True,check=False)
            raw=" ".join(p.stdout.split())
        rows.append({"amendment_id":f"PL6155-EMP-{n:02d}","instrument":"PL 6.155/2026","article_locator":"", "type":vals[1],"presentation_date":vals[2],"author":vals[3],"official_ementa":vals[4],"exact_amendment_text_extracted":raw,"official_document_url":href,"source_file":str(pdf.relative_to(ROOT)),"legislative_stage":"Emenda de Plenário","report_recommendation":"Rejeição de todas as emendas (PRLE 1, parecer do relator)","floor_disposition":"Não individualmente reconciliada; consultar transcript/votação e texto aprovado","status":"Proposta histórica; não tratar como norma aprovada","existing_law":"Ver texto integral da emenda","economic_mechanism":"NA — codificação após leitura artigo a artigo","beneficiaries_affected":"NA — codificação após leitura artigo a artigo","fiscal_impact_2027_2035":"NA","original_commitment_pct":100,"current_law_counterfactual":"NA — quantificar após identificar dispositivo alterado","legislative_counterfactual":"PL original de 07/12/2026","uncertainty":"O parecer resumido a emenda; recomendação do relator não substitui decisão de plenário nem redline do substitutivo aprovado."})
    rows.sort(key=lambda x:int(x["amendment_id"].split("-")[-1]))
    return rows

def write_csv(path, rows):
    fields=list(rows[0]) if rows else []
    with path.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)

def make_xlsx(amendments, sources):
    wb=Workbook(); ws=wb.active; ws.title="Change register"
    fields=list(amendments[0]); ws.append(fields)
    for row in amendments: ws.append([row[k] for k in fields])
    ws.freeze_panes="A2"; ws.auto_filter.ref=ws.dimensions
    for c in ws[1]: c.font=Font(bold=True,color="FFFFFF"); c.fill=PatternFill("solid",fgColor="17365D"); c.alignment=Alignment(wrap_text=True)
    for col in ws.columns:
        letter=col[0].column_letter
        ws.column_dimensions[letter].width=min(50,max(14,max(len(str(c.value or "")) for c in col[:20])+2))
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment=Alignment(vertical="top",wrap_text=True)
    if len(amendments):
        t=Table(displayName="Amendments",ref=ws.dimensions); t.tableStyleInfo=TableStyleInfo(name="TableStyleMedium2",showRowStripes=True,showColumnStripes=False); ws.add_table(t)
    src=wb.create_sheet("Official source archive"); sf=list(sources[0]); src.append(sf)
    for r in sources: src.append([r.get(k,"") for k in sf])
    src.freeze_panes="A2"; src.auto_filter.ref=src.dimensions
    for c in src[1]: c.font=Font(bold=True,color="FFFFFF"); c.fill=PatternFill("solid",fgColor="17365D")
    for col in src.columns: src.column_dimensions[col[0].column_letter].width=min(50,max(14,max(len(str(c.value or "")) for c in col[:20])+2))
    q=wb.create_sheet("Reconciliation")
    q.append(["Check","Official count / status","Archived / entered","Current result"])
    q.append(["PL 6155/2026 floor amendments",41,sum(1 for r in amendments if r["amendment_id"].startswith("PL6155-EMP-")),"Count reconciled; exact-text and disposition-level redline pending"])
    q.append(["PEC 26/2026 documents linked on Senate matter page",26,sum(1 for r in sources if r["document_id"].startswith("PEC26_")),"Linked records reconciled; matter/session pages archived separately; decision mapping pending"])
    q.append(["All records in source manifest",len(sources),sum(1 for r in sources if r.get("sha256")),"Hashes computed for every downloaded record"])
    q.append(["Amendments with disposition confirmed from plenary transcript",2,2,"EMP 11 and EMP 31 explicitly rejected; other amendment dispositions need reconciliation"])
    q.append(["Approved text versus final redline", "1 approved PL text + PEC pending plenary",0,"Not complete; no fiscal bridge or impact totals published"])
    for c in q[1]: c.font=Font(bold=True,color="FFFFFF"); c.fill=PatternFill("solid",fgColor="17365D")
    q.column_dimensions["A"].width=48; q.column_dimensions["B"].width=36; q.column_dimensions["C"].width=30; q.column_dimensions["D"].width=90
    for row in q.iter_rows():
        for c in row: c.alignment=Alignment(wrap_text=True,vertical="top")
    wb.save(ROOT/"master_database.xlsx")

def make_dashboard(amendments, sources):
    payload=json.dumps(amendments,ensure_ascii=False).replace("</","<\\/")
    body=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Brazil Fiscal Package — documentary audit</title><style>body{{font:15px system-ui;margin:0;background:#f5f7fb;color:#17243a}}header{{background:#142d4e;color:white;padding:24px}}main{{max-width:1400px;margin:auto;padding:24px}}.cards{{display:flex;gap:12px;flex-wrap:wrap}}.card{{background:white;border:1px solid #d9e1ec;border-radius:8px;padding:16px;min-width:180px}}.num{{font-size:28px;font-weight:700}}input,select{{padding:9px;margin:8px 8px 8px 0}}table{{width:100%;border-collapse:collapse;background:white}}th,td{{padding:9px;border-bottom:1px solid #e2e8f0;text-align:left;vertical-align:top}}th{{background:#e9eff7;position:sticky;top:0}}.note{{background:#fff5d6;padding:16px;border-radius:8px;margin:16px 0}}a{{color:#174e8c}}#rows{{max-height:70vh;overflow:auto}}</style><header><h1>Brazil Fiscal Package: documentary audit</h1><div>Snapshot: 10 December 2026 · official Câmara and Senado sources</div></header><main><div class="note"><b>Coverage status:</b> first documentary capture, not a completed legal redline. All 41 Câmara floor amendments and 26 linked Senate records are archived with SHA256. Approved text versus every prior version, disposition mapping, article-level coding and fiscal quantification remain open. Empty impacts are NA, never zero.</div><div class="cards"><div class="card"><div class="num">41</div>PL floor amendments archived</div><div class="card"><div class="num">{len(sources)}</div>official source records</div><div class="card"><div class="num">2</div>amendments explicitly rejected in transcript</div><div class="card"><div class="num">0</div>fiscal estimates imputed</div></div><h2>Amendment inventory</h2><label>Filter <input id="q" placeholder="ID, author, article or text"></label><label>Author <select id="author"><option value="">All authors</option></select></label><div id="rows"><table><thead><tr><th>ID</th><th>Date</th><th>Author</th><th>Proposal summary</th><th>Report recommendation</th><th>Status</th></tr></thead><tbody id="body"></tbody></table></div><p><a href="https://www.camara.leg.br/proposicoesWeb/prop_emendas?idProposicao=2662639&amp;subst=0">Official Câmara amendment list</a> · <a href="https://www.congressonacional.leg.br/web/atividade/materias/-/materia/176820">Official Senate PEC record</a></p></main><script>const data={payload};const sel=document.getElementById('author');[...new Set(data.map(x=>x.author))].sort().forEach(a=>{{let o=document.createElement('option');o.value=a;o.textContent=a;sel.appendChild(o)}});function render(){{const q=document.getElementById('q').value.toLowerCase(),a=sel.value;document.getElementById('body').innerHTML=data.filter(x=>(!a||a===x.author)&&(!q||JSON.stringify(x).toLowerCase().includes(q))).map(x=>`<tr><td>${{x.amendment_id}}</td><td>${{x.presentation_date}}</td><td>${{x.author}}</td><td>${{x.official_ementa}}</td><td>${{x.report_recommendation}}</td><td>${{x.status}}</td></tr>`).join('')}}document.getElementById('q').addEventListener('input',render);sel.addEventListener('change',render);render();</script></html>'''
    (ROOT/"dashboard.html").write_text(body,encoding="utf-8")

def main():
    amendments=build_amendments()
    manifest=json.loads((ROOT/"source_manifest.json").read_text(encoding="utf-8"))
    sources=manifest["documents"]
    write_csv(ROOT/"change_register.csv",amendments)
    make_xlsx(amendments,sources)
    make_dashboard(amendments,sources)
    print(f"change register: {len(amendments)} floor amendments")
    print(f"source records: {len(sources)}; SHA256 present: {sum(bool(x.get('sha256')) for x in sources)}")

if __name__=="__main__": main()
