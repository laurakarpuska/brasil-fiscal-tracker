# Cash financing needs versus accrued debt carrying cost

## Definitions
Cash GFN = primary deficit + cash principal and interest payments, on a consistent institutional perimeter. Debt carrying cost = accrued interest during the period. Hybrid proxy = reported gross DPF redemptions + accrued DPF interest + primary deficit. Reported redemptions are not necessarily identical to cash debt service.

## Stylized example
Assume zero primary deficit, no early redemption, and BRL 10 accrued interest in 2026 for each instrument. The LFT was issued at 100, opens 2026 at 130 and reaches 140 at year-end. The coupon bond pays 10 during 2026, assumed equal to accrued interest for simplicity.

| 2026, BRL | LFT matures 2026 | LFT matures 2028 | Coupon bond matures 2028 |
|---|---:|---:|---:|
| Redemption including accumulated remuneration | 140 | 0 | 0 |
| Coupons paid | 0 | 0 | 10 |
| Accrued interest | 10 | 10 | 10 |
| Cash GFN (orange) | 140 | 0 | 10 |
| Carrying cost (green) | 10 | 10 | 10 |
| Hybrid (blue), assuming full cash service coverage | 150 | 10 | 20 |

The hybrid duplicates current-period interest already included in redemption or coupon payments, and adds deferred interest not due in the current period. The difference between the existing empirical hybrid and cash proxies equals accrued interest by construction, not the amount of double counting. Coupon example is conditional on inclusion of coupons in the redemptions series; if omitted, the empirical orange and blue proxies would instead be 0 and 10 for that example. Verify coupon coverage in RMD metadata and reconcile with financial execution before claiming full cash GFN. No change to existing estimates in this note.

LFT and LTN do not pay periodic coupons; NTN-F and conventional NTN-B do. LTN remuneration is implicit in issue discount; NTN-B also has inflation-indexed principal. RMD September 2026 table 2.1 reports LFT 51.58% and LTN 13.55% of DPF, combined 65.13%. Do not generalize all Brazilian or US debt to a single payment structure.

Reference: IMF MTDS Analytical Tool Manual, https://www.elibrary.imf.org/view/journals/005/2019/002/article-A001-en.xml
STN RMD: https://www.tesourotransparente.gov.br/publicacoes/relatorio-mensal-da-divida-rmd/2026/9
