# Validation, limitations and change log

Updated December 21, 2026. This repository contains the revised four-page executive summary, corrected provenance, original cleaned inputs, latest analysis script and supplied results.

## Verification completed

Run `python scripts/validate_analysis.py` to repeat the independent validation from the included cleaned inputs. This command ran successfully in Python 3.12.16 with pandas 2.2.3 and NumPy 2.3.5.

- Checked unique, complete county-year keys: Lyme disease 2,304 records (72 counties × 1991–2022), precipitation 2,520 records (72 counties × 1991–2025). All three sources contain matching county FIPS; the 720-row study panel has no missing values.
- Recalculated the annual Lyme descriptive statistics and counts and annual precipitation mean/median and matched the supplied CSVs.
- Reconstructed the entire merged county-year table, including one-year precipitation lag and log(1 + incidence); it matches the supplied merged table.
- Recalculated crude and log-transformed Pearson correlations (−0.067664 and −0.080106).
- Refit all five OLS specifications independently using NumPy, verifying coefficients, R², adjusted R², and county-clustered precipitation p-values with finite-sample correction and normal-reference inference. All matched the supplied model comparison within numeric tolerance. The two-way model p-value is 0.00535990; the R² gain is 0.365767 percentage points.
- Reconstructed county mean annual incidence from the merged panel and matched the supplied county-level model results. Verified forest coverage calculation, OLS predictions, log-scale residuals, externally studentized residuals, and all five flagged counties. Forest model R² = 0.519959, Pearson r = 0.721082.
- Both adapted research scripts and validation scripts passed Python syntax compilation. Figure/table numbering, including the untransformed and log-transformed forest plots, was checked against the revised report. Current output PDFs supplied by the author have been placed alongside PNG display conversions for use in the README.
- - On December 21, 2026, the author successfully executed
  `scripts/Project_explore.py` and
  `scripts/validate_analysis.py` in Spyder using a
  freshly downloaded copy of the GitHub repository.
  The primary analysis reproduced the original reported
  correlations, forest regression statistics, predicted
  log incidence values, and studentized residuals for
  all five flagged counties.

**Important distinction:** No simulated data were used.
Numerical results were independently recalculated from
the original cleaned datasets using supplemental
AI-generated validation code. The primary statsmodels
analysis script and independent validation script were
subsequently executed successfully by the author in
Spyder on December 21, 2026.

Live source retrieval was not repeated, so current
upstream responses and the acquisition workflow have
not been revalidated. The requirements file lists
direct dependencies without pinning exact versions.
The saved PNGs were converted from the author's
exported PDFs. Confidence bands may vary between
executions because the original plotting code does
not set a random seed.

## Remaining limitations and next steps

| Issue | Effect / next action |
| --- | --- |
| Live data retrieval not run | Confirm endpoint availability, schemas, ArcGIS transfer limits/pagination, and the dated NOAA file; compare any refreshed datasets to the preserved original snapshots. |
| Surveillance | Periods differ in case definitions and surveillance; first-non-null grouping and sum conventions are unchanged. Raw source records were not independently investigated. |
| Study design | This ecological analysis does not establish individual risk or causality. The residual threshold is exploratory; spatial dependence, nonlinearity and confounding may affect interpretation. |
| Dependency versions | The primary analysis and independent validation scripts executed successfully in the author's Python environment. Exact dependency versions have not been pinned. |

## Changes to repository copies

- Replaced the working analysis script with the author's latest revision (including the untransformed forest plot and correlation); original submitted script and latest unmodified script are retained in `scripts/original/`. Only repository-relative paths, missing-file guard, reproduced output folders and numbered comments were adapted. No statistical formulas or modeling choices were altered.
- Added original cleaned Lyme and precipitation data, saved merged results, annual Lyme statistics and precipitation summary. Preserved all three cleaned input snapshots in `data/source/` so new acquisition cannot overwrite historical copies.
- Corrected provenance to reflect actual NOAA coverage (1991–2025; 2011–2020 lagged predictors), original retrieval dates preserved. Revised summary numbers figures and tables independently and includes both forest plots. Earlier report and provenance versions are available through the repository's commit history.
- The latest author-exported county-level CSV omits the redundant index and was checked against the previous results. All values match within numeric tolerance.
- Retained descriptive filenames for embedded PNGs and exported PDFs. Figure and table numbering is assigned independently within the executive summary.
- Added supplemental AI-generated validation scripts
  to independently verify the numerical research
  results. The author subsequently confirmed successful
  execution of the primary analysis and independent
  validation scripts.
