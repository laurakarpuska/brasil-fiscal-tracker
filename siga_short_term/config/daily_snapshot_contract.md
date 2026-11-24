# Intramonth input contract (v1)
JSON object: as_of (YYYY-MM-DD), target_month (YYYY-MM), min_comparable_months (integer >=6, default 6), history array, targets array. All money nominal BRL millions. Each row:
- rubric_id: stable code with the same fiscal meaning across periods; scope, control and mapping recorded in source.
- month, snapshot_date, data_through: civil month, date captured, and independently verified effective transaction-coverage date. Coverage dates may differ for revenue and expenditure. Only confirmed coverage accepted.
- coverage_confirmed: true only with evidence; not the universe update date alone.
- business_days_remaining: integer remaining banking days after data_through using actual holidays/payment calendar.
- calendar_phase: stable category-specific label encoding position relative to material payments or tax due dates (not just date of month).
- observed_brl_mn: signed cumulative cash flow for the rubric, from the source snapshot. Do not fill missing with zero.
- scale_brl_mn: strictly positive forecast scale available at the historical or current origin, e.g. magnitude of a seasonal prior-year baseline. Provide scale_source and scale_as_of (must precede or equal snapshot).
- source: link/hash/path identifying snapshot and its definitions.
Historical rows additionally require final_brl_mn, final_available_date and final_source for the same concept and scope. Never use final data before that date. A target row has no realized final. Use unique snapshot by rubric/month/date/phase. Matching excludes target and future months and requires final available at origin. For each rubric, keep latest eligible snapshot in each historical month, exact calendar phase and business days remaining. Insufficient history yields null; do not choose zero. Output retrospective forecast errors when enough earlier months exist. This is an estimator of daily remaining execution; mapping, calendar construction, ex-ante scales and source acquisition are upstream and not implemented automatically. For a real run populate a new JSON with actual archives. Header schema and synthetic example are in the test file; synthetic rows are not fiscal data.
Command: node siga_short_term/scripts/estimate_daily_remainder.mjs INPUT.json NEW_OUTPUT.json
