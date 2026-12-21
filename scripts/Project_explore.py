#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Dec  7 16:22:47 2026

@author: jenniferhans
"""

# %% Import Libraries

from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# %% Repository paths
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
FIGURES_DIR = ROOT / "figures" / "reproduced"
RESULTS_DIR = ROOT / "results" / "reproduced"

# Keep supplied figures and results unchanged during a rerun.
required_files = ["lyme_clean.csv", "precip_wi.csv", "forest_wi.csv"]
missing_files = [name for name in required_files if not (DATA_DIR / name).is_file()]
if missing_files:
    raise FileNotFoundError(
        "Missing input file(s) in data/: " + ", ".join(missing_files)
        + ". See README.md for instructions."
    )

FIGURES_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_DIR.mkdir(parents=True, exist_ok=True)


#%% Import Cleaned Lyme Disease Data
#pandas doesn't preserve data types when importing csv, must assign fips as a string since it would auto import as integer

lyme_clean = pd.read_csv(DATA_DIR / "lyme_clean.csv", dtype={"fips": str})


# %% Annual Descriptive Statistics
#there are three case # values - total, confirmed, and probable (but not for every year,  survellance changed)
annual_stats = lyme_clean.groupby("year")["crude_rate"].describe()
#making a df of stats about crude_rate for each year
annual_stats["total_cases"] = lyme_clean.groupby("year")["count_total"].sum()

annual_stats["confirmed_cases"] = lyme_clean.groupby("year")["count_confirmed"].sum()

annual_stats["probable_cases"] = lyme_clean.groupby("year")["count_probable"].sum()
#creating columns in annual stats df for total cases,etc. for each year

# %% Annual Total, Confirmed, and Probable Cases

plt.figure(figsize=(12, 6))

plt.plot(
    annual_stats.index,
    annual_stats["total_cases"],
    label="Total Cases")

plt.plot(
    annual_stats.index,
    annual_stats["confirmed_cases"],
    label="Confirmed Cases")

plt.plot(
    annual_stats.index,
    annual_stats["probable_cases"],
    label="Probable Cases")

for year in [2008, 2012, 2022]:
    plt.axvline(year, color="gray", linestyle="--", alpha=0.7)

plt.xlabel("Year")
plt.ylabel("Number of Reported Cases")
plt.title("Annual Reported Lyme Disease Cases Across Wisconsin Counties")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(FIGURES_DIR / "Annual Reported Lyme Disease Cases Across Wisconsin Counties.pdf", dpi=300)
plt.show()

#%% Annual Mean and Median County Incidence

plt.figure(figsize=(12, 6))

plt.plot(
    annual_stats.index,
    annual_stats["mean"],
    label="Mean")

plt.plot(
    annual_stats.index,
    annual_stats["50%"],
    label="Median")

for year in [2008, 2012, 2022]:
    plt.axvline(year, color="gray", linestyle="--", alpha=0.7)

plt.xlabel("Year")
plt.ylabel("Incidence per 100,000 Population")
plt.title("Mean and Median County-Level Lyme Disease Incidence")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(FIGURES_DIR / "Mean and Median County-Level Lyme Disease Incidence.pdf", dpi=300)
plt.show()

# %% Define Study Period (2012-2021)

lyme_study = lyme_clean[
    lyme_clean["year"].between(2012, 2021)].copy()

# %% Import precipitation dataset & restrict to study period (including 2011 for prior year)
#import fips as datatype string
precip_wi = pd.read_csv(DATA_DIR / "precip_wi.csv", dtype={"fips": str})

precip_study = precip_wi[
    precip_wi["year"].between(2011, 2021)].copy()

# %% Create Prior Year Precip Variable
#need to sort by chronological order within each county, as shift(1) will take previous row regardless of whether it is previous year

precip_study = precip_study.sort_values(["fips", "year"])

precip_study["prior_year_precip"] = (
    precip_study.groupby("fips")["annual_precip"].shift(1))


#%% Merge Lyme Disease and Precipitation Data

lyme_climate = pd.merge(
    lyme_study,
    precip_study,
    on=["fips", "year"],
    how="left",
    validate="one_to_one")

# %% Lyme Disease Incidence vs. Prior Year Precip (2012-2021) and correlation

plt.figure(figsize=(10, 6))

sns.regplot(
    data=lyme_climate,
    x="prior_year_precip",
    y="crude_rate",
    scatter_kws={"alpha": 0.4},
    line_kws={"color": "red"})

plt.xlabel("County Prior-Year Annual Precipitation (inches)")
plt.ylabel("County Lyme Disease Incidence per 100,000")
plt.title("Lyme Disease Incidence vs. Prior-Year Precipitation\n"
          "Across Wisconsin Counties (2012–2021)")
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(FIGURES_DIR / "Lyme Disease Incidence vs. Prior-Year Precipitation (2012-2021).pdf", dpi=300)
plt.show()

#%% Pearson correlation coef

r = lyme_climate["prior_year_precip"].corr(
    lyme_climate["crude_rate"])

print(f"Pooled Pearson Correlation coefficient: {r:.3f}")

# %% Log of crude_rate due to right skewed data
# Log(x+1) accommodates zero incidence values
lyme_climate["log_crude_rate"] = np.log1p(
    lyme_climate["crude_rate"])

#pearson correlation coef for log rate and lyme
r = lyme_climate["prior_year_precip"].corr(
    lyme_climate["log_crude_rate"])

print(f"Pooled Pearson Log Correlation coefficient: {r:.3f}")

#spearman coef
r_spearman = lyme_climate["prior_year_precip"].corr(
    lyme_climate["log_crude_rate"],
    method="spearman")

print(f"Pooled Spearman correlation: {r_spearman:.3f}")

# %% Compare Regression Models

import statsmodels.formula.api as smf

#creating a formula to compare 5 regression models to fix county and year effects
formulas = {
    "Precipitation Only":
        "log_crude_rate ~ prior_year_precip",

    "County Fixed Effects":
        "log_crude_rate ~ prior_year_precip + C(county)",

    "Year Fixed Effects":
        "log_crude_rate ~ prior_year_precip + C(year)",

    "County and Year Fixed Effects":
        "log_crude_rate ~ prior_year_precip + C(county) + C(year)",

    "County and Year Without Precipitation":
        "log_crude_rate ~ C(county) + C(year)"}

results = []

for name, formula in formulas.items():

    model = smf.ols(
        formula,
        data=lyme_climate).fit(
        cov_type="cluster",
        cov_kwds={"groups": lyme_climate["county"]})

    results.append({
        "Model": name,
        "Precipitation Coefficient":
            model.params.get("prior_year_precip"),
        "P-value":
            model.pvalues.get("prior_year_precip"),
        "R-squared": model.rsquared,
        "Adjusted R-squared": model.rsquared_adj})

model_comparison = pd.DataFrame(results)
#makes dataframe for the 5 regression models


#%% Table for regression model stats

fig, ax = plt.subplots(figsize=(12, 3))
ax.axis("off")
#don't need axes,ticks, etc for a table

table = ax.table(
    cellText=model_comparison.round(4).fillna("—").values,
    colLabels=model_comparison.columns,
    cellLoc="center",
    loc="center")

table.auto_set_column_width(col=range(len(model_comparison.columns)))
#This automatically adjusts the width of each column based on its contents.
table.scale(1,1.5) #size of rows
plt.savefig(RESULTS_DIR / "Regression Model Comparison.pdf",
            dpi=300, bbox_inches="tight")
plt.show()

# %% Import Forest Coverage Data

forest_wi = pd.read_csv(DATA_DIR / "forest_wi.csv", dtype={"fips": str})

#%% Mean County Incidence

county_summary = lyme_climate.groupby(
    ["fips", "county"], as_index=False).agg(
    mean_incidence=("crude_rate", "mean"))
     
# %% Merge County Incidence and Forest Coverage Data

county_incidence_forest = pd.merge(
    county_summary,
    forest_wi[["fips", "percent_forested"]],
    on="fips",
    how="left",
    validate="one_to_one")

print(county_incidence_forest.head())
print(county_incidence_forest.shape)
print(county_incidence_forest.isna().sum())

# %% Mean County Incidence vs. Forest Coverage

plt.figure(figsize=(10, 6))

sns.regplot(
    data=county_incidence_forest,
    x="percent_forested",
    y="mean_incidence",
    scatter_kws={"alpha": 0.6},
    line_kws={"color": "red"})

plt.xlabel("County Forest Coverage (%) in 2017")
plt.ylabel("Mean Annual Lyme Disease Incidence per 100,000")
plt.title("Mean Lyme Disease Incidence vs. Forest Coverage\n"
          "Across Wisconsin Counties (2012–2021)")

plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(FIGURES_DIR / "Mean Lyme Disease Incidence vs. Forest Coverage.pdf",
            dpi=300, bbox_inches="tight")
plt.show()

r_forest = county_incidence_forest["percent_forested"].corr(
    county_incidence_forest["mean_incidence"])

print(f"Pearson Correlation Coefficient: {r_forest:.3f}")
print(f"R-squared: {r_forest**2:.4f}")
# %% Log Mean County Incidence vs. Forest Coverage

county_incidence_forest["log_mean_incidence"] = np.log1p(
    county_incidence_forest["mean_incidence"])

plt.figure(figsize=(10, 6))

sns.regplot(
    data=county_incidence_forest,
    x="percent_forested",
    y="log_mean_incidence",
    scatter_kws={"alpha": 0.6},
    line_kws={"color": "red"})

plt.xlabel("County Forest Coverage (%) in 2017")
plt.ylabel("Log of Mean Annual Lyme Disease Incidence")
plt.title("Log Mean Lyme Disease Incidence vs. Forest Coverage\n"
          "Across Wisconsin Counties (2012–2021)")

plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(FIGURES_DIR / "Log Mean Lyme Disease Incidence vs. Forest Coverage.pdf",
            dpi=300, bbox_inches="tight")
plt.show()


r_forest_log = county_incidence_forest["percent_forested"].corr(
    county_incidence_forest["log_mean_incidence"])

print(f"Pearson Correlation Coefficient: {r_forest_log:.3f}")
print(f"R-squared: {r_forest_log**2:.4f}")

# %% Linear Regression model of Log Mean Incidence vs. Forest Coverage

model_forest_log = smf.ols(
    "log_mean_incidence ~ percent_forested",
    data=county_incidence_forest).fit()

print(model_forest_log.summary())

# %% Forest Coverage Regression Model and Residual Analysis

import statsmodels.formula.api as smf

# Fit linear regression model
model_forest_log = smf.ols(
    "log_mean_incidence ~ percent_forested",
    data=county_incidence_forest
).fit()

print(model_forest_log.summary())

# Calculate predicted values and residuals

county_incidence_forest["predicted_log_incidence"] = (
    model_forest_log.fittedvalues)

county_incidence_forest["residual"] = (
    model_forest_log.resid)

county_incidence_forest["studentized_residual"] = (
    model_forest_log.get_influence().resid_studentized_external)


#%% counties with unusually high or low incidence
#using studentized residual (how far an observed value is from its predicted value in standardized units)
unusual_counties = county_incidence_forest[
    county_incidence_forest["studentized_residual"].abs() > 2]

print(unusual_counties[
    ["county", "percent_forested", "mean_incidence",
     "predicted_log_incidence", "studentized_residual"]].sort_values("studentized_residual").to_string(index=False))

# %% Table of Counties with Unusually High or Low Incidence

table_data = unusual_counties[
    ["county", "percent_forested", "mean_incidence",
     "studentized_residual"]
].sort_values("studentized_residual").round(2)

fig, ax = plt.subplots(figsize=(10, 3))
ax.axis("off")

table = ax.table(
    cellText=table_data.values,
    colLabels=["County", "Forest Coverage (%)",
               "Mean Annual Incidence", "Difference from Expected\nIncidence (Standardized)"],
    cellLoc="center",
    loc="center")

table.auto_set_column_width(col=range(len(table_data.columns)))
table.scale(1, 2) #needed to fit column 4 title

plt.savefig(RESULTS_DIR / "Counties with Unusual Lyme Disease Incidence.pdf",
            dpi=300, bbox_inches="tight")

plt.show()
# %% Save Exploratory Analysis Results

lyme_climate.to_csv(RESULTS_DIR / "lyme_climate.csv", index=False)

annual_stats.to_csv(RESULTS_DIR / "annual_lyme_statistics.csv")

model_comparison.to_csv(RESULTS_DIR / "regression_model_comparison.csv", index=False)

county_incidence_forest.to_csv(RESULTS_DIR / "county_mean_incidence_forest.csv", index=False)

unusual_counties.to_csv(RESULTS_DIR / "unusual_counties.csv", index=False)

