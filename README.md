# Environmental Factors and Lyme Disease Incidence in Wisconsin

**Jennifer Hans | Independent research project | December 2026**

This county-level epidemiological study investigates whether environmental factors help explain variation in reported Lyme disease incidence across Wisconsin. It combines government surveillance, precipitation and forest inventory data using Python, reproducible data-processing workflows and statistical modeling.

[Read the executive summary (PDF)](report/Executive_Summary.pdf) · [Data provenance (PDF)](documentation/data_provenance_Lyme.pdf) · [Data dictionary](documentation/data_dictionary.md) · [Validation and limitations](documentation/reproducibility.md)

## Research questions

- How have reported Lyme disease cases and county-level incidence changed over time?
- Is annual precipitation in the preceding year associated with reported incidence?
- Does county forest coverage explain geographic variation in mean incidence, and which counties depart from the fitted relationship?

## Data and study design

| Source | Measure | Coverage and role |
| --- | --- | --- |
| [Wisconsin DHS Environmental Public Health Tracking](https://www.dhs.wisconsin.gov/epht/data-details.htm) | Reported cases; crude rates per 100,000 residents | 72 counties, 1991–2022; environmental study 2012–2021 |
| [NOAA NCEI nClimDiv](https://www.ncei.noaa.gov/access/monitoring/climate-at-a-glance/) | Monthly county precipitation in inches | 72 counties, 1991–2025; annual totals for 2011–2020 as predictors of incidence in 2012–2021 |
| [USDA Forest Service Forest Inventory and Analysis](https://research.fs.usda.gov/programs/fia) | Forest land acres / sampled land and water acres × 100 | 2017 county estimates, used as a representative cross-sectional measure |

The verified merged dataset contains 720 county-year observations in the ten-year environmental study. Changes in surveillance in 2008, 2012 and 2022 make the full historical series unsuitable for direct comparisons without qualification. During 2012–2021, county counts exclude additional cases estimated at the state level. County totals therefore are not necessarily statewide estimated totals.

## Selected findings

### 1. Historical trends and surveillance

The report records 439 reported county cases in 1991, 3,693 in 2011, 1,930 in 2012 and 5,327 in 2022. Changes in surveillance contribute to discontinuities; these are not evidence of equivalent changes in true disease risk.

![Annual reported Lyme disease cases with surveillance changes marked](figures/annual_cases.png)

[View mean and median county incidence by year](figures/annual_mean_median_incidence.png).

### 2. Prior-year precipitation explains little additional variation

Independent recalculation confirms pooled Pearson correlations of −0.068 for crude incidence and −0.080 for log-transformed incidence. Five OLS model specifications used log(1 + crude incidence), with standard errors clustered by county. The five models were independently refitted and match the saved comparison:

| Model | R² | Adjusted R² | Precipitation coefficient | p-value |
| --- | ---: | ---: | ---: | ---: |
| Precipitation only | 0.0064 | 0.0050 | −0.0170 | 0.0323 |
| County fixed effects + precipitation | 0.6895 | 0.6550 | −0.0076 | 0.1681 |
| Year fixed effects + precipitation | 0.0468 | 0.0333 | −0.0071 | 0.6603 |
| County and year fixed effects + precipitation | 0.7384 | 0.7052 | 0.0228 | 0.0054 |
| County and year without precipitation | 0.7347 | 0.7015 | — | — |

Adding precipitation to the county-and-year model increased R² from 73.47% to 73.84%, or approximately **0.37 percentage points**. Although the coefficient was statistically significant in the two-way model, annual precipitation added little explanatory value. The change in sign across specifications underscores the importance of accounting for geography and time.

![Scatterplot of incidence and prior-year annual precipitation across county-years](figures/prior_year_precipitation.png)

[Full regression model comparison (CSV)](results/regression_model_comparison.csv)

### 3. Forest coverage shows a stronger geographic association

County mean annual incidence over 2012–2021 was compared with 2017 forest coverage. The linear model of log(1 + mean incidence) versus forest coverage had a Pearson correlation of **0.721** and R² of **0.520** across 72 counties. These values were recalculated from the supplied original county-year data and forest-model outputs. The scatterplot suggests that a straight line may not fully capture the relationship.

![County mean incidence versus forest coverage](figures/mean_incidence_forest.png)

![Log-transformed county mean incidence versus forest coverage with fitted line](figures/log_mean_incidence_forest.png)

Externally studentized residuals beyond ±2 identified five counties for further investigation:

| County | Forest coverage (%) | Mean incidence per 100,000 | Studentized residual |
| --- | ---: | ---: | ---: |
| Sheboygan | 24.19 | 4.85 | −2.62 |
| Iron | 85.33 | 37.64 | −2.36 |
| Milwaukee | 7.53 | 4.21 | −2.06 |
| Rock | 15.10 | 5.50 | −2.03 |
| Marquette | 45.98 | 232.48 | 2.18 |

These are exploratory model departures, not evidence of anomalous individual risk or a causal effect. They may reflect other factors, reporting differences or model misspecification.

[County-level model results (CSV)](results/county_mean_incidence_forest.csv) · [Flagged counties (CSV)](results/unusual_counties.csv)

## Analytical workflow

1. Retrieve source data via ArcGIS REST queries and NOAA fixed-width files.
2. Clean source fields, standardize county FIPS identifiers, and calculate annual and March–May precipitation totals.
3. Restrict the analysis to 2012–2021; sort by county and year before constructing the one-year precipitation lag.
4. Join county-year datasets with one-to-one merge validation.
5. Examine pooled correlations, log-transform incidence and compare county/year fixed-effects OLS models with county-clustered standard errors.
6. Aggregate mean incidence by county, join 2017 forest coverage, fit a cross-sectional OLS model and examine externally studentized residuals.
7. Document data lineage and reporting limitations, visualize patterns and communicate results.

## Repository structure

| Directory | Contents |
| --- | --- |
| [scripts/](scripts/) | Data acquisition and analysis scripts with repository-relative paths; unmodified originals in `scripts/original/` |
| [data/](data/) | Original cleaned Lyme, precipitation and forest datasets; preserved originals in `data/source/` |
| [documentation/](documentation/) | Provenance, data dictionary, validation notes and change log |
| [figures/](figures/) | Current author-exported figures in PDF and PNG formats |
| [results/](results/) | Statistical analysis results in CSV format and research tables in PDF and PNG formats |
| [report/](report/) | Final four-page executive summary documenting research findings and methodology |

## Reproduce the analysis

Python and the dependencies in [requirements.txt](requirements.txt) are required. From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1` instead of the second command.

**Option A — use the original cleaned inputs (recommended).** All three original cleaned inputs are already included in `data/`. Run the analysis directly using these files; byte-for-byte snapshots are retained in `data/source/`.

**Option B — retrieve the data again.** Internet access is required. The following command writes fresh CSVs to `data/`, including a refreshed forest dataset. The supplied original snapshots remain in `data/source/`.

```bash
python scripts/project_gather_data.py
```

The NOAA URL refers to a dated file in a current-data directory and may no longer resolve. DHS/USDA queries may return revised data; compare with the documented snapshots before interpreting differences.

To regenerate the analysis from the included inputs:

```bash
python scripts/Project_explore.py
```

The scripts resolve paths relative to the repository, rather than your working directory. New tables and figures are written to `results/reproduced/` and `figures/reproduced/`, leaving supplied results intact. On macOS/Linux use `MPLBACKEND=Agg python scripts/Project_explore.py` for noninteractive execution.

To independently recalculate and validate all saved numerical analysis outputs (NumPy and pandas):

```bash
python scripts/validate_analysis.py
```

**Reproducibility status:** 
On December 21, 2026, the
author successfully executed both the primary analysis
script and the independent validation script in Spyder
using a freshly downloaded copy of the GitHub repository
and the included cleaned datasets. Comparison with the
original analysis confirmed matching correlation
coefficients, forest regression statistics, predicted
log incidence values, and studentized residuals for all
five flagged counties. Independent numerical validation
also confirmed the five precipitation regression models.
Live data retrieval has not been revalidated. See
[validation notes](documentation/reproducibility.md)
for details and remaining limitations.

## Limitations and future work

This ecological study examines reported county-level incidence, not individual risk, and does not establish causation. Surveillance, population characteristics, exposure and reporting may differ by county and year. Annual precipitation may obscure seasonal effects; forest coverage is a single-year proxy and does not measure forest edge or human exposure. The forest linear model does not address spatial dependence or potential nonlinearities. Future work includes quadratic models, geographic mapping, spatial residual analysis and additional environmental and demographic variables.

## Sources and attribution

Data: Wisconsin DHS Environmental Public Health Tracking, NOAA National Centers for Environmental Information, and USDA Forest Service Forest Inventory and Analysis. See the [updated provenance record](documentation/data_provenance_Lyme.pdf) for exact endpoint URLs, retrieval dates, and use terms. DHS and NOAA data were retrieved December 7, 2026; FIA data were retrieved December 14, 2026 (2017 reference year). Provider attribution is retained; no new license is assigned by this package.

**Author:** Jennifer Hans, MS Mathematical Sciences. This project combines a background in epidemiological research and statistical analysis with graduate data science studies. Technical focus: Python, pandas, NumPy, REST APIs, data integration, statsmodels, visualization, data provenance and research communication.

## Code authorship and AI assistance
The research questions, data acquisition, statistical
methodology, original Python analysis scripts,
interpretation of results, and executive summary were
developed by Jennifer Hans.

ChatGPT assisted with repository organization,
documentation, file path modifications, and preparation
of the project for reproducibility.

The supplemental scripts `validate_analysis.py` and
`validate_saved_results.py` were generated by ChatGPT
to independently verify numerical results. These
scripts are separate from the original research
methodology.

The author subsequently verified the execution of the
updated primary analysis and independent validation
scripts using the downloaded repository.
