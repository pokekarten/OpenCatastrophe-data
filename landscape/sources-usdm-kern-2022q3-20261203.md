<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: landscape/sources-usdm-kern-2022q3-20261203.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source landscape: `sources-usdm-kern-2022q3-20261203.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. It does not create a second source of truth or change admission, rights or scientific-review state.

**Schema version:** `1.0.0`  
**Review date:** `2026-12-03`  
**Purpose:** Non-admission: align USDM county weekly percent area views and DSCI without inventing point-in-time availability.

**Entries:** 1

## U.S. Drought Monitor Kern County area and severity index Q3 2022

**Candidate ID:** `us.usdm.kern-county.area-dsci.2022q3`  
**Provider:** USDM partnership: NDMC at University of Nebraska–Lincoln, USDA, NOAA and NASA  
**Categories:** `drought`, `environmental_index`  
**Spatial scope:** Kern County, California, FIPS 06029; county area aggregates only  
**Temporal scope:** 14 mapped validity weeks overlapping 1 July to 30 September 2022  
**Resolution / granularity:** Weekly validity intervals; area percentages to 0.01 percentage point, published DSCI integer index 0–500  
**Potential roles:** `retrospective_drought_covariate_candidate`, `joint_area_index_integration_reference`  
**Access hint:** `public_county_statistics_api_precisely_pinned_csv`  
**Authoritative source:** <https://droughtmonitor.unl.edu/DmData/DataDownload/WebServiceInfo.aspx>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Three first-party county CSV views reconcile by exact FIPS and weekly dates with expected rounding. Do not equate validity start to data publication; area is not exposure, crop loss, or independent sensor truth. See docs/research/usdm-kern-2022-q3-area-v0.md.
