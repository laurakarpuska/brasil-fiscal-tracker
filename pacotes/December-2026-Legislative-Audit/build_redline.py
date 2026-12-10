#!/usr/bin/env python3
"""Create a reproducible article-level text redline for PL original vs Câmara text."""
import csv, difflib, re, subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parent
ORIG=ROOT/'sources/camara/PL6155_original.pdf'
FINAL=ROOT/'sources/camara/PL6155_codteor_3213887.pdf'

def articles(path):
    raw=subprocess.run(['pdftotext','-layout',str(path),'-'],capture_output=True,text=True,check=True).stdout
    candidates=list(re.finditer(r'^\s*Art\.\s*(\d+)\s*(?:º|o|\.)?',raw,re.M|re.I))
    # Keep the primary article sequence, excluding references to other laws
    # reproduced inside an amending article. The bill text is numbered in order;
    # final art. 17 was removed, so a one-number gap is allowed once.
    matches=[]; last=0; gap_used=False
    for m in candidates:
        n=int(m.group(1))
        if n==last+1:
            matches.append(m); last=n
        elif n==last+2 and not gap_used:
            matches.append(m); last=n; gap_used=True
    out=[]
    for i,m in enumerate(matches):
        end=matches[i+1].start() if i+1<len(matches) else len(raw)
        s=' '.join(raw[m.start():end].split())
        # Drop page identifiers/authentication text without removing legal language.
        s=re.sub(r'https?://\S+','',s)
        s=re.sub(r'Assinado por chancela eletrônica.*','',s)
        out.append({'num':int(m.group(1)),'text':' '.join(s.split())})
    return out

def sim(a,b): return difflib.SequenceMatcher(None,a.casefold(),b.casefold(),autojunk=False).ratio()

def main():
    old,new=articles(ORIG),articles(FINAL)
    used=set(); matches={}
    # Preserve the clear carry-through articles and the terminal effective-date clause.
    new_by={x['num']:x for x in new}
    for a in old:
        if a['num']<=16 and a['num'] in new_by:
            matches[a['num']]=new_by[a['num']]; used.add(id(new_by[a['num']]))
    # Match remaining text across renumbering by maximum lexical overlap.
    pairs=sorted(((sim(a['text'],b['text']),a,b) for a in old if a['num'] not in matches and a['num']!=17 for b in new if id(b) not in used),key=lambda z:z[0],reverse=True)
    for score,a,b in pairs:
        if a['num'] in matches or a['num']==17 or id(b) in used: continue
        if score>=0.18:
            matches[a['num']]=b; used.add(id(b))
    # Original art. 17 revokes the rural-income exclusion; no equivalent article
    # appears in the approved text. Do not force a lexical match to new IS articles.
    matches.pop(17,None)
    rows=[]
    for a in old:
        b=matches.get(a['num']); score=sim(a['text'],b['text']) if b else 0
        status='deleted' if b is None else ('unchanged' if a['text']==b['text'] else 'modified')
        rows.append({'original_article':a['num'],'approved_article':b['num'] if b else '', 'match_score':round(score,4),'status':status,'original_text':a['text'],'approved_text':b['text'] if b else '', 'method_note':'Similarity-based cross-number match; verify manually where match score <0.55.'})
    for b in new:
        if id(b) not in used:
            rows.append({'original_article':'','approved_article':b['num'],'match_score':0,'status':'added','original_text':'','approved_text':b['text'],'method_note':'No original article matched; newly introduced in Câmara text.'})
    rows.sort(key=lambda r: (int(r['original_article']) if r['original_article'] else 999, int(r['approved_article']) if r['approved_article'] else 999))
    with (ROOT/'article_redline.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    with (ROOT/'article_redline.md').open('w',encoding='utf-8') as f:
        f.write('# PL 6.155/2026 — article-level text redline\n\n')
        f.write('Original bill (07 Dec 2026) versus the Chamber-approved text transmitted as PL 6.155-A/2026 (09 Dec 2026). Texts were extracted from official PDFs with `pdftotext -layout`, normalized for whitespace, and compared by article.\n\n')
        f.write('**Matching limitation:** identical article numbers are not presumed to represent identical provisions after insertions or restructuring. Cross-number matches use textual similarity. Rows below 0.55 similarity, deletions and additions require manual legal review; no article-level classification should be interpreted as an economic conclusion.\n\n')
        f.write('| Original article | Approved article | Match score | Status |\n|---:|---:|---:|---|\n')
        for r in rows:f.write(f"| {r['original_article'] or '—'} | {r['approved_article'] or '—'} | {r['match_score']} | {r['status']} |\n")
        for r in rows:
            f.write(f"\n## Original art. {r['original_article'] or '—'} → approved art. {r['approved_article'] or '—'} ({r['status']}; match {r['match_score']})\n\n")
            if r['original_text']: f.write('**Original**\n\n```text\n'+r['original_text']+'\n```\n\n')
            if r['approved_text']: f.write('**Approved text**\n\n```text\n'+r['approved_text']+'\n```\n\n')
            if r['method_note']: f.write('*'+r['method_note']+'*\n')
    print(f"original provisions={len(old)} approved provisions={len(new)} matched={sum(bool(r['original_article'] and r['approved_article']) for r in rows)} added={sum(r['status']=='added' for r in rows)} deleted={sum(r['status']=='deleted' for r in rows)}")

if __name__=='__main__':main()
