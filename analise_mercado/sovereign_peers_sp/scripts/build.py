"""Rebuild the pilot from transcribed S&P inputs; no external data are mixed in.
Usage: python scripts/build.py
Requires Python >=3.10. Report-date ratings, not current ratings.
"""
from __future__ import annotations
import csv
import json
from datetime import date
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACCESS_DATE = date(2026, 11, 17)
FAMILIES = ('AAA', 'AA', 'A', 'BBB', 'BB', 'B', 'CCC', 'CC', 'C', 'SD', 'D')

def load_and_validate() -> list[dict]:
    with (ROOT / 'data/raw/sp_2027_inputs.csv').open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    seen = set()
    for row in rows:
        key = (row['iso3'], row['year'])
        if key in seen:
            raise ValueError(f'Duplicate sovereign-year: {key}')
        seen.add(key)
        if row['year'] != '2027':
            raise ValueError('This pilot is restricted to the 2027 column.')
        publication = date.fromisoformat(row['report_date'])
        if publication > ACCESS_DATE:
            raise ValueError('Source dated after access cutoff.')
        rating = row['lt_fc_rating']
        family = rating.rstrip('+-')
        if family not in FAMILIES:
            raise ValueError(f'Unsupported rating: {rating}')
        for field in ('gross_debt_gdp_pct', 'revenue_gdp_pct', 'interest_revenue_pct'):
            if Decimal(row[field]) < 0:
                raise ValueError(f'Negative input: {row["country"]}, {field}')
        if Decimal(row['revenue_gdp_pct']) <= 0:
            raise ValueError('Revenue/GDP must be positive.')
        # Percentage inputs: divide product by 100.
        interest = Decimal(row['revenue_gdp_pct']) * Decimal(row['interest_revenue_pct']) / Decimal(100)
        row.update(interest_gdp_pct=str(interest.quantize(Decimal('0.0001'))),
                   rating_family=family, forecast_flag='forecast',
                   stale_2025_source=str(publication.year < 2026).lower(),
                   source_age_days=str((ACCESS_DATE-publication).days),
                   period_basis='2027 column as reported; fiscal years not calendar-harmonized',
                   verification='manual numeric transcription from indexed S&P source',
                   access_date=ACCESS_DATE.isoformat())
    if len(rows) != 9:
        raise ValueError('Pilot scope changed: update documentation and coverage count.')
    return rows

def build() -> list[dict]:
    rows = load_and_validate()
    dest = ROOT / 'data/processed/sovereign_fiscal_2027.csv'
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (ROOT / 'data/processed/validation.json').write_text(json.dumps({
        'access_date': ACCESS_DATE.isoformat(), 'countries': len(rows),
        'duplicates': 0, 'missing_required_inputs': 0,
        'source_dates': sorted({r['report_date'] for r in rows}),
        'stale_2025_sources': [r['country'] for r in rows if r['stale_2025_source']=='true'],
        'formula': 'interest_gdp_pct = interest_revenue_pct * revenue_gdp_pct / 100',
        'status': 'EXPLORATORY_MIXED_VINTAGE_NOT_PUBLICATION_READY',
        'checks': 'Numeric validation; not an independent verification of S&P projections.'
    }, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    return rows

if __name__ == '__main__':
    build()
    print('Validated 9 sovereigns; processed CSV and validation log written.')
