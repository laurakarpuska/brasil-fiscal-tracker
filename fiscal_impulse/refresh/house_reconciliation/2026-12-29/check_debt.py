"""Validate the fixed December 2026 debt vintage and tie financing to the fiscal run."""
from __future__ import annotations

import copy
import hashlib
import json
import math
import re
from pathlib import Path


def verify(data, house_primary, treasury_primary=8, snapshots=None):
    """Raise ValueError on a broken source tie, bad perimeter or wrong financing sign.

    Inputs are the decoded debt.json, the two model primary balances (R$bn)
    and, optionally, a directory containing the Treasury and IFI snapshots.
    """
    def check(name, a, b):
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            ok = math.isclose(a, b, rel_tol=0, abs_tol=1e-7)
        else:
            ok = a == b
        if not ok:
            raise ValueError(f'{name}: found {a!r}, expected {b!r}')

    o = data['other']
    d = data['debt']
    f = data['financing']
    m = data['maturities']
    check('Treasury years', [r['year'] for r in d], list(range(2025, 2037)))
    check('Treasury source series, RPF Tables 24, 26, 28, 32',
          hashlib.sha256(json.dumps(d, sort_keys=True, separators=(',',':')).encode()).hexdigest(),
          '8a2171b45e78f346dc0cd3db6554b9d1c77381ceb6e0b06b702b916e28e37620')
    check('Treasury debt maximum', max((r['reference'], r['year']) for r in d), (92.1, 2031))
    check('Treasury initial maximum', max((r['initial'], r['year']) for r in d), (96.6, 2033))
    check('2036 initial and reference', (d[-1]['initial'], d[-1]['reference']), (96., 88.))
    check('2030 discretionary, RPF Table 22', o['discretionary']['2030'], 1.5)
    check('IPI transfer, RPF Table 21, IFI Table 11', (o['ipi_stn'],o['ipi_house']), (34,31.5))
    check('2030 remaining effort', o['measures'][-1]-o['identified'][-1], 1.19)
    for r in d[1:]:
        check('First year of stabilization', r['central_primary'] >= r['required'], r['year'] >= 2032)
    check('Stabilization requirement, change 2032 vs 2027', d[7]['required']-d[2]['required'], -3.3)
    check('Central-government primary, change 2032 vs 2027', d[7]['central_primary']-d[2]['central_primary'], 1.3)
    check('Consolidated stabilization illustration, % of GDP',
          round(o['debt_ratio'] * (o['real_cost']-o['real_growth'])/(100+o['real_growth']),1), 4.0)
    if snapshots is not None:
        folder = Path(snapshots)
        for name in ('rpf.pdf','ifi.pdf'):
            check(name, hashlib.sha256((folder/name).read_bytes()).hexdigest(), data['source_sha256'][name])
        txt = (folder/'rpf.txt').read_text(encoding='utf-8')
        for n, key, label in [(24,'central_primary','PRIMÁRIO GOV. CENTRAL'),
                            (26,'reference','Dívida Bruta do Governo Geral'),
                            (28,'initial','Dívida Bruta do Governo Geral'),
                            (32,'required','Primário GC')]:
            section = txt.rsplit(f'Tabela {n} –',1)[-1]
            line = next(s for s in section.splitlines() if s.lstrip().startswith(label))
            vals = [float(s.replace(',','.')) for s in re.findall(r'-?\d+,\d+',line)]
            check(f'RPF Table {n}', [r[key] for r in d if r[key] is not None], vals)
    check('Plan maturity months', [x['month'] for x in m], 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())
    check('PAF Figure 2, monthly payments', [x['amount'] for x in m],
          [162.,31.6,615.3,186.6,169.4,1.1,153.8,32.7,567.2,125.1,28.6,1.1])
    market = o['domestic_due_bn'] + o['external_due_bn']
    check('PAF market perimeter', o['market_due_bn'], market)
    check('Published total less rounded bars', market-sum(x['amount'] for x in m), 0.1)
    check('LFT share of market payments', round(100*o['floating_due_bn']/market,1), 56.7)
    check('March + September share of all payments', round(100*(m[2]['amount']+m[8]['amount'])/market,1),57.)
    cash_need = market+o['bcb_due_bn']+o['guarantees_bn']+o['other_budget_spending_bn']-o['budget_resources_bn']
    check('PAF Figure 1',cash_need,2171.2)
    check('Primary balances before exclusions', [round(x['primary'],7) for x in f],
          [18.6,40.6,round(treasury_primary,7),-29.7,round(house_primary,7)])
    check('Approved before exclusions',o['approved_rev']-o['approved_spending']+o['approved_adj'],f[1]['primary'])
    check('Revenue comparison',o['approved_rev']-o['ifi_rev'],o['ifi_gap'])
    check('IFI revenue only',o['ifi_rev']-o['approved_spending']+o['approved_adj'],o['ifi_at_approved'])
    for row in f:
        check(row['scenario'],row['needs'],cash_need+f[0]['primary']-row['primary'])
    check('Extra needs vs autógrafo', f[-1]['needs']-f[1]['needs'],40.6-house_primary)
    change = 10*(sum(o['stock27'])*sum(o['float27'])/4-o['stock26']*o['float26'])
    check('Increase in floating stock, R$bn', change, o['floating_change_bn'])
    check('PAF Table 2, both midpoint assumptions',change,411.4033)
    return dict(stn_first_decline=2032, annual_less_rounded_bars_bn=0.1,
                incremental_needs_vs_approved_bn=round(f[-1]['needs']-f[1]['needs'],6),
                nominal_floating_exposure_increase_bn=round(change,6))


def verify_negative(data, house_primary, treasury_primary=8):
    """Check a clean baseline first so a broken starting case cannot give a false pass."""
    verify(data, house_primary, treasury_primary)
    blocked = []
    for section, row, key, bad in [
            ('maturities',9,'amount',0), ('debt',7,'initial',91.5),
            ('debt',4,'required',2.45), ('other','discretionary','2030',1.1),
            ('financing',2,'primary',9), ('financing',4,'needs',2149.2),
            ('other',None,'ipi_house',34), ('other',None,'stock26',9.896)]:
        faulty = copy.deepcopy(data)
        target = faulty[section] if row is None else faulty[section][row]
        target[key] = bad
        label = f'{section}.{row}.{key}' if row is not None else f'{section}.{key}'
        try:
            verify(faulty, house_primary, treasury_primary)
        except ValueError:
            blocked.append(label)
        else:
            raise ValueError(f'Undetected corruption: {label}')
    return blocked


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('data',type=Path,nargs='?',default=Path(__file__).with_name('debt.json'))
    p.add_argument('--snapshots',type=Path)
    p.add_argument('--house-primary',type=float,default=-72.667)
    p.add_argument('--negative',action='store_true')
    a = p.parse_args()
    data = json.loads(a.data.read_text(encoding='utf-8'))
    results = verify(data,a.house_primary,snapshots=a.snapshots)
    if a.negative:
        results['rejected_mutations'] = verify_negative(data,a.house_primary)
    print(json.dumps(results))
