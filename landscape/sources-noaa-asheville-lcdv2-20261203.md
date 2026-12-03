<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: landscape/sources-noaa-asheville-lcdv2-20261203.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source landscape: `sources-noaa-asheville-lcdv2-20261203.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. It does not create a second source of truth or change admission, rights or scientific-review state.

**Schema version:** `1.0.0`  
**Review date:** `2026-12-03`  
**Purpose:** Non-admission evidence for hourly precipitation report coverage at one US airport during the predecessor and Helene window.

**Entries:** 1

## NOAA LCDv2 Asheville reported hourly precipitation coverage during Helene

**Candidate ID:** `noaa.ncei.lcdv2.asheville.helene2024.hourly-prcp`  
**Provider:** NOAA National Centers for Environmental Information  
**Categories:** `weather_observations`, `precipitation`, `coverage_diagnostic`  
**Spatial scope:** Asheville Regional Airport USW00003812 only; same station as the GHCN-Daily sample, not a second gauge or area average.  
**Temporal scope:** 25–27 September 2024 in provider-published CSV date/hour labels. No offset conversion or rebinning as UTC.  
**Resolution / granularity:** LCDv2 metric HourlyPrecipitation in tenths of mm; FM-15 report-hour buckets separated from FM-16 special reports and other record types. Explicit zero, trace, blank and absent remain distinct.  
**Potential roles:** `station_hour_coverage_check`, `reject_incomplete_hourly_benchmark`  
**Access hint:** `noaa_us_station_public_11kb_api_original_replayed_no_admission`  
**Authoritative source:** <https://www.ncei.noaa.gov/products/land-based-station/local-climatological-data>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Source: NOAA/NCEI LCDv2, USW00003812. Official metadata https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncdc%3AC01689 and documentation https://www.ncei.noaa.gov/oa/local-climatological-data/v2/doc/lcdv2_DOCUMENTATION.pdf. US federal ASOS product only; no blanket rights claim over all LCD data. Bounded API CSV 11902 bytes SHA-256 e3ab71eb87d0e1879e9dcedc40006574761ea5f929ab9d5f9dcf623164e6c296. 216 rows: 59 FM-15, 137 FM-16, 17 FM-12 and 3 SOD. FM-15 reports at every labeled hour on 25 and 26 September; 7 traces on the 25th, nonuniform minutes on the 25th. On 27 September: 5 numeric, 6 blank, 13 absent slots. Numeric FM-15 subtotal for the 27th is 35.7 mm while separate GHCN-Daily reports 104.4 mm for the same date label, a contrast only, not a residual or gap-fill target. No special reports summed because windows may overlap. Report-hour presence is not proof of continuous measurement, exact UTC windows or independent coverage. Replay with research_runners/noaa_asheville_helene_hourly_support_v0.py (use --url for the exact bounded query). No original bytes or model data in Git; unsuitable as a complete hourly reference for this event.
