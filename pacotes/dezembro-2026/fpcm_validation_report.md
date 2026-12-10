# FPCM empirical validation — PEC 26/2026
Snapshot: 10 Dec 2026, 12:44 BRT (latest event visible on the official session page). Status: the substitute passed the first turn 68–7 at 12:40, and second-turn voting began at 12:42; no second-turn result or enactment was visible at 12:44.

## Results
The package now contains a provisional 29-row provision matrix, a codebook, a source-coverage manifest, process events, a reproducible calculation module, unit tests, an interactive HTML dashboard, an Excel workbook, and a blinded human-annotation package. These 29 rows are not 29 independent fiscal measures: repeated provision descriptions are linked by component_id and excluded from the index-eligible units; 21 component units are eligible for component-level calculations. Fiscal magnitudes, PV, debt and contingent liabilities remain NA unless established against a comparable baseline.

The first-turn-approved substitute contains both tightening and dilution: the report extends the 1.8% spending cap to all Powers, includes personnel under the debt trigger and tightens the post-trigger base; it reduces the cut to parliamentary amendments from 30% to 10% and removes the Party Fund from that cut. Fundeb allocation clauses were taken out after negotiation. The fund, CIDE digital, PAYGO, precatório timing, governance and non-fiscal measures are retained separately. Final constitutional passage, promulgation and implementation are not claimed.

## Required comparisons
1. Existing law → original proposal: still open. Baseline law and interaction with LC 239 need provision-by-provision legal comparison.
2. Original proposal → each parliamentary version: provision records are started from the official initial text, prior screening list and P.S. 271; amendments and reports are inventoried but not all attachments and lines reconciled.
3. First-turn approved text → implementation: still not applicable before final constitutional approval and promulgation. No implementation record was verified at cutoff.

## Three matrices
A records revenue, spending, primary balance, annual timing, persistence, PV, debt and contingent liabilities.
B records intensity, coverage, rigidity, persistence, enforcement, discretion, exceptions, flexibility and governance.
C records authorship, initiatives, amendments, negotiation, conflict, votes and stages.
Codes include increase, decrease, verified unchanged, unknown and not applicable. Fiscal direction is distinct from intensity. Normative preservation (D19) is distinct from monetary impact. Reinforcement, dilution, new mechanisms and removals are reported side by side. No arbitrary composite score is calculated.

## Literature-method implementation
- Baker, Bloom & Davis: denominator normalization and classification audit adapted to a fixed universe of official events; denominator and missing-value tests implemented. Complete corpus absent, so no time-series rate is released. News-volume normalization does not identify fiscal effort.
- Azzimonti: process conflict separated from outcome. The 52–23 vote is the special-calendar vote; the 68–7 vote approves the substitute in first turn. Neither vote alone identifies political resistance or causal effect. Amendments and vote outcomes are recorded separately; complete proceedings remain open.
- Hassan et al.: policy intensity and fiscal direction are separate fields; no scalar collapses them. Earnings-call risk is not directly transferable to legislative text.
- Romer & Romer: provision-level mechanism and timing recorded; causal motivation requires contextual narrative and cannot be inferred from text summaries alone.
- Ramey: PV requires announcement timing, annual flows, horizon and common discount rate. Code preserves NA for unknown flow; no official bridge or PV is available.
- Amaglobeli et al.: instruments are separated (tax, expenditure, transfer, credit/guarantee and governance); no monetary equivalence is assumed. Missing rates/bases remain NA.
- OBR: common counterfactual, baseline vintage and interactions are prerequisites. Workbook prevents package/component summation; common-costing inputs are absent, so no net total is published.
- Andre et al. and Relatio: mechanism narratives are retained (agent → action → channel), but stated/parsed relations are not treated as causal effects or private beliefs.
- Ludwig et al., Carlson & Dell, Angelopoulos et al.: a blind annotation form and sample are prepared; predictive labels are not human truth. No human validation or corrected prevalence is claimed. After annotations, sampling probabilities and adjudication are needed before inference.

## Index calculation
Fiscal Activism is not computed because the official event denominator is incomplete. Fiscal Consolidation Effort has component-level D19 values for four comparable percentage-cut parameters, but no headline aggregate: annual primary-balance estimates, budget bases for economic weights and full mobilization evidence are missing. Fiscal Resistance is not computed; one merits vote (68–7), withdrawals and prejudiced highlights are observed, but the event/actor corpus is incomplete. Fiscal Delivery is at first-turn approval; second-turn voting was underway at 12:44, with final approval, promulgation, effectiveness, implementation and realization still unverified. Complementary outputs for preservation, gross strengthening/dilution, net transformation, innovation and institutional change remain separate.

The code implements D19 without requiring % of GDP when the same parameter and nonzero denominator are comparable; signed positive/negative/net/gross components with coverage and no silent renormalization; fixed parent weights under component splitting; and PV only with complete supplied annual flows. Four observed parameters have D19 preservation of 33.3%, 0%, 100% and 100%. Their equal-component mean is 58.3% as a sensitivity, with 4/21 (19.0%) D19-parameter coverage in the provisional eligible-unit register; it is not a headline index or a fiscal saving. Base-weighted mean remains NA. A nonzero-baseline example gives D19=60% versus x/p=90%; missing values retain their fixed weights, and splitting a parent without preserving its weight changes a toy aggregate from 50% to 33.3%. Eleven unit tests assert the calculation invariants, including the 60% versus 90% denominator distinction, fixed-weight granularity and missing-data coverage; they do not validate underlying documentary classifications.

## Human validation
The sample is blinded to model labels and index results. The annotation interface shows proposal/report synopsis, source and fields for direction, magnitude, institutional scope, rigidity, persistence, mechanism, confidence and rationale. It is prepared for Laura, not annotated; independent AI labels are not ground truth.

## Documentary/access limits
The Senate matter page listed three reports, four amendments, 17 requests and one other item. This pass read the original PEC and P.S. 271 and captured session events through 12:44 BRT; it did not retrieve every attachment, disposition, redline version or roll call. First turn was approved at 12:40; second turn began at 12:42. Therefore the exhaustive redline, final text, implementation, historical expansion and complete fiscal bridge remain open. No missing value was fabricated or replaced with zero.

## Official sources
- Senate matter page and document inventory: https://www25.senado.leg.br/pt_BR/web/atividade/materias/-/materia/176820
- Initial PEC: https://legis.senado.gov.br/sdleg-getter/documento/download/6aebea91-9b5a-4fda-b34d-5ebd1ff7724f
- Session log with first-turn result and P.S. 272/2026 second-turn drafting: https://www25.senado.leg.br/pt_BR/web/atividade/sessao-plenaria/-/pauta/608446
- P.S. 271/2026: https://legis.senado.gov.br/sdleg-getter/documento/download/e03b5494-be11-4318-a094-d9ce31f2cb9c
- Senate news, 10 Dec: https://www12.senado.leg.br/noticias/materias/2026/12/10/votacao-da-pec-do-ajuste-fiscal-deve-ser-retomada-as-10h-desta-quinta-feira
- Roll calls: https://www25.senado.leg.br/pt_BR/web/atividade/sessao-plenaria/-/pauta/608446
