# Research status and roadmap

## Completed

- Audited the fiscal-impulse, tracker and legislative-audit branches. The working branch starts from fiscal-impulse and preserves the existing debt and Fiscal Policy Index work.
- Reproduced the RTN and BCB accounting series through October 2026, with a tested refresh from official sources. Historical BCB identity discrepancies before 2010 remain in the source validation record.
- Archived the SPE historical workbook and separated its 2024 edition from the 2025 bulletin. Published annual and quarterly structural balances are available in the results.
- Implemented a conditional cycle-adjusted proxy, sensitivity grid, rolling impulses and explicit credit scenarios. Existing IEG and OSU benchmarks remain available in fiscal_impulse.
- Built the 2027 budget bridge, target exclusions and mechanical risk scenarios. The November internal forecast remains a distinct vintage.
- Consolidated the inherited 55-measure inventory and extracted amounts where the source text explicitly states them.

## Partial

- The structural proxy combines an HP cycle estimate with SPE nonrecurring items. It does not independently reconstruct commodity prices or tax elasticities. The 2023 hybrid change is withheld because the SPE vintage changes.
- The credit scenarios cover one BNDES investment-credit channel. Additionality, timing and demand coefficients remain assumptions.
- Measure-level revised and realized impacts require primary-source verification. The extracted estimates preserve their original type and horizon. They do not establish causal savings.
- The approved budget bridge still has an unallocated spending and other-adjustment residual. The approved annexes and subsequent execution reports are needed to allocate it.

## Sequence

1. Reconcile the approved detailed budget annexes and update the bridge against the internal baseline.
2. Audit measure-level revisions, implementation dates and execution against current law. Prioritize the largest fiscal exposures.
3. Reconstruct commodity and tax-base adjustments and benchmark the cycle assumptions. Preserve release vintages.
4. Extend the credit channel audit to other public banks, funds, guarantees and FGTS. Reconcile fiscal cost and net additional credit.
5. Refresh the evidence before the January note. Separate accounting impulse, structural consolidation and any model-based growth effect.

## Delivery gates

The archived pipeline and tests are reproducible. The research note remains preliminary until the fiscal-measure reconciliation and budget bridge are validated. The live workflows download official data and upload artifacts on relevant branch changes or manual dispatch. They do not write to main or publish forecasts.
