#!/usr/bin/env python3
"""Close the fiscal table, with an explicit gross/net interest bridge."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent


def main():
    folder = ROOT / 'projection'
    annual = pd.read_csv(folder / 'results/annual.csv')
    archived = pd.read_csv(folder / 'inputs/annual_assumptions.csv').set_index('year')
    # Same source numerators and GDP denominator as the component model.
    source = json.loads((folder / 'inputs/gross_bridge.json').read_text())
    gross_interest_12m_mn = source['interest_bridge']['gross_interest_12m_brl_mn']
    net_interest_12m_mn = source['interest_bridge']['nfsp_interest_12m_brl_mn']
    gdp_sep_2026_mn = source['interest_bridge']['nominal_gdp_12m_brl_mn_project']
    bridge_pp = 100 * (gross_interest_12m_mn - net_interest_12m_mn) / gdp_sep_2026_mn
    gross_fx_notional = source['gross_fx']['constant_usd_equivalent_notional_mn']
    rows = []
    for scenario, values in annual.groupby('scenario', sort=False):
        # Archived December 2026 projection, explicitly not an observed stock.
        previous_gross_mn = .825 * 13667.1 * 1000
        previous_curve_ratio = .825
        previous_fx = 5.4
        for r in values.sort_values('year').to_dict('records'):
            year = int(r['year'])
            if year < 2027:
                continue
            gdp_mn = r['nominal_gdp_brl_bn'] * 1000
            gross_interest = r['interest_total_pct_gdp'] + bridge_pp
            gross_fx_valuation_mn = gross_fx_notional * (r['usdbrl_end'] - previous_fx)
            gross_closing_mn = previous_gross_mn + gdp_mn * (
                gross_interest - r['primary_balance_pct_gdp']) / 100 + gross_fx_valuation_mn
            curve = (previous_curve_ratio * (1 + archived.loc[year, 'curve_nominal_cost']) /
                     (1 + archived.loc[year, 'nominal_gdp_growth']) - r['primary_balance_pct_gdp'] / 100)
            r.update({
                'interest_total_brl_bn': r['interest_total_pct_gdp'] * r['nominal_gdp_brl_bn'] / 100,
                'gross_interest_bridge_pp': bridge_pp,
                'interest_dbgg_pct_gdp': gross_interest,
                'dbgg_pct_gdp': 100 * gross_closing_mn / gdp_mn,
                'dbgg_brl_bn': gross_closing_mn / 1000,
                'dbgg_fx_valuation_pct_gdp': 100 * gross_fx_valuation_mn / gdp_mn,
                'dbgg_archived_curve_comparator_pct_gdp': 100 * curve,
                'dbgg_dlsp_wedge_pct_gdp': 100 * gross_closing_mn / gdp_mn - r['dlsp_pct_gdp'],
                'gross_identity_gap_brl_mn': gross_closing_mn - previous_gross_mn -
                    gdp_mn * (gross_interest - r['primary_balance_pct_gdp']) / 100 - gross_fx_valuation_mn,
            })
            rows.append(r)
            previous_gross_mn = gross_closing_mn
            previous_curve_ratio = curve
            previous_fx = r['usdbrl_end']
    result = pd.DataFrame(rows)
    assert np.isfinite(result.select_dtypes('number').to_numpy()).all()
    assert result.gross_identity_gap_brl_mn.abs().max() < 1e-6
    result.to_csv(folder / 'results/fiscal_projection.csv', index=False)
    base = result[result.scenario == 'base']
    base.to_csv(folder / 'results/fiscal_projection_base.csv', index=False)
    metadata = {
        'as_of': '2026-11-19',
        'gross_debt_initial': '82.5% of 2026 GDP; archived December IFI projection, not realized.',
        'gross_net_interest_bridge_pp': bridge_pp,
        'bridge_source': 'BCB October2026 fiscal tables, Table27, Oct2025–Sep2026; same nominal GDP denominator as component model.',
        'bridge_assumption': 'Keep gross minus net annual interest at the observed 0.50889 percentage points of GDP in 2027/28. This is a forecast closure, not an accounting identity or independently estimated relation.',
        'gross_primary_proxy': 'Consolidated public-sector primary used as proxy for general government, preserving archived assumption; uncalibrated coverage differences set to zero.',
        'gross_other_flows': 'Zero beyond explicitly modeled gross FX valuation. Asset/perimeter/financing flows implicit in the gross-net wedge are not separately forecast.',
        'gross_fx': 'Hold Sep2026 gross FX principal constant in foreign currency; revalue using year-end scenario exchange rates, separately from NFSP swaps.',
        'initial_year_2026': 'DLSP and interest estimated with Q4 bridge; DBGG anchored independently to archived 82.5%. No full-year 2026 primary or nominal balance is published as a forecast.',
        'curve_comparator': 'Original annual portfolio cost of 12.7605%/13.4354%, with identical primary. Separate comparator, not Selic and not the new base.',
        'scenarios': 'Selic shifts of +/-1 pp throughout 2027/28, and R$40bn additional spending in 2027; no macro policy feedback.',
        'max_abs_gross_identity_gap_brl_mn': float(result.gross_identity_gap_brl_mn.abs().max()),
        'base': base.to_dict('records'),
    }
    (folder / 'results/fiscal_projection_summary.json').write_text(json.dumps(metadata, indent=2) + '\n')
    print(base[['year','interest_total_pct_gdp','primary_balance_pct_gdp','nominal_balance_pct_gdp','dlsp_pct_gdp','dbgg_pct_gdp']].to_string(index=False))


if __name__ == '__main__':
    main()
