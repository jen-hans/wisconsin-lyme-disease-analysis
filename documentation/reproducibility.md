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
- Both adapted research scripts and validation scripts passed Python syntax compilation. Figure/table numbering, including the untransformed and log-transformed forest plots, was checked against the revised report. Current output PDFs supplied by the author have been placed alongside new PNG display conversions; earlier PDF and WebP files remain archived.

**Important distinction:** no simulated data were used. The numerical analysis was reproduced using independent calculations on the original cleaned inputs. The primary statsmodels script was not executed end to end because statsmodels is unavailable in the validation environment and could not be installed. Requests was also unavailable. Live source retrieval was not attempted, so the acquisition workflow and current upstream responses remain unverified. Original dependency versions were not provided; the requirements file lists direct dependencies without claiming to pin the original environment. Run the primary script in a fresh environment with the dependencies installed to validate execution and regenerate its figures. The saved PNGs were converted directly from the author’s latest exported PDFs, rather than regenerated in the validation environment; confidence bands can vary because the original plotting code does not set a random seed.

## Remaining limitations and next steps

| Issue | Effect / next action |
| --- | --- |
| Live data retrieval not run | Confirm endpoint availability, schemas, ArcGIS transfer limits/pagination, and the dated NOAA file; compare any refreshed datasets to the preserved original snapshots. |
| Surveillance | Periods differ in case definitions and surveillance; first-non-null grouping and sum conventions are unchanged. Raw source records were not independently investigated. |
| Study design | This ecological analysis does not establish individual risk or causality. The residual threshold is exploratory; spatial dependence, nonlinearity and confounding may affect interpretation. |
| Primary script and dependencies | Install all direct dependencies, execute the primary script in a fresh environment and record exact versions. The independent validation is not a test of its runtime behavior. |

## Changes to repository copies

- Replaced the working analysis script with the author's latest revision (including the untransformed forest plot and correlation); original submitted script and latest unmodified script are retained in `scripts/original/`. Only repository-relative paths, missing-file guard, reproduced output folders and numbered comments were adapted. No statistical formulas or modeling choices were altered.
- Added original cleaned Lyme and precipitation data, saved merged results, annual Lyme statistics and precipitation summary. Preserved all three cleaned input snapshots in `data/source/` so new acquisition cannot overwrite historical copies.
- Corrected provenance to reflect actual NOAA coverage (1991–2025; 2011–2020 lagged predictors), original retrieval dates preserved. Revised summary numbers figures and tables independently and includes both forest plots. Older report and provenance copies are explicitly archived.
- The latest author-exported county-level CSV omits the redundant index and was checked against the previous results. All values match within numeric tolerance; the earlier indexed file is archived under results/original/.
- Retained descriptive figure names for embedded PNGs. The seven current author-exported PDFs use unnumbered descriptive filenames. Standalone older files remain in original/ for traceability; their historical figure numbers do not apply to the revised report.
- Added independent validation of the entire numerical workflow. No GitHub publication was performed.
