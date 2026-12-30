"""Canonical event evidence. Views never count aggregate memos as monthly adjustments."""
import csv, hashlib, math, re
from pathlib import Path
HERE=Path(__file__).resolve().parent
REGISTRY=HERE/'event_registry.csv'
LEGACY_FIELDS=['Month','Event','Nominal BRL mn','RTN row','Decision','Source','Reason']

def load(path=REGISTRY):
    with Path(path).open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
    ids=set()
    for r in rows:
        key=r['event_id']
        if not key or key in ids: raise ValueError(f'Duplicate or missing event ID: {key}')
        ids.add(key)
        if not re.fullmatch(r'\d{4}-(0[1-9]|1[0-2])',r['period']): raise ValueError(key)
        if not r['source'] or not r['reason']: raise ValueError(f'Missing provenance: {key}')
        if r['amount'] and not math.isfinite(float(r['amount'])): raise ValueError(key)
        if r['chartbook_treatment'] not in {'include','review','memo'}: raise ValueError(key)
        if r['chartbook_treatment']=='include':
            if (r['horizon']!='Month' or r['unit']!='BRL mn nominal' or r['rtn_row']!='145'
                or r['evidence_status']!='verified_amount' or not r['amount'] or float(r['amount'])<=0):
                raise ValueError(f'Invalid discretionary deduction: {key}')
        if r['chartbook_treatment']!='memo' and r['unit']!='BRL mn nominal':raise ValueError(key)
        if r['chartbook_treatment']=='memo' and not r['amount']:raise ValueError(key)
    return rows

def discretionary_view(path=REGISTRY):
    out=[]
    for r in load(path):
        if r['chartbook_treatment']=='memo':continue
        out.append(dict(zip(LEGACY_FIELDS,[r['period'],r['event'],r['amount'],r['rtn_row'],r['chartbook_treatment'].title(),r['source'],r['reason']])))
    return out

def memo_view(path=REGISTRY):
    return [[r['period'],r['horizon'],r['event'],r['amount'],r['source'],r['reason']] for r in load(path) if r['chartbook_treatment']=='memo']

def fingerprint(path=REGISTRY):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
