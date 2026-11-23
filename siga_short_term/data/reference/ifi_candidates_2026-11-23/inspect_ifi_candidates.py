#!/usr/bin/env python3
"""Confere os XLSX originais da IFI e extrai metadados sem modificá-los.

Os binários devem ser fornecidos em --input-dir. Este script não baixa arquivos,
não normaliza fluxos do Siga e não produz dados para a regressão.
"""
import argparse
from datetime import date, datetime
import hashlib
import json
from pathlib import Path

import openpyxl


def period(value):
    if isinstance(value, (date, datetime)):
        return value.date().isoformat() if isinstance(value, datetime) else value.isoformat()
    return value


def structural_coverage(workbook):
    coverage = []
    for sheet in workbook:
        rows = list(sheet.iter_rows(values_only=True))
        observations = [row for row in rows[4:] if row[0] is not None]
        coverage.append({
            'sheet': sheet.title,
            'count': len(observations),
            'first_period': period(observations[0][0]),
            'last_period': period(observations[-1][0]),
            'columns': list(rows[3][:5]),
        })
    return coverage


def inspect_asset(asset, input_dir):
    result = {'file': asset['file'], 'status': 'missing'}
    source = input_dir / asset['file']
    if not source.is_file():
        return result
    payload = source.read_bytes()
    result.update(bytes=len(payload), sha256=hashlib.sha256(payload).hexdigest())
    if result['sha256'] != asset['sha256'] or result['bytes'] != asset['bytes']:
        result['status'] = 'different_vintage_or_modified_file'
        return result
    workbook = openpyxl.load_workbook(source, read_only=True, data_only=True)
    try:
        result['sheets'] = workbook.sheetnames
        result['sheets_match_manifest'] = workbook.sheetnames == asset['sheets']
        if asset['file'] == 'ifi_resultado_fiscal_estrutural.xlsx':
            result['coverage'] = structural_coverage(workbook)
            result['coverage_matches_manifest'] = result['coverage'] == asset['coverage']
        if asset['file'] == 'ifi_filtros_orcamentarios.xlsx':
            sheet = workbook['Filtros']
            result['version_cell'] = sheet['A1'].value
            note = sheet['A130'].value or ''
            result['historical_measure_names_confirmed'] = {
                key: value in note
                for key, value in asset['historical_measure_names'].items()
            }
        checks = [result['sheets_match_manifest']]
        if 'coverage_matches_manifest' in result:
            checks.append(result['coverage_matches_manifest'])
        checks.extend(result.get('historical_measure_names_confirmed', {}).values())
        result['status'] = 'verified' if all(checks) else 'content_mismatch'
    finally:
        workbook.close()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input-dir', type=Path, required=True,
                        help='Diretório com os quatro XLSX nomeados no manifesto.')
    parser.add_argument('--manifest', type=Path,
                        default=Path(__file__).with_name('manifest.json'))
    parser.add_argument('--output', type=Path,
                        help='JSON opcional; por padrão, imprime a inspeção na saída padrão.')
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    results = [inspect_asset(asset, args.input_dir) for asset in manifest['assets']]
    report = {
        'reference_vintage': manifest['consulted_on'],
        'all_verified': all(item['status'] == 'verified' for item in results),
        'eligible_monthly_siga_extensions_from_manual_review': 0,
        'assets': results,
    }
    text = json.dumps(report, ensure_ascii=False, indent=2) + '\n'
    if args.output:
        args.output.write_text(text)
    else:
        print(text, end='')
    return 0 if report['all_verified'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
