# Brazil Fiscal Impulse Tracker

A reproducible research project on the Brazilian fiscal stance and demand impulse. It starts with published benchmarks and treats parafiscal credit cost, credit quantity, and output effects as distinct objects.

**Current build (4 December 2026):** the monthly RTN benchmark is independently reproduced; BCB 2011 and SPE IEG/RFE benchmarks are archived; and BCB monthly data on new BNDES-resource investment-credit concessions and outstanding corporate credit are preserved through October and September 2026. The OSU workbook now has a 27-programme annual extraction and an audited 2020–24 methodology bridge. The BFDI remains an uncalibrated accounting sensitivity under programme-level overlap and cost-driver audit; it is not a validated demand estimate or the current Copom regressor.

## What is measured

| Measure | Meaning | Status |
|---|---|---|
| RTN headline balance-change benchmark | Change in central-government primary balance relative to rolling nominal GDP; exact revenue/spending accounting decomposition | Independently reproduced for 1997-12–2026-09; no cycle adjustment |
| BCB legacy IMF/OECD/Dutch measures | Historical BCB calculation from its June 2011 Inflation Report | Published table transcribed at 0.1 pp precision; independent re-estimation remains open |
| Current Copom fiscal regressor | Outlier-corrected, cycle-adjusted and detrended central-government primary balance in the small semi-structural IS equation | Public specification reviewed; exact filter and series not published in the method box, so no exact replication claim |
| SPE IEG | Four-quarter multiplier-weighted federal expenditure contribution | Published annual vintages (2002–2025) and rolling-four-quarter values (2023Q1–2025Q4) preserved; 2026 LOA projection separate; raw category recomputation pending |
| SPE structural fiscal balance | Cyclically and one-off adjusted primary balance | Published 2023–2025 values preserved; full independent historical replication pending |
| BCB directed-credit monitor | New PJ investment-credit concessions with BNDES resources (SGS 20694) and outstanding BNDES-resource corporate credit (SGS 20604) | Monthly snapshots: 2011-03–2026-10 and 2007-03–2026-09; quantity/stock monitor only, not additionality or output impulse |
| OSU programme/method bridge | 27 programme rows from Tab_1 and the 2020–24 revised-method simulation | 621 annual programme observations (2003–2025), blanks and “n.d.” preserved; method re-estimates checked to R$1,000; no primary-cash reconciliation |
| BFDI candidate | Primary-balance change plus OSU credit-benefit equivalent change | Descriptive accounting sensitivity only; not a calibrated demand impulse or headline measure until cost drivers and primary treatment are reconciled |

Positive values indicate expansion for the RTN, BCB legacy, IEG and BFDI benchmarks; positive SPE structural adjustment indicates consolidation. See [methodology](METHODOLOGY.md) for definitions, sign and scope.

## Current results

- BCB new investment-credit concessions using BNDES resources were R$64.6bn in 2024 (0.55% GDP) and R$91.8bn in 2025 (0.72%); Jan–Oct 2026 was R$69.5bn, up 5.8% nominal y/y. Outstanding corporate credit with BNDES resources was R$496.4bn in September 2026, up 9.2% nominal y/y. These are separate from OSU subsidy cost and do not estimate net additional credit or GDP effects.
- The 2025 BFDI arithmetic candidate is **+0.3145 pp of GDP** at λ=1, but this is an arbitrary one-for-one accounting sensitivity, not a validated demand impulse. The previous-vintage OSU calculation is +0.2721 pp.
- OSU's revised-method simulation lowers the 2024 credit-benefit estimate by R$4.991bn; the largest programme offsets are FIES (-R$11.783bn) and FMM (+R$9.542bn). This is a measurement revision, not a policy or credit-supply change.
- All 24 quarterly OLS robustness specifications have 95% HAC intervals containing zero. Coefficient signs change in several COVID-exclusion checks.
- Adding lagged fiscal balance worsens expanding-window pseudo-OOS RMSE by 1.14% for RTN and 1.24% for BCB. These checks use the current revised GDP vintage and are not causal or true real-time validation.
- The OSU 2025 edition reports a Union support footprint of 5.57% of GDP. This is a support **level**, not an annual impulse or estimate of fiscal space.

The key charts and complete result files are in [results](results/README.md). All data, numbers, missing values and vintages are documented in [methodology](METHODOLOGY.md).

## Research and sources

- [Methodology and replication status](METHODOLOGY.md)
- [Literature review](LITERATURE.md)
- [Research agenda and open data requirements](AGENDA.md)
- [Results, validation, and figures](results/README.md)
- [IBGE source query, raw response and data manifest](data/ibge/README.md)
- [OSU annual totals](data/osu_subsidies_annual.csv), [programme-year extraction](data/osu_credit_programs_annual.csv), [extraction manifest](results/osu_credit_programs_extraction_manifest.json), and [2020–2025 method bridge](data/osu_credit_methodology_bridge.csv)
- [Programme-level method bridge inputs](data/osu_credit_methodology_bridge_programs.csv), [primary-scope crosswalk](data/osu_credit_primary_scope.csv), and [bridge audit](PARAFISCAL_AUDIT.md)
- [Parafiscal measurement audit](PARAFISCAL_AUDIT.md)
- [BCB directed-credit series and source definitions](data/BCB_DIRECTED_CREDIT.md), [annual monitor](results/parafiscal_credit_monitor_annual.csv), and [figure](figures/parafiscal_credit_monitor.svg)
- [BCB 2011 published methods](data/bcb_legacy_impulse_table_2011.csv)
- [SPE IEG published annual vintages](data/spe_ieg_annual.csv) and [rolling-four-quarter series](data/spe_ieg_rolling4q.csv)
- [Existing RTN source vintage](../siga_short_term/data/rtn/2026-09/README.md)
- [SPE RFE source-status note](data/spe/2026-11/README.md)

## Reproduce

From repository root:

```bash
python -m pip install -r fiscal_impulse/requirements.txt
python fiscal_impulse/scripts/update_parafiscal_credit.py  # optional official-data refresh
python fiscal_impulse/scripts/build_parafiscal_credit_monitor.py
python fiscal_impulse/scripts/extract_osu.py
python fiscal_impulse/scripts/extract_osu_programs.py
python fiscal_impulse/scripts/audit_osu_program_bridge.py
python fiscal_impulse/scripts/build_tracker.py
python -m unittest discover -s fiscal_impulse/tests -v
```

`update_parafiscal_credit.py` refreshes the two official BCB snapshots; `build_parafiscal_credit_monitor.py` validates them and rebuilds a separate annual/partial-year summary and figure. `extract_osu.py` builds the aggregate OSU panel; `extract_osu_programs.py` preserves programme-level reported, blank and n.d. values and writes the source manifest; `audit_osu_program_bridge.py` checks the Appendix C programme bridge and builds the method-revision figure. `build_tracker.py` reproduces the monthly benchmark, BFDI panel, forecasts, econometric outputs, diagnostics, and figures. The tests check accounting identities, published values, method breaks, forecast perimeters, econometric coverage, pseudo-OOS information timing, and OSU programme-level missing-value preservation and method-bridge totals.
