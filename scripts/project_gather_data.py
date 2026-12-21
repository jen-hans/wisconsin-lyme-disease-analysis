#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Dec  7 16:07:53 2026

@author: jenniferhans
"""

# %% Import Libraries

from pathlib import Path

import requests
import pandas as pd

# %% Repository paths
# Data files are written to the repository's data folder.
DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DATA_DIR.mkdir(exist_ok=True)



# %% Import Wisconsin Lyme Disease Data

url = (
    "https://dhsgis.wi.gov/server/rest/services/DHS_EPHT/"
    "Public_Health_Tracking_Data/MapServer/16/query"
)

params = {
    "where": "1=1",
    "outFields": "*",
    "returnGeometry": "false",
    "f": "json"
}

response = requests.get(url, params=params)
response.raise_for_status()

data = response.json()

lyme_df = pd.DataFrame(
    [f["attributes"] for f in data["features"]]
)


# %% Clean Lyme Disease Data

lyme_clean = lyme_df.groupby(
    ["FIPS", "COUNTY", "YEAR"],
    as_index=False
).first()

lyme_clean["YEAR"] = lyme_clean["YEAR"].astype("Int64")

lyme_clean["FIPS"] = lyme_clean["FIPS"].astype("Int64")
lyme_clean["FIPS"] = lyme_clean["FIPS"].astype("string")

lyme_clean.columns = lyme_clean.columns.str.lower()

lyme_clean = lyme_clean.drop(
    columns=["objectid", "topic", "sub_topic"]
)

lyme_clean = lyme_clean.rename(
    columns={"cruderate": "crude_rate"}
)


# %% Save Cleaned Lyme Disease Data

lyme_clean.to_csv(DATA_DIR / "lyme_clean.csv", index=False)


# %% Import NOAA County Precipitation Data

url = (
    "https://www.ncei.noaa.gov/monitoring-content/"
    "data/us/climdiv/monthly/current/"
    "climdiv-pcpncy-v1.0.0-20261105"
)

months = [
    "jan", "feb", "mar", "apr", "may", "jun",
    "jul", "aug", "sep", "oct", "nov", "dec"
]

precip_df = pd.read_fwf(
    url,
    widths=[2, 3, 2, 4] + [7] * 12,
    names=["state_code", "county_code", "element", "year"] + months,
    dtype={"state_code": str, "county_code": str}
)


# %% Filter Wisconsin Precipitation Data (1991–2025)

precip_wi = precip_df[
    (precip_df["state_code"] == "47") &
    (precip_df["year"].between(1991, 2025))
].copy()


# %% Clean Precipitation Data

precip_wi["fips"] = "55" + precip_wi["county_code"]

precip_wi[months] = precip_wi[months].replace(
    -9.99, float("nan"))
#replaces missing values, which are currently valued at -9.99, to NaN

# %% Calculate Annual and Spring Precipitation Totals

precip_wi["annual_precip"] = precip_wi[months].sum(
    axis=1, min_count=12
)

precip_wi["spring_precip"] = precip_wi[
    ["mar", "apr", "may"]
].sum(axis=1, min_count=3)


# %% Save Cleaned Precipitation Data

precip_wi.to_csv(DATA_DIR / "precip_wi.csv", index=False)

# %% Retrieve Wisconsin County Forest Coverage Data for 2017

url = (
    "https://apps.fs.usda.gov/ArcX/rest/services/"
    "EDW/EDW_FIALndcvCntyEst_01/MapServer/0/query")
#/0/ references layer 0 which is year 2017
params = {
    "where": "state_fips = '55'",
    "outFields": "*",
    "returnGeometry": "false",
    "f": "json"}

response = requests.get(url, params=params)
response.raise_for_status()

data = response.json()

forest_wi = pd.DataFrame([
    feature["attributes"] for feature in data["features"]
])

print(forest_wi.shape)
print(forest_wi.head())
print(forest_wi.columns)
print(forest_wi["foresland_acres"].describe())

#%% Clean Forestland Data

forest_wi = forest_wi.rename(columns={
    "state_cnty_fips": "fips",
    "cnty_name": "county",
    "sampledlandwater_acres": "total_acres",
    "foresland_acres": "forest_acres"})

forest_wi["fips"] = forest_wi["fips"].astype(str).str.zfill(5)

#%% Calculate Percentage of Forestland per county

forest_wi["percent_forested"]= (forest_wi["forest_acres"] / 
                                forest_wi["total_acres"] * 100)

#%% Save Cleaned Forestland Data
forest_wi.to_csv(DATA_DIR / "forest_wi.csv", index=False)

