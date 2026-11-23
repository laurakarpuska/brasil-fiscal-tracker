#!/usr/bin/env python3
"""Validate the six-field Siga 2010 UI capture and aggregate its displayed amounts.

The input is a transcript of the UI data grid, not a native CSV/Excel export.
All monetary arithmetic uses Decimal. BRL remains an inferred unit unless
separate UI documentation confirms it. This script does not update regressions.
"""
import argparse
from collections import Counter
import csv
from decimal import Decimal, localcontext
import hashlib
import json
from pathlib import Path
import re

EXPECTED_COLUMNS = [
    'Ano/Mês (2009/12)', 'Status Fechamento Mês', 'Esfera (Cod/Desc)',
    'RP SIAFI (Cod/Desc)', 'Pago', 'RP Pago',
]
AMOUNT = re.compile(r'-?(?:\d{1,3}(?:,\d{3})*|\d+)\.\d{2}\Z')
PERIOD = re.compile(r'2010/(?:00|0[1-9]|1[0-2])\Z')
MONTHS = [f'2010-{month:02}' for month in range(1, 13)]
ZERO = Decimal('0.00')
MILLION = Decimal('1000000')


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_amount(value):
    if not isinstance(value, str) or not AMOUNT.fullmatch(value):
        raise ValueError(f'Unexpected UI amount format: {value!r}')
    return Decimal(value.replace(',', ''))


def numeric_text(value):
    return format(value, 'f') if isinstance(value, Decimal) else value


def write_csv(path, records):
    with path.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows({key: numeric_text(value) for key, value in row.items()}
                         for row in records)


def json_default(value):
    if isinstance(value, Decimal):
        return format(value, 'f')
    raise TypeError(type(value).__name__)


def decode_capture(capture):
    if capture.get('universe') != 'LOA2010 - Despesa Execução.unx':
        raise ValueError('This processor is specific to the observed LOA2010 UNX capture')
    if capture.get('columns') != EXPECTED_COLUMNS:
        raise ValueError('Unexpected source objects or order')
    raw_rows = capture.get('rows', [])
    if len(raw_rows) != 116 or capture.get('query_rows') != 116:
        raise ValueError('Expected all 116 rows reported by the source query')
    labels = capture['labels']
    keys, rows = set(), []
    for sequence, raw in enumerate(raw_rows, 1):
        if len(raw) != 6 or not isinstance(raw[0], str) or not PERIOD.fullmatch(raw[0]):
            raise ValueError(f'Invalid source row at sequence {sequence}')
        if any(type(index) is not int or not 0 <= index < len(labels) for index in raw[1:4]):
            raise ValueError(f'Invalid categorical index at sequence {sequence}')
        status, sphere, rp = (labels[index] for index in raw[1:4])
        key = (raw[0], status, sphere, rp)
        if key in keys:
            raise ValueError(f'Duplicate dimension key at sequence {sequence}')
        keys.add(key)
        sphere_code = sphere.split(' - ', 1)[0]
        rp_code = rp.split(' - ', 1)[0]
        fs = sphere_code in {'F', 'S'}
        bucket = ('primary_broad' if fs and rp_code in {'1', '2', '3'}
                  else 'financial' if fs and rp_code == '0' else 'unclassified')
        paid, rap_paid = read_amount(raw[4]), read_amount(raw[5])
        rows.append({
            'capture_sequence': sequence,
            'source_period': raw[0],
            'month': raw[0].replace('/', '-') if not raw[0].endswith('/00') else '',
            'month_status_raw': status,
            'sphere_raw': sphere,
            'sphere_code': sphere_code,
            'rp_siafi_raw': rp,
            'rp_siafi_code': rp_code,
            'classification': bucket,
            'paid_raw': raw[4],
            'rap_paid_raw': raw[5],
            'paid_brl_inferred': paid,
            'rap_paid_brl_inferred': rap_paid,
            'paid_plus_rap_brl_inferred': paid + rap_paid,
        })
    return rows


def aggregate_monthly(rows):
    monthly = []
    for month in MONTHS:
        source = [row for row in rows if row['month'] == month]
        combinations = {(row['sphere_code'], row['rp_siafi_code']) for row in source}
        expected = {(sphere, rp) for sphere in ('F', 'S') for rp in ('0', '1', '2', '3')}
        if not expected.issubset(combinations):
            raise ValueError(f'Missing classified sphere/RP combinations in {month}')
        statuses = sorted({row['month_status_raw'] for row in source})
        if len(statuses) != 1:
            raise ValueError(f'Multiple closure-status labels in {month}; inspect before aggregation')
        if sum(row['classification'] == 'primary_broad' for row in source) != 6:
            raise ValueError(f'Expected six primary sphere/RP rows in {month}')
        if sum(row['classification'] == 'financial' for row in source) != 2:
            raise ValueError(f'Expected two financial sphere/RP rows in {month}')
        result = {'month': month, 'month_status_raw': ' | '.join(statuses)}
        for bucket in ('primary_broad', 'financial', 'unclassified'):
            subset = [row for row in source if row['classification'] == bucket]
            result[f'{bucket}_paid_brl_inferred'] = sum((r['paid_brl_inferred'] for r in subset), ZERO)
            result[f'{bucket}_rap_paid_brl_inferred'] = sum((r['rap_paid_brl_inferred'] for r in subset), ZERO)
            result[f'{bucket}_cash_brl_inferred'] = (result[f'{bucket}_paid_brl_inferred']
                                                     + result[f'{bucket}_rap_paid_brl_inferred'])
            result[f'{bucket}_source_rows'] = len(subset)
        for measure in ('paid', 'rap_paid', 'cash'):
            result[f'total_{measure}_brl_inferred'] = sum(
                (result[f'{bucket}_{measure}_brl_inferred']
                 for bucket in ('primary_broad', 'financial', 'unclassified')), ZERO)
        direct = sum((row['paid_plus_rap_brl_inferred'] for row in source), ZERO)
        if direct != result['total_cash_brl_inferred']:
            raise ValueError(f'Aggregation identity failed in {month}')
        result['source_rows'] = len(source)
        monthly.append(result)
    return monthly


def compare_rtn(monthly, path):
    with path.open(encoding='utf-8', newline='') as handle:
        rows = list(csv.DictReader(handle))
    selected = [row for row in rows if row['month'] in MONTHS]
    if len(selected) != 12 or {row['month'] for row in selected} != set(MONTHS):
        raise ValueError('RTN comparison requires exactly one row for each 2010 month')
    rtn = {row['month']: row for row in selected}
    comparison = []
    for row in monthly:
        ref = rtn[row['month']]
        expenditure = Decimal(ref['primary_expenditure_paid_brl_mn'])
        sharing = Decimal(ref['revenue_sharing_paid_brl_mn'])
        broad = row['primary_broad_cash_brl_inferred'] / MILLION
        total = expenditure + sharing
        comparison.append({
            'month': row['month'],
            'siga_primary_broad_brl_mn_inferred': broad,
            'rtn_primary_expenditure_paid_brl_mn': expenditure,
            'rtn_revenue_sharing_paid_brl_mn': sharing,
            'rtn_expenditure_plus_sharing_paid_brl_mn': total,
            'gap_vs_rtn_expenditure_brl_mn_inferred': broad - expenditure,
            'gap_vs_rtn_expenditure_plus_sharing_brl_mn_inferred': broad - total,
            'ratio_vs_rtn_expenditure_plus_sharing': (broad / total).quantize(Decimal('0.000000000001')),
        })
    return comparison


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', required=True, type=Path)
    parser.add_argument('--rtn', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    capture = json.loads(args.capture.read_text(encoding='utf-8'))
    with localcontext() as context:
        context.prec = 50
        rows = decode_capture(capture)
        opening = [row for row in rows if row['source_period'] == '2010/00']
        if len(opening) != 10 or any(row['paid_brl_inferred'] or row['rap_paid_brl_inferred'] for row in opening):
            raise ValueError('Expected ten zero-valued 2010/00 rows; inspect the source before excluding this period')
        monthly = aggregate_monthly(rows)
        comparison = compare_rtn(monthly, args.rtn)
        args.out.mkdir(parents=True, exist_ok=True)
        files = {
            'siga_rows.csv': rows,
            'siga_monthly.csv': monthly,
            'siga_rtn_comparison.csv': comparison,
        }
        for filename, records in files.items():
            write_csv(args.out / filename, records)
        annual = {key: sum((row[key] for row in monthly), ZERO)
                  for key in monthly[0] if key.endswith('_brl_inferred')}
        annual_rtn = {key: sum((row[key] for row in comparison), ZERO)
                      for key in comparison[0] if 'brl_mn' in key}
        annual_rtn['ratio_siga_to_rtn_expenditure_plus_sharing'] = (
            annual_rtn['siga_primary_broad_brl_mn_inferred']
            / annual_rtn['rtn_expenditure_plus_sharing_paid_brl_mn']).quantize(Decimal('0.000000000001'))
        ratios = [row['ratio_vs_rtn_expenditure_plus_sharing'] for row in comparison]
        diagnostics = {
            'source_file': args.capture.name,
            'source_sha256': sha256(args.capture),
            'source_method': 'UI accessibility-grid transcription, no native exported file',
            'source_query_rows': capture['query_rows'],
            'captured_rows': len(rows),
            'unique_dimension_keys': len(rows),
            'monetary_parse': 'English-locale displayed strings, comma thousands and point decimal, exactly two decimals; Decimal arithmetic',
            'unit': 'BRL_inferred',
            'unit_status': 'Scale is consistent with RTN; explicit currency/scale metadata was not captured in the six objects.',
            'period_00': {'rows': len(opening), 'all_zero': True, 'preserved_in_rows_csv': True,
                          'included_in_monthly_flows': False},
            'monthly_row_count': len(monthly),
            'monthly_source_rows': sum(row['source_rows'] for row in monthly),
            'all_months_have_f_s_times_rp_0_1_2_3': True,
            'month_status_counts': dict(Counter(row['month_status_raw'] for row in rows)),
            'literal_null_status_months': [row['month'] for row in monthly if 'null' in row['month_status_raw']],
            'negative_amount_cells': sum(row[field] < 0 for row in rows for field in ('paid_brl_inferred', 'rap_paid_brl_inferred')),
            'broad_primary_definition': 'Pago + RP Pago for spheres F/S and RP SIAFI 1, 2, 3; no transfer or intrabudget exclusion.',
            'rp_paid_definition': 'RP Pago is paid restos a pagar, distinct from the RP SIAFI classification.',
            'annual_sums': annual,
            'rtn_reference': {'file': args.rtn.name, 'sha256': sha256(args.rtn),
                              'source_sheet': '1.5', 'basis': 'Valor Pago', 'unit': 'BRL_million'},
            'annual_rtn_comparison': annual_rtn,
            'monthly_ratio_to_rtn_expenditure_plus_sharing': {'min': min(ratios), 'max': max(ratios)},
            'interpretation': 'RTN expenditure and revenue-sharing totals are separate top-level items. Their sum is a broader comparator, not a certification of conceptual equivalence to Siga RP-filtered spending.',
            'limitations': [
                'Completeness matches the 116-row UI query and its categorical structure; no native-export cross-check exists.',
                'Amounts retain the two decimals displayed by the UI, not any additional underlying precision available only through a native export.',
                'The literal null status for December is preserved; December is not certified as closed or discarded.',
                'Non-informed RP and non-applicable spheres remain unclassified, separate from primary and financial totals.',
                'BRL is an inferred unit; source display numbers and their strings are preserved.',
                'No Ipea concatenation, RTN replacement, fiscal-balance derivation or regression update is performed.',
                'No same-universe annual total was captured for an independent annual reconciliation.',
            ],
            'outputs': [{'file': name, 'rows': len(records), 'sha256': sha256(args.out / name)}
                        for name, records in files.items()],
        }
        (args.out / 'diagnostics.json').write_text(
            json.dumps(diagnostics, ensure_ascii=False, indent=2, default=json_default) + '\n', encoding='utf-8')
        print(json.dumps({'captured_rows': len(rows), 'months': len(monthly),
                          'primary_broad_cash_brl_inferred': str(annual['primary_broad_cash_brl_inferred']),
                          'unclassified_cash_brl_inferred': str(annual['unclassified_cash_brl_inferred'])}))


if __name__ == '__main__':
    main()
