# Methodology and replication record

Version: **0.3** · data cut: **4 December 2026** · branch: `fiscal-impulse`.

This note separates four objects that are often called “fiscal impulse”: (1) the cyclical fiscal regressor used in a macro model, (2) a change in the observed primary balance, (3) a multiplier-weighted contribution of fiscal instruments to output, and (4) a structural balance measure. They answer different questions and are not interchangeable.

## 1. Benchmark and sign conventions

Let `PB_t` be the primary balance, with a surplus positive; `R_t` net primary revenue; `G_t` primary expenditure; and `Y_t` nominal GDP. A deterioration in the balance is defined as expansionary. For an observed-balance benchmark:

\[
I^{raw}_t=-100\Delta(PB_t/Y_t) = 100\Delta(G_t/Y_t)-100\Delta(R_t/Y_t).
\]

This identity is exact if the numerator and denominator, timing, and perimeter match. It is not a discretionary or cyclically adjusted fiscal stance. The denominator moves with nominal GDP, revenue and spending automatically respond to the cycle, one-offs can dominate, and equal balance changes can have different demand effects.

The existing monthly headline series uses RTN central-government above-the-line flows over rolling 12-month windows and the matching BCB rolling nominal-GDP denominator. For month `m`, the reported year-on-year impulse is the negative change in the rolling primary-balance/GDP ratio from `m-12` to `m`. It decomposes exactly into changes in spending and net revenue shares. The measure is not seasonally adjusted or corrected for the cycle. September 2026 compares Oct 2025–Sep 2026 with Oct 2024–Sep 2025; it is not a calendar-year estimate.

## 2. BCB methods: what the Copom uses today

The BCB describes its aggregate and disaggregate small semi-structural models as the **main** macroeconomic models used to prepare projections and scenarios for Copom meetings. Its model system also includes DSGE, VAR, satellite and judgmental tools. The models organize conditional scenarios; they do not replace the Copom's economic assessment.

In the June 2024 documentation for the small semi-structural models, the IS equation includes a central-government primary-balance variable corrected for outliers, adjusted for the cycle and represented as a deviation from trend. This is a **model conditioning regressor**; it is not the BCB's published multiplier-weighted estimate of the causal output effect of a fiscal package. A reported coefficient in this equation is a conditional model parameter, not a fiscal multiplier.

The estimation sample in that update is quarterly, 2003Q4–2023Q4. The posterior mode for the primary-balance coefficient `β₃` is 0.030 in both models; its 90% credible interval is [0.027, 0.032] in the aggregate model and [0.027, 0.033] in the disaggregated model. Those are coefficients on the model's filtered fiscal regressor in the IS equation. They cannot be read as “0.03 of GDP per 1% fiscal impulse” or as an output multiplier without the regressor's exact units, scaling, dynamic system and counterfactual shock. The paper also accounts for unusual observations by allowing higher shock variances during crisis periods.

**Replication status:** we have verified the public description and reproduced the surrounding public data benchmarks, but not the Copom regressor. The public box does not give a complete operational recipe for the outlier treatment, cyclical adjustment, detrending filter, endpoint treatment, or historical data vintage. We therefore do not claim to replicate the current BCB series. An unadjusted balance change, HP gap, or our BFDI must not be labelled the BCB measure.

Primary sources: [BCB, Sistema de análise e projeções](https://www.bcb.gov.br/controleinflacao/sistema-analise-projecoes); [BCB, small semi-structural models update, June 2024](https://www.bcb.gov.br/content/ri/relatorioinflacao/202406/ri202406b12p.pdf).

## 3. Replicated legacy BCB fiscal-impulse benchmark (2011)

The BCB's June 2011 Inflation Report compares the IMF, OECD, and Dutch approaches for central government in 2001–2011. We have copied the published Table 1 into [the machine-readable benchmark](data/bcb_legacy_impulse_table_2011.csv) and chart it separately from the current Copom specification.

With `G` expenditure, `T` revenue, actual GDP `Y`, potential GDP `Yᵖ`, elasticities `ρ_G` and `ρ_T`, base year `0`, and previous year `t−1`, the report prints:

\[
I^{IMF}_t=\left(\Delta G_t-\frac{G_0}{Y_0^p}\Delta Y_t^p\right)-\left(\Delta T_t-\frac{T_0}{Y_0}\Delta Y_t\right),
\]

\[
I^{OECD}_t=\Delta\left(G_t-\rho_G\frac{G_{t-1}}{Y_{t-1}}(Y_t-Y_t^p)\right)-\Delta\left(T_t-\rho_T\frac{T_{t-1}}{Y_{t-1}}(Y_t-Y_t^p)\right),
\]

\[
I^{Dutch}_t=\left(\Delta G_t-\frac{G_{t-1}}{Y_{t-1}^p}\Delta Y_t^p\right)-\left(\Delta T_t-\frac{T_{t-1}}{Y_{t-1}}\Delta Y_t\right).
\]

The IMF version uses 2001 as a base year close to potential output and implicitly unit elasticities. The OECD version uses estimated revenue and expenditure elasticities. The Dutch version rolls the base forward one year. The BCB used potential GDP from Areosa (2008), combining HP filtering and a production-function approach; the elasticities came from Treasury central-government net revenue and total expenditure series. It adjusted 2010 for the oil-transfer revenue and Petrobras capitalization. The 2011 values are conditional on 4% real GDP growth.

**Replication status:** the BCB table has been transcribed exactly to its published 0.1 pp precision. This is a source-table replication, not an independent recomputation: the original potential-GDP vintage, elasticity estimates, and all working series were not provided in the box. Table values are a historical benchmark, not an update to current data.

## 4. SPE's multiplier-weighted expenditure benchmark (IEG)

The SPE's Impulso Estrutural do Gasto (IEG) is a distinct demand-side benchmark. The 2025 bulletin estimates SVAR responses using Blanchard–Perotti-style identification, fixes the revenue/output elasticity at 1.13 estimated by ARDL, and converts impulse responses to four-quarter fiscal multipliers. Published spending multipliers are 0.74 for personnel, 2.68 for income transfers, 3.45 for investment, and 0.74 for other expenditure. The report's expenditure groups include salaries, specified social benefits, GND 4 investment and remaining expenditure.

For expenditure group `j`, the published annual index is:

\[
IEG_t=\sum_{j\in\{personnel,transfers,investment,other\}}\mu_j\,\Delta(G_{j,t}/Y_t).
\]

The official report also published a 2002–2024 annual series and the 2026 macrofiscal report updates the 2017–2025 annual estimates and publishes a 2026 LOA-based projection. The two releases are preserved as separate vintages in [spe_ieg_annual.csv](data/spe_ieg_annual.csv); updated published annual and rolling-four-quarter series have separate charts. The rolling-four-quarter values for 2023Q1–2025Q4 are archived in [spe_ieg_rolling4q.csv](data/spe_ieg_rolling4q.csv). In the 2025 bulletin, R$95.3bn of delayed precatórios is shifted from 2023Q4 to 2024Q1 to align the cash payment with its presumed economic effect.

The IEG is spending-only and uses the SPE's estimated, horizon-specific multipliers. It is not the BCB IS regressor, not a structural primary balance, and not a comprehensive net fiscal impulse. The multiplier is an estimated model object; it is not a direct estimate of the output response to every real-time policy change. The published chart values are reproduced as reported, not recalculated, because matching category-by-category source flows and vintages are still incomplete.

Primary sources: [SPE IEG bulletin (December 2025)](https://www.gov.br/fazenda/pt-br/central-de-conteudo/publicacoes/conjuntura-economica/estudos-economicos/2025/boletim-ieg-2024-previa-de-2025.pdf); [SPE, Balanço macrofiscal de 2025 e perspectivas para 2026 (February 2026)](https://www.gov.br/fazenda/pt-br/central-de-conteudo/publicacoes/conjuntura-economica/boletim-macrofiscal/2025/balanco_macrofiscal_2025.pdf).

## 5. Structural-balance benchmark

The SPE Resultado Fiscal Estrutural (RFE) adjusts the observed primary balance for cyclical effects, commodity-price deviations, and nonrecurring operations. The 2023 methodological note describes a production-function potential-output approach, tax-base elasticities and commodity-price adjustment; it is not equivalent to a mechanical HP filter. Published SPE 2023–2025 estimates are retained in [the annual bridge](results/spe_annual_bridge.csv) with the source measure and potential-GDP basis intact.

We do not claim an independent RFE or cyclically adjusted primary balance (CAPB) series. The public source workbooks and a fully reconciled current-vintage input set were not available in the source package used for this build. The published figures are benchmarks, not a fitted series. See [SPE methodology and data](https://www.gov.br/fazenda/pt-br/assuntos/politica-fiscal/atuacao-spe/resultado-fiscal-estrutural) and [the source-status note](data/spe/2026-11/README.md).

## 6. Proprietary candidate: Brazil Fiscal Demand Impulse (BFDI)

The first prototype extends the annual observed-balance benchmark with the change in the União's implicit credit-subsidy equivalent:

\[
BFDI_t(\lambda)=-100\Delta(PB^{BCB}_t/Y_t)+\lambda\,100\Delta(C_t^{OSU}/Y_t),\quad \lambda\geq 0.
\]

`PBᴮᶜᴮ` is the BCB below-the-line central-government primary result, positive for a surplus. `Cᴼˢᵁ` is the annual OSU credit-benefit amount. Both use the same nominal GDP denominator. A positive value means the measured support footprint expanded relative to the previous year. `λ=1` is an arbitrary one-for-one accounting coefficient; common units do not make it an equal economic weight. `λ=0, 0.5, 1, 1.5` are sensitivity cases, not estimated multipliers, confidence intervals, or probability weights. The BFDI is not a validated fiscal-demand measure; see the [parafiscal measurement audit](PARAFISCAL_AUDIT.md).

**Scope and parafiscal treatment.** OSU credit benefits extend the perimeter beyond the ordinary primary result and provide an auditable fiscal-equivalent proxy for directed credit. This is not the volume of new lending, the change in outstanding credit, nor an identified output shock. The OSU credit measure can change because of valuation and reference funding costs as well as the underlying credit programs. It is included as a separate candidate contribution, subject to an unresolved overlap and additionality audit. The OSU financial-benefit and tax-expenditure series are displayed separately and excluded from the BFDI until we can reconcile their timing and overlap with observed primary revenue and expenditure. Guarantees, public-bank balance-sheet actions, FGTS/FAT and other quasi-fiscal channels, state-owned enterprises, and regional governments are not yet covered.

**Method break and vintage.** The OSU 2025 edition changed credit-benefit estimation for seven funds. Its Appendix C reports old-method values and hypothetical new-method simulations for 2020–2024; 2025 uses the new method. The BFDI retains both published and harmonized variants. It leaves the 2020 BFDI missing because there is no method-consistent 2019-to-2020 credit comparison. Do not interpolate or replace that blank with zero. From 2021 onward the comparable series uses official 2020–24 backcasts and the 2025 published new-method total. The source bridge is [osu_credit_methodology_bridge.csv](data/osu_credit_methodology_bridge.csv); the underlying annual OSU categories are in [osu_subsidies_annual.csv](data/osu_subsidies_annual.csv).

**2025 illustration (λ=1).** The budgetary balance-change component is +0.0756 pp of GDP; the harmonized OSU credit-equivalent change is +0.2389 pp; the candidate BFDI is +0.3145 pp. Using the previously published 2024 OSU amount instead gives +0.2721 pp. The difference demonstrates that vintage alignment matters. These values describe the accounting proxy, not a causal output contribution. The 2025 OSU support footprint is 5.57% of GDP, a level across tax, financial and credit categories; it is not a 5.57 pp impulse.

### Construct-validity audit

The OSU credit-benefit amount can move with the Treasury opportunity-cost benchmark, portfolio and accounting changes, and methodology vintage; some programmes also have a primary-accounting component. The 1-for-1 aggregate is retained only as a descriptive accounting sensitivity. We now transcribe the 27 programme rows for 2003–2025, preserve missing-value statuses, and publish the OSU 2025 Appendix C method bridge by programme. The five-year aggregate revisions are -R$12.800bn, -R$20.049bn, -R$10.298bn, -R$12.635bn, and -R$4.991bn for 2020–24, respectively; they are methodology re-estimates, not policy changes. The bridge still does not reconcile programme cash flows to primary accounting. See [PARAFISCAL_AUDIT.md](PARAFISCAL_AUDIT.md) and the [extraction manifest](results/osu_credit_programs_extraction_manifest.json). BCB concessions and credit stocks are separate quantity monitors, not BFDI components.

## 7. Projections

The project plots the existing central-government primary-balance projections without extending BFDI beyond the observed/harmonized OSU series: internal Year Ahead draft, IFI, RARDP before and after contingency (the latter is a conditional arithmetic case), and the PLOA. The PLOA 2027 case has no matched PLOA 2026 observation, so its change is blank. Forecast balances use their own scenario, year, source and status; they are not spliced into realized data or interpreted as demand multipliers. The internal Year Ahead values are an unsubmitted working draft and are retained as such in this private repository.

## 8. Validation and econometric diagnostics

The tracker verifies the existing monthly RTN benchmark independently: 346 ratios from December 1997 through September 2026, maximum absolute difference below `5e-8` pp/ratio units and maximum accounting-identity residual below `5e-8` BRL million. The below-the-line BCB primary balance in the annual bridge is also compared with the source's published GDP ratios; the maximum rounding difference in 1997–2025 is below 0.005 pp.

For an associational check, the code merges seasonally adjusted real GDP from IBGE SIDRA (1996Q1–2026Q3, current revised vintage) with the RTN/BCB rolling-year fiscal-balance change. It estimates 24 OLS specifications: q/q seasonally adjusted and y/y log GDP growth, 1/2/4-quarter fiscal lags, both fiscal sources, and full versus COVID-excluded samples. Each equation includes one lag of GDP growth; standard errors use Newey–West HAC with four lags and finite-sample correction. The HAC construction does not bridge time gaps after dropping 2020Q2–2021Q4. All 24 95% intervals include zero; the fiscal coefficients change sign under several COVID-exclusion checks. This is evidence that the raw balance change is not a stable reduced-form demand measure in this small specification. It does **not** test a causal multiplier.

An expanding-window one-step pseudo-OOS check uses 40 initial quarters, a one-quarter-lagged GDP growth term, and the fiscal balance measure observed two quarters before the target. This leaves a release buffer but uses today's revised GDP vintage. Across 70 RTN and 74 BCB forecasts, adding fiscal balance worsens RMSE by 1.14% and 1.24%, respectively, and worsens MAE in both cases. It is a predictive benchmark, not a real-time or causal validation.

The complete regression grid, forecast-by-forecast file, exact formula, sample, and diagnostics are in [results/](results/README.md) and [validation_diagnostics.json](results/validation_diagnostics.json). A target-quarter perturbation test confirms that the pseudo-OOS model does not use the target GDP outcome to fit its own forecast. These checks use primary-balance changes; they do not validate BFDI, OSU credit-cost changes, or BCB directed-credit quantities. No causal parafiscal output effect has been estimated.

## 9. Sources and reproducibility

- BCB RTN and nominal-GDP archived data: [source status](../siga_short_term/data/rtn/2026-09/README.md) and [BCB panel manifest](../siga_short_term/data/bcb/manifest.json).
- IBGE GDP level query and hashes: [IBGE data README](data/ibge/README.md).
- BCB directed-credit data, scope and vintage: [source note](data/BCB_DIRECTED_CREDIT.md).
- OSU annual subsidy source workbook: `fontes/oficiais/subsidios/OSU_2025_anexo_oficial.xlsx`; exact report source and measurement caveat in [the official-source README](../../fontes/oficiais/subsidios/README.md). Programme extraction: [annual data](data/osu_credit_programs_annual.csv), [source-hash manifest](results/osu_credit_programs_extraction_manifest.json), [method bridge inputs](data/osu_credit_methodology_bridge_programs.csv), and [primary-scope crosswalk](data/osu_credit_primary_scope.csv).
- Fiscal forecast inputs: [`siga_short_term/data/annual_forecasts/2026-11-30/bcb_survey.md`](../../siga_short_term/data/annual_forecasts/2026-11-30/bcb_survey.md) and [`PAF/data/results/primario_cenarios.csv`](../../PAF/data/results/primario_cenarios.csv).

From the repository root, install the pinned dependencies and run:

```bash
python -m pip install -r fiscal_impulse/requirements.txt
python fiscal_impulse/scripts/update_parafiscal_credit.py
python fiscal_impulse/scripts/build_parafiscal_credit_monitor.py
python fiscal_impulse/scripts/extract_osu.py
python fiscal_impulse/scripts/extract_osu_programs.py
python fiscal_impulse/scripts/audit_osu_program_bridge.py
python fiscal_impulse/scripts/build_tracker.py
python -m unittest discover -s fiscal_impulse/tests -v
```

The extraction steps read the official archived OSU workbook. The programme extractor preserves blank and n.d. statuses and writes a SHA-256 manifest; the bridge audit checks the official five-year aggregate totals and writes programme-level results and an SVG/PNG figure. The main build step reproduces the remaining derived tables, diagnostics and publication-ready figures from checked-in inputs. The tests validate identities, vintage breaks, scenarios, econometric grid, and pseudo-OOS information timing.
