#!/usr/bin/env python3
"""Normalize a complete generic Siga EOF UI capture, preserving unknowns and signs.

This is a retrospective, broad budget-spending series, not an exact RTN series.
Currency is inferred and source month-closing status is unavailable.
"""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal, localcontext
import hashlib
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo

ZERO = Decimal('0.00')
MILLION = Decimal('1000000')
PRIMARY_CODES = {'1', '2', '3', '6', '7', '8', '9'}
SPHERES = {'F', 'S'}
SOURCE_COLUMNS = ['source_row', 'Ano/Mês (2009/12)', 'Esfera (Cod/Desc)',
                  'Resultado EOF (Cod/Desc)', 'Pago', 'RP Pago']
APPROVED_LABELS = {
    '0': {'0 - DESP. FINANCEIRA'},
    '1': {'1 - DESP. PRIM. OBRIGATÓRIA'},
    '2': {'2 - DESP. PRIM. DISCRICIONÁRIA'},
    '3': {'3 - DESP. PRIM. DISC. (PAC)'},
    '6': {'6 - DESP. PRIM. DISC. (EMENDAS INDIVIDUAIS)'},
    '7': {'7 - DESP. DISCRIC. DECOR. EMENDA DE BANCADA',
          '7 - DESPESA DISCRICIONARIA DECORRENTE DE EMENDA DE BANCADA'},
    '8': {'8 - DESP.DISC.DECORRENTE DE EMENDA SF,CD E COMISSAO MISTA CN'},
    '9': {'9 - DESP.DISC.DECORRENTE DE EMENDA DIR.GERAL PLOA,EXC.ORDEM TEC'},
}
AMOUNT_RE = re.compile(r'-?(?:\d{1,3}(?:,\d{3})*|\d+)\.\d{2}\Z')
PERIOD_RE = re.compile(r'(\d{4})/(00|0[1-9]|1[0-3])\Z')


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def amount(text):
    if not isinstance(text, str) or not AMOUNT_RE.fullmatch(text):
        raise ValueError(f'Invalid displayed monetary amount: {text!r}')
    return Decimal(text.replace(',', ''))


def classify(sphere, label):
    code = label.split(' - ', 1)[0]
    if sphere not in SPHERES:
        return 'unknown', 'outside_fs_sphere'
    if label not in APPROVED_LABELS.get(code, set()):
        return 'unknown', 'eof_unavailable_or_unrecognized'
    if code in PRIMARY_CODES:
        return 'primary', ''
    if code == '0':
        return 'financial', ''
    return 'unknown', 'eof_unavailable_or_unrecognized'


def decode_capture(capture):
    if capture['universe'] != 'LOA - Despesa Execução.unx' or capture['columns'] != SOURCE_COLUMNS:
        raise ValueError('Unexpected universe or source objects; review the parser')
    if capture['query_filters']:
        raise ValueError('This normalization requires the documented unfiltered query')
    source = capture['rows']
    expected = capture['query_reported_rows']
    if len(source) != expected or capture['captured_rows'] != expected:
        raise ValueError('Capture size differs from the query-reported row count')
    positions = [row[0] for row in source if len(row) == 6]
    if (len(positions) != expected or any(type(index) is not int for index in positions)
            or set(positions) != set(range(1, expected + 1))):
        raise ValueError('Source row numbers must cover 1..query_reported_rows exactly once')
    keys, rows = set(), []
    for index, period, sphere, label, paid_raw, rap_raw in source:
        match = PERIOD_RE.fullmatch(period) if isinstance(period, str) else None
        if not match or not isinstance(sphere, str) or not isinstance(label, str):
            raise ValueError(f'Invalid dimension at source row {index}')
        key = (period, sphere, label)
        if key in keys:
            raise ValueError(f'Duplicate period/sphere/EOF key at source row {index}')
        keys.add(key)
        year, month_number = int(match[1]), int(match[2])
        calendar = 1 <= month_number <= 12
        sphere_code = sphere.split(' - ', 1)[0]
        code = label.split(' - ', 1)[0]
        bucket, reason = classify(sphere_code, label)
        paid, rap = amount(paid_raw), amount(rap_raw)
        rows.append({
            'source_row': index, 'source_period': period, 'year': year,
            'month': period.replace('/', '-') if calendar else '',
            'period_kind': 'calendar_month' if calendar else 'fiscal_special',
            'sphere_raw': sphere, 'sphere_code': sphere_code,
            'eof_raw': label, 'eof_code': code,
            'classification': bucket, 'unknown_reason': reason,
            'paid_raw': paid_raw, 'rap_paid_raw': rap_raw,
            'paid_exercise_brl': paid, 'rap_paid_brl': rap, 'cash_brl': paid + rap,
            'absolute_amount_brl': abs(paid) + abs(rap),
        })
    return sorted(rows, key=lambda row: row['source_row'])


def summarize(rows):
    result = {}
    for bucket in ('primary', 'financial', 'unknown'):
        subset = [row for row in rows if row['classification'] == bucket]
        # A missing classification is not an observed zero expenditure.
        available = bool(subset) or bucket == 'unknown'
        for field in ('paid_exercise_brl', 'rap_paid_brl', 'cash_brl'):
            result[f'{bucket}_{field}'] = sum((row[field] for row in subset), ZERO) if available else None
        result[f'{bucket}_source_rows'] = len(subset)
    for field in ('paid_exercise_brl', 'rap_paid_brl', 'cash_brl'):
        result[f'total_{field}'] = sum((row[field] for row in rows), ZERO)
    result['fs_total_cash_brl'] = sum((row['cash_brl'] for row in rows if row['sphere_code'] in SPHERES), ZERO)
    result['outside_fs_cash_brl'] = sum((row['cash_brl'] for row in rows if row['sphere_code'] not in SPHERES), ZERO)
    result['unknown_absolute_amount_brl'] = sum((row['absolute_amount_brl'] for row in rows if row['classification'] == 'unknown'), ZERO)
    result['total_absolute_amount_brl'] = sum((row['absolute_amount_brl'] for row in rows), ZERO)
    result['unknown_share_of_abs_amount_pct'] = (
        (100 * result['unknown_absolute_amount_brl'] / result['total_absolute_amount_brl']).quantize(Decimal('0.000000000001'))
        if result['total_absolute_amount_brl'] else None)
    result['classification_available'] = 'true' if result['primary_source_rows'] else 'false'
    result['source_rows'] = len(rows)
    total = sum((result[f'{bucket}_cash_brl'] or ZERO for bucket in ('primary', 'financial', 'unknown')), ZERO)
    if total != result['total_cash_brl']:
        raise ValueError('Classification buckets do not reconcile to the captured total')
    return result


def group_rows(rows, keys):
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[key] for key in keys)].append(row)
    return groups


def monthly_table(rows, captured_at):
    capture_month = datetime.fromisoformat(captured_at.replace('Z', '+00:00')).astimezone(ZoneInfo('America/Sao_Paulo')).strftime('%Y-%m')
    result = []
    for (month,), source in sorted(group_rows([row for row in rows if row['month']], ['month']).items()):
        item = {'month': month, **summarize(source)}
        item['coverage'] = ('past_calendar_month_status_unavailable' if month < capture_month
                            else 'current_partial_month' if month == capture_month else 'future_month')
        item['unit'] = 'BRL_inferred'
        result.append(item)
    return result


def year_tables(rows):
    civil = [row for row in rows if row['month']]
    annual, perimeter = [], []
    for (year,), source in sorted(group_rows(civil, ['year']).items()):
        months = sorted({row['month'] for row in source})
        annual.append({'year': year, 'months_observed': len(months), 'first_month': months[0],
                       'last_month': months[-1], **summarize(source), 'unit': 'BRL_inferred'})
    for (year, sphere), source in sorted(group_rows(civil, ['year', 'sphere_code']).items()):
        perimeter.append({'year': year, 'sphere_code': sphere,
                          'months_observed': len({row['month'] for row in source}),
                          **summarize(source), 'unit': 'BRL_inferred'})
    return annual, perimeter


def compare_2010(monthly, old_path):
    with old_path.open(encoding='utf-8', newline='') as handle:
        old = {row['month']: row for row in csv.DictReader(handle)}
    results = []
    for row in monthly:
        if not row['month'].startswith('2010-'):
            continue
        baseline = old[row['month']]
        item = {'month': row['month']}
        mappings = [('primary', 'primary_broad'), ('financial', 'financial'), ('unknown', 'unclassified'), ('total', 'total')]
        for new, previous in mappings:
            new_value = row[f'{new}_cash_brl']
            old_value = Decimal(baseline[f'{previous}_cash_brl_inferred'])
            item[f'{new}_eof_cash_brl'] = new_value
            item[f'{new}_old_rp_siafi_cash_brl'] = old_value
            item[f'{new}_difference_brl'] = new_value - old_value
        item['unit'] = 'BRL_inferred'
        results.append(item)
    if len(results) != 12:
        raise ValueError('The independent 2010 comparison requires twelve common months')
    return results


def compare_rtn(monthly, rtn_path):
    with rtn_path.open(encoding='utf-8', newline='') as handle:
        source = list(csv.DictReader(handle))
    if len({row['month'] for row in source}) != len(source):
        raise ValueError('Duplicate month in the RTN reference')
    rtn = {row['month']: row for row in source}
    result = []
    for row in monthly:
        if row['primary_cash_brl'] is None or row['month'] not in rtn:
            continue
        reference = rtn[row['month']]
        primary = row['primary_cash_brl'] / MILLION
        expenditure = Decimal(reference['primary_expenditure_paid_brl_mn'])
        sharing = Decimal(reference['revenue_sharing_paid_brl_mn'])
        total = expenditure + sharing
        result.append({
            'month': row['month'], 'siga_primary_broad_brl_mn_inferred': primary,
            'rtn_primary_expenditure_paid_brl_mn': expenditure,
            'rtn_revenue_sharing_paid_brl_mn': sharing,
            'rtn_expenditure_plus_sharing_paid_brl_mn': total,
            'difference_vs_rtn_expenditure_brl_mn': primary - expenditure,
            'difference_vs_rtn_expenditure_plus_sharing_brl_mn': primary - total,
            'ratio_to_rtn_expenditure_plus_sharing': (primary / total).quantize(Decimal('0.000000000001')),
        })
    return result


def write_csv(path, rows):
    if not rows:
        raise ValueError(f'No records to write for {path.name}')
    with path.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows({key: format(value, 'f') if isinstance(value, Decimal) else value
                          for key, value in row.items()} for row in rows)


def missing_months(labels):
    numbers = sorted(int(month[:4]) * 12 + int(month[-2:]) - 1 for month in labels)
    observed = set(numbers)
    return [f'{number // 12:04}-{number % 12 + 1:02}'
            for number in range(numbers[0], numbers[-1] + 1) if number not in observed]


def decode_metadata(metadata):
    expected = ['source_row', 'Nome Universo', 'Data Atualização Dados', 'Fonte Dados',
                'Objetivo', 'Periodicidade Atualização']
    if (metadata.get('universe') != 'LOA - Despesa Execução.unx'
            or metadata.get('columns') != expected or metadata.get('query_filters') != []
            or len(metadata.get('rows', [])) != 1):
        raise ValueError('Unexpected universe metadata query')
    row = metadata['rows'][0]
    if len(row) != 6 or row[0] != 1 or row[1] != 'LOA - Despesa Execução':
        raise ValueError('Unexpected universe metadata row')
    return {
        'captured_at_utc': metadata['captured_at_utc'],
        'database_update_date': datetime.strptime(row[2], '%d/%m/%Y').date().isoformat(),
        'database_update_date_raw': row[2], 'source_system': row[3],
        'universe_objective_raw': row[4], 'update_frequency_raw': row[5],
        'month_close_certified': False,
        'coverage_discrepancy': 'The objective says desde 2002; the captured data include civil months from 2001. Both observations are retained.',
        'interpretation': 'Universe update metadata are separate from observation cutoffs and do not certify month closure or completeness.',
    }


def generate(capture_path, old_2010_path, rtn_path, out, metadata_path=None):
    capture = json.loads(capture_path.read_text(encoding='utf-8'))
    metadata_target = out / 'siga_expense_universe_metadata.json'
    if metadata_path is None and metadata_target.exists():
        metadata_path = metadata_target
    metadata = decode_metadata(json.loads(metadata_path.read_text(encoding='utf-8'))) if metadata_path else None
    with localcontext() as context:
        context.prec = 50
        rows = decode_capture(capture)
        monthly = monthly_table(rows, capture['captured_at_utc'])
        annual, perimeter = year_tables(rows)
        special = [row for row in rows if not row['month']]
        comparison = compare_2010(monthly, old_2010_path)
        rtn_comparison = compare_rtn(monthly, rtn_path)
        tables = {
            'rows.csv': rows, 'special_periods.csv': special, 'monthly.csv': monthly,
            'yearly_coverage.csv': annual, 'yearly_perimeter.csv': perimeter,
            'comparison_2010.csv': comparison, 'rtn_comparison.csv': rtn_comparison,
        }
        out.mkdir(parents=True, exist_ok=True)
        raw_target = out / 'siga_all_ui_capture.json'
        if raw_target.exists() and sha256(raw_target) != sha256(capture_path):
            raise ValueError('Existing raw capture has another hash; choose a new vintage directory')
        if capture_path.resolve() != raw_target.resolve():
            raw_target.write_bytes(capture_path.read_bytes())
        if metadata_path:
            if metadata_target.exists() and sha256(metadata_target) != sha256(metadata_path):
                raise ValueError('Existing universe metadata have another hash; choose a new vintage directory')
            if metadata_path.resolve() != metadata_target.resolve():
                metadata_target.write_bytes(metadata_path.read_bytes())
            metadata.update({'file': metadata_target.name, 'sha256': sha256(metadata_target),
                             'bytes': metadata_target.stat().st_size})
        for filename, records in tables.items():
            write_csv(out / filename, records)
        candidates = [row for row in monthly if row['classification_available'] == 'true'
                      and row['coverage'] == 'past_calendar_month_status_unavailable']
        classified = [row for row in monthly if row['classification_available'] == 'true']
        negative_rows = [row['source_row'] for row in rows
                         if row['paid_exercise_brl'] < 0 or row['rap_paid_brl'] < 0]
        diagnostics = {
            'raw_capture_sha256': sha256(raw_target),
            'source_rows_complete': True, 'source_rows': len(rows),
            'duplicate_dimension_keys': 0,
            'calendar_months': len(monthly), 'first_month': monthly[0]['month'], 'last_month': monthly[-1]['month'],
            'missing_calendar_months': missing_months([row['month'] for row in monthly]),
            'special_period_rows': len(special),
            'special_periods': dict(Counter(row['source_period'] for row in special)),
            'special_periods_all_zero': all(row['absolute_amount_brl'] == 0 for row in special),
            'negative_source_rows': negative_rows,
            'observed_eof_labels': dict(Counter(row['eof_raw'] for row in rows)),
            'observed_sphere_labels': dict(Counter(row['sphere_raw'] for row in rows)),
            'classification_unavailable_years': [row['year'] for row in annual if row['classification_available'] == 'false'],
            'max_unknown_absolute_share_classified_months_pct': max(row['unknown_share_of_abs_amount_pct'] for row in classified),
            'known_primary_candidate_span': {'first': candidates[0]['month'], 'last': candidates[-1]['month'],
                                              'rows': len(candidates), 'missing_months': missing_months([row['month'] for row in candidates])},
            'comparison_2010': {
                'total_cash_exact_each_month': all(row['total_difference_brl'] == 0 for row in comparison),
                'financial_cash_exact_each_month': all(row['financial_difference_brl'] == 0 for row in comparison),
                'annual_primary_difference_brl': sum((row['primary_difference_brl'] for row in comparison), ZERO),
                'annual_unknown_difference_brl': sum((row['unknown_difference_brl'] for row in comparison), ZERO),
                'primary_difference_months': [row['month'] for row in comparison if row['primary_difference_brl'] != 0],
            },
            'rtn_common_months': len(rtn_comparison),
            'checks': ['Exact row-number coverage', 'Unique period/sphere/EOF labels',
                       'Exact Decimal sums and signs', 'Classifier buckets reconcile to captured totals',
                       'Special fiscal periods remain separate', 'No pre-2010 primary zeros substituted for missing classification'],
        }
        manifest = {
            'source_type': 'direct_siga_public_ui_capture',
            'source_attribution': 'SIGA Brasil (Senado Federal | Consultoria de Orçamentos | Prodasen)',
            'source_url': capture['source_url'], 'universe': capture['universe'],
            'universe_folder': capture['universe_folder'], 'universe_revision': capture['universe_revision'],
            'query_objects': capture['columns'][1:], 'query_filters': capture['query_filters'],
            'query_reported_rows': capture['query_reported_rows'],
            'captured_at_utc': capture['captured_at_utc'], 'extraction_method': capture['extraction_method'],
            'native_export_acquired': False, 'raw_capture_file': raw_target.name,
            'raw_capture_sha256': sha256(raw_target), 'raw_capture_bytes': raw_target.stat().st_size,
            'data_file': 'monthly.csv', 'data_sha256': sha256(out / 'monthly.csv'),
            'unit': 'BRL_inferred',
            'unit_status': 'Displayed scale is consistent with the independent 2010 Siga capture and RTN; explicit object-unit metadata remains unconfirmed.',
            'numeric_precision': 'Two displayed decimals preserved; Decimal arithmetic; no float conversion.',
            'frequency': 'monthly', 'price_basis': 'nominal_current_inferred',
            'primary_eof_codes': sorted(PRIMARY_CODES), 'primary_spheres': sorted(SPHERES),
            'approved_eof_labels': {key: sorted(value) for key, value in APPROVED_LABELS.items()},
            'primary_definition': 'Pago + RP Pago, spheres F/S, approved primary EOF categories. Broad budget spending including unadjusted fiscal-account perimeter.',
            'rp_paid_definition': 'RP Pago is paid restos a pagar, distinct from Resultado EOF or the old RP SIAFI identifier.',
            'unknown_definition': 'Unavailable or unrecognized EOF labels and non-F/S sphere records remain separate. No allocation to primary or financial spending.',
            'missing_primary_policy': 'Primary monetary columns are blank when the query has no approved primary classification for that month, even if large unknown cash flows are present.',
            'coverage': {'month_close_status_object_present': False,
                         'past_month_label': 'past_calendar_month_status_unavailable',
                         'partial_months': [row['month'] for row in monthly if row['coverage'] == 'current_partial_month'],
                         'data_through': None},
            'universe_metadata': metadata,
            'estimation_candidate_span': diagnostics['known_primary_candidate_span'],
            'estimation_status': 'Exploratory retrospective candidate only; inferred currency and unconfirmed month close must remain explicit. Exclude partial current month and classification-unavailable history.',
            'classification_sources_file': 'classification_sources.json',
            'comparison_2010_source': {'file': 'data/siga_direct/2010/siga_monthly.csv', 'sha256': sha256(old_2010_path)},
            'rtn_source': {'file': 'data/rtn/2026-09/rtn_value_paid_monthly.csv', 'sha256': sha256(rtn_path),
                           'source_sheet': '1.5', 'basis': 'Valor Pago',
                           'url': 'https://thot-arquivos.tesouro.gov.br/publicacao-anexo/29566'},
            'limitations': [
                'EOF is a different query object from RP SIAFI; an exact source-field equivalence is not assumed.',
                'All 2001–2009 primary classifications are unavailable in this capture; those cash flows are not zero and are not imputed.',
                'Unknown values can offset across rows; coverage uses sums of absolute Paid and RP Paid amounts.',
                'Primary budget classifications do not reproduce exact RTN fiscal spending; transfers and accounting adjustments remain unreconciled.',
                'The data query lacks month-closing status; separately captured universe update metadata do not certify completeness or month closure. Elapsed calendar months are not relabeled closed.',
                'A complete UI row capture is not an original native export or a real-time vintage history.',
                'No Ipea or RTN splice is made. Earlier years could be re-queried with GND and additional classifications, with a separately justified fiscal mapping.',
            ],
            'outputs': [{'file': name, 'rows': len(records), 'sha256': sha256(out / name)} for name, records in tables.items()],
        }
        for filename, content in [('manifest.json', manifest), ('diagnostics.json', diagnostics)]:
            (out / filename).write_text(json.dumps(content, ensure_ascii=False, indent=2,
                                                   default=lambda value: format(value, 'f')) + '\n', encoding='utf-8')
        return diagnostics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', type=Path, required=True)
    parser.add_argument('--old-2010', type=Path, required=True)
    parser.add_argument('--rtn', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--metadata', type=Path, help='Optional original single-row universe metadata capture; existing sidecar is reused when omitted.')
    args = parser.parse_args()
    result = generate(args.capture, args.old_2010, args.rtn, args.out, args.metadata)
    print(json.dumps({'source_rows': result['source_rows'], 'calendar_months': result['calendar_months'],
                      'candidate_span': result['known_primary_candidate_span'],
                      'comparison_2010': result['comparison_2010']}, default=str))


if __name__ == '__main__':
    main()
