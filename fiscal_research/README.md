# Brazil fiscal research — 2027

[Working outlook draft](BRAZIL_FISCAL_OUTLOOK_DRAFT.md) · [Methodology review](NOTE_METHODOLOGY_REVIEW.md)

[Gráficos históricos em barras](HISTORICAL_BARS.md) mostram a composição fiscal e os cenários de crédito.

[Ajustes conservadores](CONSERVATIVE_ADJUSTMENTS.md) detalham petróleo, não recorrentes e garantias.

[Impulso fiscal ampliado](EXTENDED_IMPULSE.md) reúne o orçamento, o ajuste estrutural e cenários de crédito e subsídios, com as lacunas quase fiscais explícitas.

[Impulso fiscal e crédito](INTEGRATED_IMPULSE.md) reúne o gráfico, os parâmetros e as hipóteses de transmissão.

[Literatura sobre crédito](literature/README.md) e [piloto macro](MACRO_CREDIT.md) documentam a estimação trimestral e suas limitações.

[Histórico dos cenários](HISTORICAL_SCENARIOS.md) reúne as séries e documenta as mudanças de metodologia. Use duas casas decimais na apresentação e preserve a precisão dos dados.

[Agregado parafiscal em cenários](PARAFISCAL_AGGREGATE.md) reconcilia o OSU por programa e explicita as hipóteses de transmissão.

[Revisão do impulso fiscal](IMPULSE_REVIEW.md) apresenta a medida ajustada pelo ciclo, a composição e os cenários de crédito separados.

Two linked products use the existing fiscal impulse and fiscal measures infrastructure. The Fiscal Policy Index and debt sustainability model are outside this work.

[Research status and remaining work](RESEARCH_STATUS.md)

## Reproduce

From the repository root

    python -m pip install numpy matplotlib scipy pandas openpyxl
    OPENBLAS_NUM_THREADS=1 python fiscal_research/scripts/build.py
    python -m unittest discover -s fiscal_research/tests -v
    python -m unittest discover -s fiscal_impulse/tests -v

Open [the dashboard](results/dashboard.html). The validation workflow rebuilds the archived vintage on changes or manual dispatch. The official monthly refresh can be run with

    python fiscal_research/scripts/refresh_monthly.py --out /tmp/fiscal-vintage
    FISCAL_MONTHLY_FILE=/tmp/fiscal-vintage/official_monthly.csv OPENBLAS_NUM_THREADS=1 python fiscal_research/scripts/build.py
    python fiscal_research/scripts/refresh_credit.py

The monthly refresh writes a new directory and preserves source hashes. The credit refresh modifies local snapshots, so run it in a separate checkout. The refresh workflow produces downloadable artifacts without committing or changing main. The archived October vintage remains the default for reproducibility.

## Outputs

- [Published SPE structural balances](results/spe_published.csv) preserve annual and quarterly vintages. The archived official workbook and source hash are in data/spe_2024/.
- [Recent monthly rolling impulse](results/recent_monthly.csv), [quarter-end rolling impulse](results/quarterly_rolling.csv) and [conditional forecast cycle scenarios](results/forecast_cycle_scenarios.csv) extend the historical analysis through October 2026.
- [Historical balances and impulse](results/historical.csv) cover 1997–2025. [Sensitivity](results/cycle_sensitivity.csv) varies the output-gap filter and revenue elasticity.
- [Credit scenarios](results/credit_sensitivity.csv) show the effect of explicit additionality and demand-coefficient assumptions for one narrow BNDES channel. Partial years are excluded.
- [Measure estimates](results/measure_estimates.csv) extract amounts explicitly stated in the inherited register, with type, horizon and source. These amounts are unverified and cannot be summed.
- [Measures inventory](results/measures_inventory.csv) preserves 55 existing measures. Empty numeric fields are unverified. [Package register](results/package_register.csv) records original estimates separately from unverified revised and realized values.
- [2027 bridge](results/bridge_2027.csv), [budget comparison](results/budget_comparison.csv), [risk scenarios](results/budget_risks.csv) and [internal impulse](results/internal_impulse.csv) distinguish the approved congressional text, proposal, IFI and internal draft.
- [Analytical note](ANALYTICAL_NOTE.md) summarizes the current evidence.
- [Validation](results/validation.json) records accounting checks. [Methodology](METHODOLOGY.md) defines the estimands and remaining limitations.

## Findings at the archived vintage

The internal November central-government baseline moves from -0.30% of GDP in 2026 to -0.50% in 2027. The raw impulse is +0.20 pp, comprising +0.57 pp from lower net revenue as a share of GDP and -0.37 pp from lower spending as a share of GDP. This is an accounting change, with no multiplier interpretation.

Congress approved the 2027 budget on 17 December with an integral primary surplus of R$43.8bn and R$108.5bn for target compliance. The internal draft is R$116.467bn below the integral figure. The budget's detailed revenue and spending bridge is still unverified. The November internal draft predates the congressional vote and is not a reforecast of the final text.

The BCB raw central-government balance-change impulse in 2025 is +0.073 pp in the October-data vintage. Through October 2026 the rolling-year impulse is -0.044 pp. The independent HP-based cyclical proxy gives a different result and is sensitive to the output-gap assumption. The SPE structural measure is separately reported in its own potential-GDP units. Credit support estimates remain separate from the headline impulse.

## Open work

- Obtain and reconcile the detailed approved budget annexes, then update the unallocated bridge and reforecast implementation risks.
- Reconstruct SPE historical one-offs and commodity adjustments, reconcile the tax bases and estimate or benchmark elasticities. The current structural proxy is available only for 2023–2025.
- Extend credit coverage to public banks, directed funds, FGTS and guarantees with instrument-level counterfactuals. Reconcile cash and subsidy costs before any aggregation.
- Validate measure-level revised and realized impacts against execution. The inherited inventory is incomplete and the package estimates refer to original proposals.
- Build real-time vintages and quarterly fiscal components before claiming a real-time or causal demand estimate.
