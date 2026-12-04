# Brazil Fiscal Impulse Tracker

A reproducible research project on the Brazilian fiscal stance, demand impulse and fiscal support footprint. The project starts with published benchmarks, keeps observed accounting changes separate from cycle-adjusted/model measures, and labels the candidate parafiscal extension as provisional.

**Current build (4 December 2026):** the monthly RTN benchmark is independently reproduced; the BCB 2011 impulse table and SPE IEG published vintages are archived; the SPE 2023–2025 RFE measures are preserved; and an annual BFDI prototype combines the BCB below-the-line primary-balance change with the OSU credit-subsidy equivalent. The prototype is not a causal GDP multiplier and is not the current Copom regressor.

## What is measured

| Measure | Meaning | Status |
|---|---|---|
| RTN headline balance-change benchmark | Change in central-government primary balance relative to rolling nominal GDP; exact revenue/spending accounting decomposition | Independently reproduced for 1997-12–2026-09; no cycle adjustment |
| BCB legacy IMF/OECD/Dutch measures | Historical BCB calculation from its June 2011 Inflation Report | Published table transcribed at 0.1 pp precision; independent re-estimation remains open |
| Current Copom fiscal regressor | Outlier-corrected, cycle-adjusted and detrended central-government primary balance in the small semi-structural IS equation | Public specification reviewed; exact filter and series not published in the method box, so no exact replication claim |
| SPE IEG | Four-quarter multiplier-weighted federal expenditure contribution | Published annual vintages (2002–2025) and rolling-four-quarter values (2023Q1–2025Q4) preserved; 2026 LOA projection separate; raw category recomputation pending |
| SPE structural fiscal balance | Cyclically and one-off adjusted primary balance | Published 2023–2025 values preserved; full independent historical replication pending |
| BFDI candidate | Raw primary-balance impulse plus OSU credit-benefit equivalent change, with transparent credit weight | Annual 2003–2025 input panel; 2020 impulse intentionally missing due to OSU method break; λ sensitivity published |

Positive values indicate expansion for the RTN, BCB legacy, IEG and BFDI benchmarks; positive SPE structural adjustment indicates consolidation. See [methodology](METHODOLOGY.md) for definitions, sign and scope.

## Current results

- The 2025 BFDI candidate is **+0.3145 pp of GDP** at λ=1: +0.0756 pp from the primary-balance change and +0.2389 pp from the harmonized OSU credit-equivalent change. The same-year calculation using the previously published 2024 OSU value is +0.2721 pp.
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
- [OSU annual data](data/osu_subsidies_annual.csv) and [2020–2025 method bridge](data/osu_credit_methodology_bridge.csv)
- [BCB 2011 published methods](data/bcb_legacy_impulse_table_2011.csv)
- [SPE IEG published annual vintages](data/spe_ieg_annual.csv) and [rolling-four-quarter series](data/spe_ieg_rolling4q.csv)
- [Existing RTN source vintage](../siga_short_term/data/rtn/2026-09/README.md)
- [SPE RFE source-status note](data/spe/2026-11/README.md)

## Reproduce

From repository root:

```bash
python -m pip install -r fiscal_impulse/requirements.txt
python fiscal_impulse/scripts/extract_osu.py
python fiscal_impulse/scripts/build_tracker.py
python -m unittest discover -s fiscal_impulse/tests -v
```

`extract_osu.py` reads the archived official OSU workbook. `build_tracker.py` reproduces the monthly benchmark, annual BFDI panel, forecast comparison, econometric outputs, diagnostics, and SVG/PNG charts. The tests check accounting identities, published values, method breaks, forecast perimeters, econometric coverage and pseudo-OOS information timing.
