# Brazilian public debt: instruments, valuation and measurement
## Scope and status
Conceptual reference, not a new estimate. Supersedes any interpretation of the illustrative hybrid as confirmed legacy methodology. Source-specific definitions must be checked against the relevant vintage and metadata.
## Instruments
| Instrument | Remuneration | Cash payments |
|---|---|---|
| LFT | Selic, with issue premium/discount affecting effective yield | Normally principal plus accumulated remuneration at maturity |
| LTN | Fixed yield implicit in issue discount | Face value at maturity; no periodic coupon |
| NTN-F | Fixed yield, distinct from contractual 10% annual coupon | Semiannual coupons and face value at maturity |
| NTN-B | IPCA-indexed nominal principal and real yield, distinct from conventional 6% annual coupon | Semiannual coupons on updated nominal value and principal at maturity |
| NTN-B Principal | IPCA plus implicit real yield | No periodic coupon; updated principal at maturity |
| NTN-C | IGP-M indexation; coupon depends on issue | Coupons and updated principal |
| NTN-B1 (RendA+/Educa+) | IPCA and real yield | Scheduled installment payments, not a single bullet |
| External debt | Currency and contractual yield | Contract-specific principal and coupons; translate at payment-date FX |
Effective semiannual coupon rate is sqrt(1+annual coupon)-1 for the conventional NTN-B/F contracts. LFT Selic uses business-day conventions; inflation indexation requires contractual reference dates. Never infer VNA from carrying value divided by quantity without validation.
## Valuation
Issue proceeds, face value, updated nominal value (VNA), carrying value on intrinsic yield curve, and market price are distinct. Carrying value reflects discounted contractual flows at issue yield; market value uses current yields. Maturity profile at carrying value is not a calendar of undiscounted cash payments. Coupons may influence carrying value without appearing as intermediate payments in a maturity profile. Check annex 3.4/3.6 vintage notes.
## Measures of cost and financing
- Accrued interest: remuneration recognized during the period regardless of payment date; includes current accrual on both coupon and noncoupon instruments. Not synonymous with deferred interest.
- RMD Annex 2.9 Juros Apropriados: stock-variation component; nominal remuneration and indexation. External debt FX valuation may enter this component (negative values possible); verify exact treatment in footnotes 9/10 and official metadata before asserting a precise decomposition. FX revaluation is not contractual interest or cash service. Do not equate this series mechanically with BCB fiscal interest.
- Cash interest: coupons and interest embedded in redemptions, including accrual from earlier periods; classification of principal/indexation depends on accounting convention.
- Average stock cost: effective historical carrying cost; denominator and annualization must be specified. Distinct from marginal issuance yield, coupon rate, Selic and market yield.
- BCB nominal fiscal interest: accrual measure for specified fiscal perimeter; distinguish net public-sector interest from gross general-government debt interest and STN DPF appropriation.
- Budget execution: GND2 interest and GND6 amortization; monetary/currency adjustment may appear under GND6. Reconcile detailed codes and coverage before comparing with RMD.
- Cash GFN = primary deficit + principal and interest due in cash, consistent perimeter. Gross issuance is actual financing, not necessarily GFN; cash accumulation, other financial transactions and noncash exchanges matter.
## Stock-flow identity
Closing stock = opening stock + issuance - redemptions + appropriation + other adjustments. Use consistent valuation and scope; this is not a cash budget identity. RMD gross redemptions can include exchanges, cancellations and repurchases; verify coupon coverage and exclude noncash items when measuring cash service.
## Example
Three bonds open at 100 each, accrue 10 each. One zero-coupon bond matures this year (110 cash), another matures later (0 cash), third pays 10 coupon. Total accrual 30, cash service 120, closing stock 210. Cash plus accrual =150, including 20 overlap and 10 deferred. If using opening carrying value of maturing bond (100) plus all accrual (30), total 130; this is not the same double-counting mechanism.
## Legacy interpretation
December proposal decomposed redemptions into estimated interest and residual amortization. January correspondence explicitly mentions accrued interest / issuance for history and maturity profile plus primary for forecasts. Exact formulas unavailable. Issuance-based history and maturity-plus-accrual forecast are hypotheses; neither double counting nor conceptual break in original method is established. Prefer transparent cash GFN and separate accrual cost; forecast actual contractual cash flows, including coupons and new issuance service. Historical orange remains proxy pending coupon and perimeter reconciliation.
## References and verification gates
STN RMD September 2026: https://www.tesourotransparente.gov.br/publicacoes/relatorio-mensal-da-divida-rmd/2026/9
STN factors metadata: https://www.tesourotransparente.gov.br/ckan/dataset/fatores-de-variacao-da-divida-publica-federal
BCB fiscal statistics: https://www.bcb.gov.br/estatisticas/estatisticasfiscais
IMF MTDS analytical tool manual (cash-flow benchmark, not universal IMF definition): https://www.elibrary.imf.org/view/journals/005/2019/002/article-A001-en.xml
Open gates: verify external FX treatment and full coupon coverage in official metadata; reconcile institutional perimeter; validate contractual schedules and backtest. See cash_vs_accrual_instruments.md and STATUS_2026-11-24.md for prior examples and limitations.
