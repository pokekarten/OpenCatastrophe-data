<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# U.S. Drought Monitor: exact weekly Kern County area/DSCI reconciliation

**Purpose:** build a bounded retrospective drought severity reference, without
treating the index as a direct sensor observation, yield loss or model input.

The [documented USDM CountyStatistics API](https://droughtmonitor.unl.edu/DmData/DataDownload/WebServiceInfo.aspx)
publishes the three CSV views. Credit the U.S. Drought Monitor partnership:
NDMC (University of Nebraska–Lincoln), USDA, NOAA and NASA. The
[permission page](https://droughtmonitor.unl.edu/About/Permission.aspx) sets
map credit; do not extend it to unrestricted republication of other data
products. No CSV bytes or maps are included in Git.

Use `Accept: text/csv`, `aoi=06029&startdate=7/1/2022&enddate=9/30/2022`:

- `CountyStatistics/GetDroughtSeverityStatisticsByAreaPercent` with
  `statisticsType=1` (cumulative, 1393 bytes) and with
  `statisticsType=2` (categorical, 1303 bytes).
- `CountyStatistics/GetDSCI` with `statisticsType=1` (published index, 522 bytes).
- All requests use base `https://usdmdataservices.unl.edu/api/`; the runner
  binds the lengths and SHA-256 digests of the exact anonymous responses.

```sh
python -m research_runners.usdm_kern_2022_q3_area_v0 <cumulative.csv> <categorical.csv> <dsci.csv>
```

All three views match by five-digit county FIPS and 14 unique map dates.
Map dates extend from June 28 through September 27 because the returns for
this specific query include overlapping validity weeks; clipping both partial
weeks to the requested range accounts for all 92 calendar days. Neither the
map date nor the validity dates prove that the classification was already
published on that date. Do not carry backward into a decision-time dataset.

Using the [official DSCI formulas](https://droughtmonitor.unl.edu/About/AbouttheData/DSCI.aspx),
the sum of five cumulative area percentages and the weighted sum of the
five disjoint categories agree to within 0.04 index points. Starting with
the August 9 map, the categorical partition sums to 99.99% and yields
478.21, while cumulative values yield 478.25; the published integer is 478.
The whole county was classified as D2 or worse throughout the returned weeks.
The cumulative D4 fraction was 68.74% on the first returned map and 82.47%
on the last. “None” is not included in the weighted sum. These are mutually
derived representations of the same classifications, not independent
validation. No affected assets, yield, observed claim, climate frequency,
or production import is established.
