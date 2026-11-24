# Rodada exploratória — 24/11/2026
Inputs frozen at 23/11, SIGA universe updated 19/11, last fiscal publication September. All values below in R$ billions unless % GDP.
| | October | November |
|---|---:|---:|
| Primary RTN | +51.919 | -15.750 |
| Gross revenue before sharing | 297.159 | 242.048 |
| Effective broad expense + sharing | 245.240 | 257.798 |
| Federal primary 12m/GDP | -0.2763 | -0.2679 |
| Consolidated primary 12m/GDP | -0.4010 | -0.3876 |
| Consolidated nominal 12m/GDP | -9.2923 | -9.3719 |
| Consolidated net debt zero adjustment | 70.0968 | 70.6171 |
| Consolidated net debt FX adjustment | 69.4245 | unavailable |

October raw SIGA = 297.0676 − 242.7773; bridges estimated on Jan–Sep, revenue +0.0912, paid expense +2.4319, effective minus paid +0.0311. Expanding six-month historical test MAE 0.608bn, RMSE 0.692bn; revised data, small sample. Independent aggregate reconstruction, NOT original granular 51.975; granular source files were not recovered. No Ipea or Conof values used.
November projected revenue growth 10.8034%, broad expense growth 8.4749%, August–October matched yoy. Partial observed 35.9382 revenue, 182.9706 broad expense; implied unobserved 206.0189 revenue and 72.3645 broad expense, NOT daily forecast; coverage unverified. RTN component comparisons same month prior year −20.148, 3-month growth −11.820, 6-month growth −12.659. Their 24-month RMSE 39.03, 40.70, 40.31bn, respectively; not a prediction interval or test of SIGA daily method. November GDP projected, October unpublished flows included, November FX absent. No new live acquisition this run.
Reproduce with node siga_short_term/scripts/run_monthly.mjs --config siga_short_term/config/run_2026-11-24.json --out /tmp/siga-run-new. Core calculation executed on actual repository inputs in JavaScript isolate; assertions for October/November, missing FX, training lengths, invalid config, detail reconciliation and synthetic classified input passed. Node filesystem CLI wrapper not executed in this environment. See [methodology](../../../METHODOLOGY.md).
