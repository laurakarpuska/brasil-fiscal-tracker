# Weekly fiscal nowcast: validation protocol

Status: V1 exploratory only; certification suspended. Objective: minimize expected monthly RTN forecast loss conditional on information actually available at each weekly forecast origin.

## Audit findings
- V1 chooses target rubrics using full-month presence (future-dependent selection).
- Revised CGU launch-date records and revised RTN history are not historical publication vintages.
- V1 compares calendar days rather than statutory payment dates; February day 28 can be month-end while other months have days remaining.
- M3 is a separate cumulative-surprise regression at each cut, not a sequential innovation model.
- Fixed ridge penalty 0.1 is unvalidated; V1 profile fallback and shrinkage are arbitrary.
- Balanced sample and common rubric intersection are selected ex post; use a fixed ex ante rubric universe and report missingness.
- Aggregate M1 errors and week-4 deterioration require reconciliation of units, signed postings, coverage, date semantics and calendar before model selection.

## Required architecture
1. Fixed rubric universe; explicit missing vs zero; signed cash flow reconciliation and source hashes.
2. Forecast origin is an actual timestamp; separate transaction date, publication date and acquisition timestamp. Never equate these.
3. Physically separate target outcomes from forecast inputs. Training RTN labels must have publication timestamp <= origin. For reconstructed experiments use conservative m-2 proxy, explicitly not real-time.
4. Construct historical profiles using only completed available months, align statutory due dates, holidays and remaining business days. Separate extraordinary events known at origin.
5. Compare seasonal prior, profile ratio, additive remainder, and regularized news regression. Tune only in nested chronological training; preserve final untouched prospective sample. Existing 2024–26 sample already inspected, cannot be called untouched.
6. Freeze every forecast with origin, coverage, input hashes, model version and rubric contributions. Score separately after publication.
7. Tests: perturb current and future labels; append future postings; remove all post-cut records; require identical predictions. Check fixed rubric set, units, signed sums, missingness, chronological splits, and baseline reproducibility.
8. Report paired MAE/RMSE/bias by horizon and month, uncertainty via month-block resampling, and revisions by rubric. Do not require mechanically monotone realized MAE; evaluate expected information gains and sampling uncertainty.
9. Extend to transfers and expenditure separately before claiming primary-balance forecast.

No claim that V1 passes these gates. No genuine historical real-time backtest without original snapshots or documented publication histories. Existing archived predictions remain immutable.
