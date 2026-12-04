# Results and validation — build 0.3

Data cut: **4 December 2026**. Every metric is reported in its own perimeter and vintage. The BFDI below is an uncalibrated accounting sensitivity, not a validated headline fiscal impulse or output multiplier; see the [parafiscal audit](../PARAFISCAL_AUDIT.md).

## Headline accounting benchmark

[Monthly series](headline_monthly.csv) compares current and prior rolling-year primary-balance shares using archived RTN and BCB data. It is not cycle-adjusted or seasonally adjusted.

| End month | Primary balance (% GDP) | Revenue contribution (pp) | Spending contribution (pp) | Headline impulse (pp) |
|---|---:|---:|---:|---:|
| 2019-12 | -1.287 | -0.640 | 0.210 | -0.430 |
| 2020-12 | -9.767 | 2.407 | 6.074 | 8.481 |
| 2021-12 | -0.389 | -1.696 | -7.682 | -9.378 |
| 2022-12 | 0.460 | -0.892 | 0.043 | -0.850 |
| 2023-12 | -2.088 | 1.039 | 1.509 | 2.548 |
| 2024-12 | -0.364 | -0.977 | -0.746 | -1.724 |
| 2025-12 | -0.484 | 0.042 | 0.078 | 0.120 |
| 2026-09 | -0.385 | -0.454 | 0.523 | 0.069 |

Independent reproduction: 346 observations, 1997-12–2026-09; maximum difference from committed headline is `4.99e-9`; maximum RTN identity residual is `4.86e-9` BRL million. Revenue plus expenditure contributions reproduce the balance-change benchmark to machine precision. The BCB annual bridge's calculated ratio differs from the published two-decimal ratio by at most 0.00497 pp in 1997–2025.

## BFDI candidate and OSU support

Formula and source coverage: [annual BFDI panel](bfdi_annual.csv), [credit-weight sensitivity](bfdi_weight_sensitivity.csv), [OSU category data](../data/osu_subsidies_annual.csv), [official 2020–2025 method bridge](../data/osu_credit_methodology_bridge.csv).

| 2025 contribution | pp of actual GDP |
|---|---:|
| Budgetary balance-change benchmark | +0.0756 |
| OSU credit-benefit equivalent change, harmonized method | +0.2389 |
| **BFDI candidate, λ=1** | **+0.3145** |
| BFDI using the published 2024 OSU credit value | +0.2721 |

The 2020 BFDI cell is missing because the new OSU method's official backcast begins in 2020; no 2019–2020 comparable credit change is available. The raw budgetary balance change for 2020 is available and kept separately. In the updated method, the OSU credit-benefit level changes from 0.3863% of GDP in 2024 to 0.6252% in 2025. The OSU total support footprint was 5.5713% of GDP in 2025 (tax + financial + credit). That broader level is not the BFDI and does not measure available primary savings.

BFDI sensitivity for 2025: λ=0 gives +0.0756 pp; λ=0.5 gives +0.1950 pp; λ=1 gives +0.3145 pp; λ=1.5 gives +0.4339 pp. λ is an accounting weight, not a statistical confidence range.

## BNDES-resource credit quantity monitor

[Annual and partial-year panel](parafiscal_credit_monitor_annual.csv) separates new PJ investment-credit concessions (BCB SGS 20694) from the outstanding stock (SGS 20604). The archived flow is complete through October 2026; the stock through September. The [figure](../figures/parafiscal_credit_monitor.svg) plots full-year GDP shares and labels partial 2026 values in nominal reais.

Concessions were R$64.625bn (0.5486% GDP) in 2024 and R$91.823bn (0.7208%) in 2025, +42.1% nominal. Jan–Oct 2026 was R$69.489bn, +5.8% nominal y/y. The outstanding stock was R$496.366bn in September 2026, +9.2% nominal y/y. These are quantity/stock monitors, not subsidy costs, net additionality, or output impulses.

## OSU programme-level methodology bridge

[Programme-year extraction](../data/osu_credit_programs_annual.csv) records 621 source observations across 27 Tab_1 programmes, 2003–2025. The [manifest](osu_credit_programs_extraction_manifest.json) records the workbook SHA-256, missing-value statuses, and totals checks. Blank and “n.d.” entries remain distinct and are never treated as zero.

| Year | Published method (R$bn) | Revised-method simulation (R$bn) | Change from methodology alone (R$bn) |
|---:|---:|---:|---:|
| 2020 | 8.843 | -3.957 | -12.800 |
| 2021 | 30.480 | 10.430 | -20.049 |
| 2022 | 95.204 | 84.907 | -10.298 |
| 2023 | 82.850 | 70.215 | -12.635 |
| 2024 | 50.498 | 45.507 | -4.991 |

The programme-level inputs are in [Appendix C, Table 5 transcription](../data/osu_credit_methodology_bridge_programs.csv); the [result table](osu_credit_methodology_change_by_program.csv) and [JSON audit](osu_credit_methodology_bridge_audit.json) reproduce the component-to-total check. Maximum difference from the official aggregate bridge is R$0.001mn (R$1,000), consistent with published rounding. In 2024, FIES changes by -R$11.783bn and FMM by +R$9.542bn, with other fund changes partly offsetting these estimates. This is a method revision, not a realized fall in credit or demand. Five regression checks cover the programme-year statuses, workbook manifest, component-to-total reconciliation, primary-scope labels, and 2024 programme changes ([test file](../tests/test_osu_parafiscal.py)). The [primary-scope crosswalk](../data/osu_credit_primary_scope.csv) remains descriptive; cash reconciliation is still open.

![Programme-level OSU methodology bridge](../figures/osu_credit_methodology_bridge.svg)

## Published BCB and SPE benchmarks

- [BCB 2011 table](../data/bcb_legacy_impulse_table_2011.csv) reproduces its three published approaches for 2001–2011. It is not an independent recalculation from the original potential GDP and elasticity inputs.
- [SPE annual IEG vintages](../data/spe_ieg_annual.csv) retain the 2025 bulletin's published history (2002–2024) and the later 2026 macrofiscal publication (2017–2025), plus the 2026 LOA-based projection. In particular, 2024 is 1.1 pp in the earlier edition and 1.2 pp in the later edition; the series are not silently spliced.
- [SPE rolling-four-quarter IEG](../data/spe_ieg_rolling4q.csv) records the published 2023Q1–2025Q4 values. The precatório timing adjustment in the 2025 bulletin assigns R$95.3bn from 2023Q4 to 2024Q1.
- [Published SPE structural balance bridge](spe_annual_bridge.csv) retains the reported 2023–2025 structural-balance/stance values and their potential-GDP basis.

## Econometric validation

The full grid is in [econometric_validation.csv](econometric_validation.csv), the estimation panel in [quarterly_validation_panel.csv](quarterly_validation_panel.csv), and every one-step forecast in [pseudo_oos_forecasts.csv](pseudo_oos_forecasts.csv). The machine-readable design and statistics are in [validation_diagnostics.json](validation_diagnostics.json).

- IBGE SIDRA real-GDP index: 123 quarterly observations, 1996Q1–2026Q3, current revised vintage. Transformations: q/q seasonally adjusted log change and y/y log change.
- 24 OLS specifications: both fiscal series × both GDP growth measures × 1/2/4-quarter fiscal lags × full/COVID-excluded samples; each includes lagged GDP growth.
- Newey–West HAC covariance: Bartlett kernel, 4 lags, finite-sample correction; lags bridge only genuinely adjacent quarters in COVID-excluded samples.
- All 24 95% fiscal-coefficient intervals include zero. At one-quarter lag in the full sample, RTN coefficients are 0.0651 (q/q, p=0.551) and 0.2663 (y/y, p=0.098); BCB coefficients are 0.0567 (q/q, p=0.595) and 0.2426 (y/y, p=0.121). These regressions are associational, not causal.
- Expanding-window pseudo-OOS: 40-quarter minimum training sample, one-quarter lagged GDP growth, fiscal input lagged two quarters, current revised data. RTN: 70 forecasts, AR(1) RMSE 2.1228 vs 2.1469 with fiscal input (+1.14%). BCB: 74 forecasts, 2.1132 vs 2.1394 (+1.24%). MAE also rises in both cases.

## Figures

### Observed, parafiscal and structural benchmarks

![Annual fiscal impulse benchmarks](../figures/annual_impulse_benchmarks.svg)

### OSU support footprint

![OSU support footprint](../figures/osu_subsidy_footprint.svg)

### OSU credit-method bridge

![OSU credit-method bridge by programme](../figures/osu_credit_methodology_bridge.svg)

### Published SPE IEG vintages

![Annual IEG vintages](../figures/spe_ieg_annual_vintages.svg)

![Rolling four-quarter IEG](../figures/spe_ieg_rolling4q.svg)

### Forecast scenarios and validation

![Primary-balance scenarios](../figures/primary_balance_scenarios.svg)

![Fiscal predictive associations](../figures/predictive_associations.svg)

![BCB 2011 legacy methods](../figures/bcb_2011_legacy_methods.svg)

## Reproduction

From repository root:

```bash
python -m pip install -r fiscal_impulse/requirements.txt
python fiscal_impulse/scripts/extract_osu.py
python fiscal_impulse/scripts/extract_osu_programs.py
python fiscal_impulse/scripts/audit_osu_program_bridge.py
python fiscal_impulse/scripts/build_tracker.py
python -m unittest discover -s fiscal_impulse/tests -v
```

Missing observations stay blank. No forecast, IEG vintage, OSU method, or structural measure is silently interpolated or spliced into the BFDI.
