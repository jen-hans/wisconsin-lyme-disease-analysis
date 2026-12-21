# AI-generated supplemental validation script.
# Developed using ChatGPT to independently verify
# the numerical results of Jennifer Hans's research.
# Not part of the author's original analysis code.
"""Independently recalculate the saved analysis using the supplied data.

Uses NumPy/Pandas, not the primary statsmodels script. Clustered covariance
uses the finite-sample correction and normal-reference inference of the
original statsmodels clustered OLS models.
"""
from pathlib import Path
from math import erfc, sqrt

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
data = ROOT / "data"
results = ROOT / "results"

lyme = pd.read_csv(data / "lyme_clean.csv", dtype={"fips": str})
precip = pd.read_csv(data / "precip_wi.csv", dtype={"fips": str})
forest = pd.read_csv(data / "forest_wi.csv", dtype={"fips": str})
for frame, start, stop in [(lyme, 1991, 2022), (precip, 1991, 2025)]:
    assert not frame.duplicated(["fips", "year"]).any()
    assert frame["fips"].nunique() == 72
    assert set(frame["year"]) == set(range(start, stop+1))
    assert (frame.groupby("year").size() == 72).all()
assert (lyme["crude_rate"] >= 0).all()
assert set(lyme["fips"]) == set(precip["fips"]) == set(forest["fips"])
print("Full county-year input coverage verified")

# Original annual statistics and precipitation summary.
annual = lyme.groupby("year")["crude_rate"].describe()
for category in ["total", "confirmed", "probable"]:
    annual[category + "_cases"] = lyme.groupby("year")["count_" + category].sum()
saved_annual = pd.read_csv(results / "annual_lyme_statistics.csv", index_col="year")
pd.testing.assert_frame_equal(annual, saved_annual, check_dtype=False, atol=1e-9)
annual_precip = precip.groupby("year")["annual_precip"].agg(["mean", "median"])
pd.testing.assert_frame_equal(annual_precip, pd.read_csv(
    results / "annual_precip_statistics.csv", index_col="year"), check_dtype=False, atol=1e-9)
print("Annual counts and summary statistics match")

# Original county-year merge and lag.
precip_study = precip[precip["year"].between(2011, 2021)].copy()
precip_study = precip_study.sort_values(["fips", "year"])
precip_study["prior_year_precip"] = precip_study.groupby("fips")["annual_precip"].shift(1)
panel = lyme[lyme["year"].between(2012, 2021)].merge(
    precip_study, on=["fips", "year"], how="left", validate="one_to_one")
panel["log_crude_rate"] = np.log1p(panel["crude_rate"])
assert len(panel) == 720 and not panel.isna().any().any()
saved = pd.read_csv(results / "lyme_climate.csv", dtype={"fips": str})
pd.testing.assert_frame_equal(panel, saved, check_dtype=False, atol=1e-9)
print("720-row merged panel, lag and transformation match")
print("Pearson crude/log:", panel["prior_year_precip"].corr(panel["crude_rate"]),
      panel["prior_year_precip"].corr(panel["log_crude_rate"]))

# Independent OLS and county-clustered sandwich covariance.
y = panel["log_crude_rate"].to_numpy()
x = panel["prior_year_precip"].to_numpy()
county = pd.get_dummies(panel["county"], drop_first=True, dtype=float).to_numpy()
year = pd.get_dummies(panel["year"], drop_first=True, dtype=float).to_numpy()
groups = panel["county"].to_numpy()
saved_models = pd.read_csv(results / "regression_model_comparison.csv").set_index("Model")
for name, components, has_precip in [
    ("Precipitation Only", [x], True),
    ("County Fixed Effects", [x, county], True),
    ("Year Fixed Effects", [x, year], True),
    ("County and Year Fixed Effects", [x, county, year], True),
    ("County and Year Without Precipitation", [county, year], False),
]:
    X = np.column_stack([np.ones(len(y)), *components])
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    resid = y - X @ beta
    n, k = X.shape
    r2 = 1 - (resid @ resid) / np.sum((y-y.mean())**2)
    adjusted = 1 - (1-r2)*(n-1)/(n-k)
    values = [r2, adjusted]
    keys = ["R-squared", "Adjusted R-squared"]
    if has_precip:
        scores = np.vstack([X[groups == g].T @ resid[groups == g] for g in np.unique(groups)])
        bread = np.linalg.inv(X.T @ X)
        G = len(scores)
        cov = (G/(G-1))*((n-1)/(n-k))*bread @ (scores.T @ scores) @ bread
        p_value = erfc(abs(beta[1]/sqrt(cov[1, 1]))/sqrt(2))
        keys += ["Precipitation Coefficient", "P-value"]
        values += [beta[1], p_value]
    np.testing.assert_allclose(values, saved_models.loc[name, keys].to_numpy(dtype=float),
                               rtol=1e-8, atol=1e-10)
    print(f"{name}: R²={r2:.8f}" + (f", p={p_value:.8f}" if has_precip else ""))

# Verify the forest outcomes are based on the same original county-year panel.
county_mean = panel.groupby(["fips", "county"], as_index=False)["crude_rate"].mean()
county_mean = county_mean.rename(columns={"crude_rate": "mean_incidence"})
archived = pd.read_csv(results / "county_mean_incidence_forest.csv", dtype={"fips": str})
joined = county_mean.merge(archived[["fips","county","mean_incidence"]], on=["fips","county"],
                          validate="one_to_one")
np.testing.assert_allclose(joined["mean_incidence_x"], joined["mean_incidence_y"])
print("County mean incidence matches the saved forest analysis")

# The existing independent forest checker validates regression and residuals.
import runpy
runpy.run_path(str(ROOT / "scripts/validate_saved_results.py"))
print("Independent validation of all saved numerical analysis outputs passed.")
