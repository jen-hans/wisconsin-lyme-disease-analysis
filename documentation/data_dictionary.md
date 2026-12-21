# Data dictionary

Field names follow the supplied Python scripts and CSV headers. The cleaned inputs and saved results are present and their schemas were inspected. Units and definitions for the research variables follow the supplied provenance record.

## Lyme surveillance input — data/lyme_clean.csv (observed)

| Field | Type | Meaning |
| --- | --- | --- |
| fips | string | County Federal Information Processing Standards identifier; preserve as text |
| county | string | County name |
| year | integer | Reporting year |
| crude_rate | numeric | Reported Lyme disease incidence per 100,000 residents |
| count_total | numeric | Total reported county cases |
| count_confirmed | numeric | Confirmed reported cases; categories vary with surveillance |
| count_probable | numeric | Probable reported cases; categories vary with surveillance |

The acquisition script groups source records by FIPS, county and year using first non-null values, drops objectid/topic/sub_topic, and lowercases field names. Other source fields may be retained. The cleaned Lyme CSV contains these seven columns with no missing values; raw endpoint schema and missingness were not independently checked.

## Precipitation input — data/precip_wi.csv (observed)

| Field | Type | Meaning |
| --- | --- | --- |
| state_code | string | NOAA climate division state identifier (47 = Wisconsin) |
| county_code | string | Three-digit county identifier |
| element | source code | NOAA element code from fixed-width record |
| year | integer | Calendar year |
| jan, feb, mar, apr, may, jun, jul, aug, sep, oct, nov, dec | numeric | Monthly precipitation, inches; −9.99 replaced with missing |
| fips | string | Wisconsin state FIPS prefix 55 + county code |
| annual_precip | numeric | Sum of all 12 monthly totals; missing if any month missing |
| spring_precip | numeric | Sum of March–May precipitation; missing if any of these months missing |

## Forest input — data/forest_wi.csv (observed)

72 county rows. The source archive includes earlier `forest_df.csv` with original field names.

| Field | Type | Meaning |
| --- | --- | --- |
| fips / state_cnty_fips | string | Five-digit state/county identifier |
| county / cnty_name | string | County name |
| state_fips, cnty_fips | string identifiers | State and county components |
| state_name | string | State name |
| objectid | integer | Source feature ID |
| total_acres / sampledlandwater_acres | numeric | Sampled land and water area in acres (denominator) |
| forest_acres / foresland_acres | numeric | Forest land area in acres (numerator) |
| percent_forested | numeric | Forest acres divided by total acres × 100 |
| forest_percent | numeric | Duplicate percentage in supplied cleaned export, equal to percent_forested; unused |

Other fields are retained source attributes, not used in the models. `timberland_acres` is timberland acreage; fields named `*err` are provider error fields (consult source metadata for exact definitions); `netmerchbolelivetrees_cbft`, `avggrowthmerchbole_cbft`, `avgmortmerchbole_cbft`, `avgremovalmerchbole_cbft`, `netmerchbolegrowstock_cbft`, `netsawlogvolsawtmbr_brdft`, `abovegrdbiomasstrees_shrtton`, `abovegrdcarbontrees_shrtton`, `totalcarbon_shrtton` are provider inventory metrics; suffixes encode cubic feet, board feet or short tons. `crc_value`, `st_area(shape)`, and `st_perimeter(shape)` are retained source fields; their precise definitions/units have not been verified.

## County-year merged output — results/lyme_climate.csv (observed)

Includes Lyme and precipitation input fields plus:

| Field | Type | Meaning |
| --- | --- | --- |
| prior_year_precip | numeric | Previous row's annual precipitation within county sorted by year; valid one-year lag assumes consecutive years |
| log_crude_rate | numeric | Natural log(1 + crude_rate) |

## Annual summary — results/annual_lyme_statistics.csv (observed)

| Field | Meaning |
| --- | --- |
| year | Reporting year (index) |
| count, mean, std, min, 25%, 50%, 75%, max | Descriptive statistics of county crude_rate; 50% is median |
| total_cases, confirmed_cases, probable_cases | Sum of corresponding county counts |

## Regression comparison — results/regression_model_comparison.csv (observed)

| Field | Meaning |
| --- | --- |
| Model | Human-readable OLS specification |
| Precipitation Coefficient | Slope on prior_year_precip, change in log(1 + crude rate) per inch |
| P-value | County-clustered inference for precipitation coefficient |
| R-squared | In-sample coefficient of determination |
| Adjusted R-squared | R² adjusted for model complexity |

Coefficient and p-value are missing by design for the model without precipitation.

## County forest analysis — results/county_mean_incidence_forest.csv and unusual_counties.csv (observed)

| Field | Meaning |
| --- | --- |
| fips, county | County identifier and name |
| mean_incidence | Mean annual crude incidence per 100,000 over 2012–2021 |
| percent_forested | 2017 forest coverage (%) |
| log_mean_incidence | Natural log(1 + mean_incidence) |
| predicted_log_incidence | Fitted linear regression value on log scale |
| residual | Observed minus fitted log mean incidence |
| studentized_residual | Externally studentized residual; absolute value > 2 flags unusual counties |

The current county-level CSV omits the unnecessary index, matching the updated analysis script. The earlier indexed file is archived in results/original/. The unusual-counties CSV omits the index. No values have been changed.

## Annual precipitation summary — results/annual_precip_statistics.csv (observed)

| Field | Meaning |
| --- | --- |
| year | Calendar year, 1991–2025 |
| mean | Mean county annual precipitation (inches) |
| median | Median county annual precipitation (inches) |
