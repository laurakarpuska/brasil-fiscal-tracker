# Audit tasks and reconciliation gates

Snapshot: 10 December 2026 (America/Sao_Paulo). Status values reflect work actually completed.

## Completed in this capture

- [x] Create `december-2026-legislative-audit` branch in both requested repositories; no main branch changes.
- [x] Capture official Senate matter records for PEC 26/2026: 26 linked records, including initial text, two reports, plenary opinion, three amendments and linked procedural requests; separately hash the current matter page, session page and voting register.
- [x] Capture official Câmara amendment index and all 41 EMP PDFs for PL 6.155/2026.
- [x] Capture PL timeline and vote events via Câmara Open Data API.
- [x] Capture PL original, PRLP 1–4, PRLE 1, final approved/transmitted text and the official transmission record.
- [x] Compute SHA256 for each downloaded source record.
- [x] Build first-pass searchable register and article-level original-to-approved comparison for the PL.
- [x] Confirm from the official Senate matter page that PEC was marked ready for plenary consideration. The latest captured 10 Dec session page is suspended and shows first-turn PEC discussion, but no decision; confirm from Câmara timeline that PL was sent to Senate as PL 6.155-A/2026.

## Open — required before calling the audit complete

- [ ] Refresh Senate PEC matter page and session records; enumerate every post-capture report/version, amendment, highlight, vote, withdrawal, decision, final text and promulgation/publication event.
- [ ] Recover all PEC text versions as byte-identical source PDFs and compare article/paragraph/clause, mapping renumbered provisions manually.
- [ ] Build an exhaustive PEC clause-level change register, linking each amendment/destaque to the final decision and final text.
- [ ] Retrieve any PEC explanatory memorandum, supporting technical notes and fiscal estimates not present in the initial avulso; record explicit negative search results if none exist.
- [ ] For PL, compare original bill → each PRLP 1–4 substitute → PRLE 1 → Chamber-approved text → Senate amendments/changes → final enacted text, at paragraph, item and subitem level.
- [ ] Reconcile all 41 EMPs to official plenary outcomes; distinguish accepted, rejected, withdrawn, prejudiced, not voted and text incorporated independently into the substitute.
- [ ] Enumerate all Câmara highlights and Senate highlights from their official indexes; reconcile each request to the decision, including withdrawn/withdrawal requests and separate votes.
- [ ] Inspect every official session transcript, nominal/symbolic vote, procedural order and approved redaction; preserve vote records and identifiers.
- [ ] Compare affected statutes and constitutional provisions with the law in force immediately before each measure; identify commencement, transition, sunset, delegation and enforcement effects.
- [ ] Build package → measure → legislative change database with provision-level text, author, stage, status, affected law, mechanisms, beneficiaries, implications and unresolved questions.
- [ ] Produce paragraph-level redline and manually resolve text-matching ambiguity; check for false positives from renumbering and quoted statutory language.
- [ ] Conduct a second independent pass for omissions and reconcile documents, amendments, highlights, modified provisions, votes and fiscal mechanisms.
- [ ] Quantify 2027–2035 effects only where official data and defensible independent calculations exist. Separate recurring structure, temporary timing, gross revenue, primary balance, cash flow and debt; keep unsupported cells NA.
- [ ] Construct D19 bridges against both current law and the original proposal, identify overlaps with prior laws/forecasts, and report 100% original-commitment denominators only when comparable.
- [ ] Produce reviewed technical report, fiscal bridge and final dashboard after the legal inventory and validation gates close.
- [ ] Check DOU after Senate action/enactment. Current pending-stage snapshot has no applicable promulgation record captured.
- [ ] Only after documentary completion, use media as an omission/question checklist; keep media outside the evidentiary record.

## Current documented gaps

1. The Senate matter page is live; the 26 linked documents and three separate page snapshots are a 10 Dec capture, not proof that no later files exist. At this capture the 10 Dec session page is suspended and shows no PEC vote result. Refresh before any later present-tense status claim.
2. The 41 amendment PDFs are archived, but the current workbook has amendment-level records, not 41 legally resolved paragraph-level changes. The relator's recommendation to reject is not itself the floor disposition.
3. The PL article redline uses extracted PDF text and similarity matching across numbering. Low-score rows and all newly added articles need manual statutory reconciliation; it is not the requested final clause-by-clause redline.
4. We have not calculated fiscal impacts. No amount has been set to zero to fill a gap.
5. DOU and final enacted versions are unavailable in the captured legislative state; check again after further action.
