# AI-generated supplemental validation script.
# Developed using ChatGPT to independently verify
# the numerical results of Jennifer Hans's research.
# Not part of the author's original analysis code.

"""Validate the supplied saved forest-model outputs without fetching data."""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

county = pd.read_csv(ROOT / "results/county_mean_incidence_forest.csv",
                     dtype={"fips": str})
forest = pd.read_csv(ROOT / "data/source/forest_wi.csv", dtype={"fips": str})
flagged = pd.read_csv(ROOT / "results/unusual_counties.csv", dtype={"fips": str})
models = pd.read_csv(ROOT / "results/regression_model_comparison.csv")

assert len(county) == len(forest) == 72
assert county["fips"].is_unique and forest["fips"].is_unique
assert set(county["fips"]) == set(forest["fips"])
np.testing.assert_allclose(forest["percent_forested"],
                           100 * forest["forest_acres"] / forest["total_acres"])
joined = county.merge(forest[["fips", "percent_forested"]], on="fips",
                      validate="one_to_one")
np.testing.assert_allclose(joined["percent_forested_x"], joined["percent_forested_y"])

# Independent OLS calculation of the original intercept-plus-slope model.
x = county["percent_forested"].to_numpy()
y = np.log1p(county["mean_incidence"].to_numpy())
X = np.column_stack([np.ones(len(x)), x])
beta = np.linalg.lstsq(X, y, rcond=None)[0]
predicted = X @ beta
residual = y - predicted
leverage = np.sum((X @ np.linalg.inv(X.T @ X)) * X, axis=1)
n, p = X.shape
sse = residual @ residual
deleted_variance = (sse - residual**2 / (1 - leverage)) / (n - p - 1)
studentized = residual / np.sqrt(deleted_variance * (1 - leverage))

np.testing.assert_allclose(y, county["log_mean_incidence"])
np.testing.assert_allclose(predicted, county["predicted_log_incidence"])
np.testing.assert_allclose(residual, county["residual"], atol=1e-10)
np.testing.assert_allclose(studentized, county["studentized_residual"], atol=1e-10)
assert set(county.loc[np.abs(studentized) > 2, "fips"]) == set(flagged["fips"])
joined_flagged = flagged.merge(county, on="fips", validate="one_to_one")
for column in ["mean_incidence", "percent_forested", "log_mean_incidence",
               "predicted_log_incidence", "residual", "studentized_residual"]:
    np.testing.assert_allclose(joined_flagged[column + "_x"],
                               joined_flagged[column + "_y"])

# This checks saved precipitation model arithmetic, not a model refit.
r2 = models.set_index("Model")["R-squared"]
gain = 100 * (r2["County and Year Fixed Effects"]
              - r2["County and Year Without Precipitation"])
print(f"Forest model: n={n}, r={np.corrcoef(x, y)[0, 1]:.6f}, "
      f"R²={1 - sse / np.sum((y - y.mean())**2):.6f}")
print(f"Flagged counties verified: {len(flagged)}")
print(f"Saved two-way model R² gain: {gain:.6f} percentage points")
print("Saved forest-model checks passed; live acquisition not tested.")
