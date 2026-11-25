# Handoff — September 2026 vintage
Clone the repository and enter PAF/cash_financing_needs/replication/orange_validation.
Install pandas==2.2.3 and matplotlib==3.10.8 in a Python 3.10+ virtual environment.
Copy the four original files from the separately supplied brazil_gfn_handoff.zip, orange_validation/inputs/, into inputs/ (do not overwrite opening_maturity_shares.csv).
Run:
```
python run.py
python reproduce_email.py
```
Outputs: historical cash series, budget reconciliation, three-series chart, email table and provisional LatAm breakdown. The new GitHub presentation runner contains numerical assertions; it has not yet been independently executed from a clean GitHub clone. The separate ZIP contains the original presentation runner and raw inputs plus frozen audit CSVs; tested in a fresh temporary directory, presentation_table.csv byte-identical to the email table. Raw files are not yet committed to GitHub (connector supports UTF-8 text only). This is frozen-vintage replication, not automated live ingestion. Forecast and deferred interest remain scenarios; 2025 interest classification and 2026 PAF-share split provisional. See README.md and presentation_2026-11-25.md. Do not claim full GitHub-only handoff until raw files and clean-clone test are completed.