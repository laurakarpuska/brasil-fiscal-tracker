# Nominal cash payment convention — 2026-11-23
Supersedes the classification used in the preliminary PAF-based scenario in README; that scenario is not a forecast under this convention.

Interest = real interest and charges + monetary adjustment associated with payments. Amortization = principal excluding monetary adjustment. Never add monetary adjustment twice. BCB accrual interest remains separate: 9.3%/9.4% GDP, primary deficits 0.4%/0.6%, nominal deficits 9.7%/10.0% for 2026/27. Primary consolidated is provisional proxy for central government.

Source: ../data/inputs/diagnostico_ploa2026.csv (PLOA 2026 original, volume III PDF p.50). GDP proxy 13667.1 BRL bn (IFI). Three perimeter scenarios:
- Market domestic + external: principal 1324.288194897, nominal interest 822.019815337, total service 2146.308010234. GFN including primary 54.6684 = 2200.976410234 (16.10% GDP).
- Market plus BCB interest, excluding BCB principal rollover: interest 1107.057006969, principal 1324.288194897, GFN 2486.013601866 (18.19% GDP). Verify whether all BCB interest is cash settled.
- All including BCB principal: principal 1715.562981154, interest 1107.057006969, GFN 2877.288388123 (21.05% GDP). Not market funding need.

The middle scenario is a plausible explanation of the previous chart near 19%, not proof of its methodology. No calibration to chart. Original PLOA is not actual execution. 2027 GND6 2658.8 and GND2 826.2 BRL bn cannot be split into market principal and nominal interest without BCB principal and monetary adjustment data. Leave 2027 missing rather than extrapolate an unverified split. Next: obtain updated cash execution, detailed 2027 budget and security maturity schedule; reconcile calendar and accounting conventions. No new execution data retrieved in this commit.
