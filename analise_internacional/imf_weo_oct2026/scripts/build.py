"""Reproduce IMF WEO October 2026 debt figures from the checksum-verified workbook.
The original workbook is never modified; cached numeric values are read only.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, math, posixpath
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE_SHA256 = '2aa4f70a05931197b41ed7e0202dc56eee8d816858ac14521e4f8f5dbc38696c'
PANEL_SHA256 = 'd279b93e20c17653e50a4868a11abcd8cdc2751a4de4ec57dc30455e2270372d'
YEARS = list(range(2010, 2031))
NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
REL = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
OFFICIAL = 'https://data.imf.org/-/media/iData/External-Storage/Documents/0FA3DC49A04D446E9D69DBEB29979E1C/en/WEOOct2026all.xlsx'
MIRROR = 'https://raw.githubusercontent.com/hshuriye/IMF-World-Economic-Outlook-2026/main/WEOOct2026all.xlsx'

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def get_source(download=False):
    path = ROOT / 'data/raw/WEOOct2026all.xlsx'
    if not path.exists():
        if not download:
            raise FileNotFoundError(f'Place the original workbook at {path}')
        path.parent.mkdir(parents=True, exist_ok=True)
        errors = []
        for url in (OFFICIAL, MIRROR):
            try:
                with urlopen(Request(url, headers={'User-Agent': 'FiscalTracker/1.0'}), timeout=90) as response:
                    content = response.read()
                if hashlib.sha256(content).hexdigest() != SOURCE_SHA256:
                    raise ValueError('Downloaded bytes differ from user upload')
                path.write_bytes(content)
                break
            except Exception as error:
                errors.append(f'{url}: {type(error).__name__}: {error}')
        else:
            raise RuntimeError('No checksum-matched source retrieved: ' + ' | '.join(errors))
    if sha256(path) != SOURCE_SHA256:
        raise ValueError('Unexpected source checksum; do not silently change vintage')
    return path

def read_rows(z, path, strings):
    for _, elem in ET.iterparse(z.open(path), events=('end',)):
        if elem.tag != NS + 'row':
            continue
        cells = {}
        for cell in elem:
            letters = ''.join(c for c in cell.get('r', '') if c.isalpha())
            index = 0
            for letter in letters:
                index = index * 26 + ord(letter) - 64
            value = cell.find(NS + 'v')
            text = value.text if value is not None else None
            kind = cell.get('t')
            if kind == 's' and text is not None:
                result = strings[int(text)]
            elif kind == 'inlineStr':
                result = ''.join(cell.find(NS + 'is').itertext())
            elif text is None:
                result = None
            elif kind in ('str', 'e', 'b'):
                result = text
            else:
                try:
                    result = float(text)
                except ValueError:
                    result = text
            cells[index - 1] = result
        yield [cells.get(i) for i in range(max(cells, default=-1) + 1)]
        elem.clear()

def write_csv(path, headers, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(headers)
        writer.writerows(rows)

def build(download=False):
    import numpy as np
    raw = get_source(download)
    rows, metadata = [], []
    with ZipFile(raw) as z:
        strings = [''.join(n.itertext()) for n in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        rels = {n.get('Id'): posixpath.normpath('xl/' + n.get('Target')) for n in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
        sheets = {n.get('name'): rels[n.get(REL + 'id')] for n in ET.fromstring(z.read('xl/workbook.xml')).find(NS + 'sheets')}
        composition = list(read_rows(z, sheets['Country Group Composition'], strings))
        members = {r[3] for r in composition[1:] if r[0] == 'G200'}
        names = {r[3]: r[4] for r in composition[1:] if r[0] == 'G200'}
        source_rows = read_rows(z, sheets['Countries'], strings)
        header = next(source_rows)
        columns = {y: header.index(float(y)) for y in YEARS}
        actual_col = header.index('LATEST_ACTUAL_ANNUAL_DATA')
        notes_col = header.index('METHODOLOGY_NOTES')
        for r in source_rows:
            if len(r) <= 4 or r[4] != 'GGXWDG_NGDP' or r[2] not in members:
                continue
            for year in YEARS:
                index = columns[year]
                value = r[index] if index < len(r) else None
                if isinstance(value, (int, float)) and math.isfinite(value):
                    rows.append([r[2], r[3], year, float(value)])
            metadata.append([r[2], r[3], r[actual_col], r[notes_col] or ''])
    panel = ROOT / 'data/processed/em_debt_panel_2010_2030.csv'
    write_csv(panel, ['iso3', 'country', 'year', 'debt_gdp'], rows)
    if sha256(panel) != PANEL_SHA256:
        raise AssertionError('Rebuilt panel differs from CSV supplied in conversation')
    write_csv(ROOT / 'data/processed/country_metadata.csv', ['iso3', 'country', 'latest_actual_annual_data', 'methodology_notes'], metadata)
    write_csv(ROOT / 'data/processed/emde_membership.csv', ['iso3', 'country', 'group_code'], [[i, names[i], 'G200'] for i in sorted(members)])
    stats = []
    for year in YEARS:
        values = np.array([r[3] for r in rows if r[2] == year])
        br = next(r[3] for r in rows if r[0] == 'BRA' and r[2] == year)
        q1, med, q3 = np.quantile(values, [.25, .5, .75], method='linear')
        stats.append([year, len(values), float(q1), float(med), float(q3), br])
    write_csv(ROOT / 'data/processed/em_debt_summary_2010_2030.csv', ['year', 'n_countries', 'q25', 'median', 'q75', 'brazil'], stats)
    ranks = sorted((r for r in rows if r[2] == 2027), key=lambda r: r[3])
    write_csv(ROOT / 'data/processed/em_debt_distribution_2027.csv', ['iso3', 'country', 'year', 'debt_gdp'], ranks)
    br = next(r[3] for r in ranks if r[0] == 'BRA')
    check = {'source_sha256': SOURCE_SHA256, 'panel_sha256': sha256(panel), 'vintage': 'IMF WEO October 2026', 'indicator': 'GGXWDG_NGDP', 'group_code': 'G200', 'membership': len(members), 'panel_countries': len({r[0] for r in rows}), 'panel_rows': len(rows), 'countries_2027': len(ranks), 'brazil_2027': br, 'median_2027': next(r[3] for r in stats if r[0] == 2027), 'share_below_brazil_2027_pct': 100 * sum(r[3] < br for r in ranks) / len(ranks), 'missing_all_years': sorted(members - {r[0] for r in rows}), 'missing_2027': sorted(members - {r[0] for r in ranks}), 'weights': 'equal country weight; Brazil included', 'sample': 'unbalanced by availability', 'imputation': 'none', 'outlier_exclusion': 'none', 'rating_filter': 'none'}
    if (check['membership'], check['panel_countries'], check['countries_2027']) != (154, 151, 144):
        raise AssertionError('Sample counts differ from audited source')
    (ROOT / 'data/processed/validation.json').write_text(json.dumps(check, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    return stats, ranks, check

def plot(stats, ranks):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    dest = ROOT / 'figures'
    dest.mkdir(parents=True, exist_ok=True)
    years = [r[0] for r in stats]
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'svg.fonttype': 'none'})
    fig, ax = plt.subplots(figsize=(12, 6.5))
    ax.fill_between(years, [r[2] for r in stats], [r[4] for r in stats], alpha=.20, label='EM interquartile range')
    ax.plot(years, [r[3] for r in stats], linewidth=2, label='EM median')
    ax.plot(years, [r[5] for r in stats], linewidth=3, label='Brazil')
    ax.axvline(2025, linestyle=':', linewidth=1)
    ax.text(2025.2, 117, 'Estimate/forecast years*', fontsize=9)
    ax.set(title='Brazil versus emerging markets | IMF October 2026', xlabel='Year', ylabel='Gross general government debt (% GDP)', xlim=(2010, 2030), ylim=(0, 125))
    ax.set_xticks(range(2010, 2031, 2))
    ax.grid(alpha=.18)
    ax.legend(loc='upper left')
    fig.text(.12, .025, 'IMF WEO October 2026; fixed EMDE classification, equal country weights, available observations.\n*Illustrative separator; actual/estimate boundaries vary by country. See country_metadata.csv.', fontsize=8)
    fig.tight_layout(rect=(0, .065, 1, 1))
    for ext in ('png', 'svg'):
        fig.savefig(dest / f'brazil_vs_em_debt_2010_2030.{ext}', dpi=180)
    plt.close(fig)
    vals = [r[3] for r in ranks]
    br = next(r[3] for r in ranks if r[0] == 'BRA')
    med = float(np.median(vals))
    fig, ax = plt.subplots(figsize=(12, 6.5))
    ax.hist(vals, bins=np.arange(0, max(vals) + 20, 10), alpha=.6)
    ax.axvline(br, linewidth=3, label=f'Brazil: {br:.1f}%')
    ax.axvline(med, linestyle='--', linewidth=2, label=f'EM median: {med:.1f}%')
    ax.set(title='Where Brazil sits in the emerging-market distribution', xlabel='Gross general government debt (% GDP), 2027 forecast', ylabel='Number of EMDE economies')
    ax.grid(axis='y', alpha=.18)
    ax.legend(loc='upper right')
    fig.text(.12, .025, f'{len(vals)} EMDE economies with 2027 data. IMF WEO October 2026; equal country weights. No outliers excluded.', fontsize=8)
    fig.tight_layout(rect=(0, .055, 1, 1))
    for ext in ('png', 'svg'):
        fig.savefig(dest / f'em_debt_distribution_2027.{ext}', dpi=180)
    plt.close(fig)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--download-if-missing', action='store_true')
    parser.add_argument('--no-plot', action='store_true')
    args = parser.parse_args()
    stats, ranks, checked = build(args.download_if_missing)
    if not args.no_plot:
        plot(stats, ranks)
    print(json.dumps(checked, indent=2, ensure_ascii=False))
