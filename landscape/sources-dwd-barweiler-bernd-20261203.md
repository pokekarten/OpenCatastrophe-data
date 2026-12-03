<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: landscape/sources-dwd-barweiler-bernd-20261203.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source landscape: `sources-dwd-barweiler-bernd-20261203.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. It does not create a second source of truth or change admission, rights or scientific-review state.

**Schema version:** `1.0.0`  
**Review date:** `2026-12-03`  
**Purpose:** Non-admission original precipitation evidence and missingness qualification for one station.

**Entries:** 1

## DWD Nürburg-Barweiler rain observations during Bernd, 10-minute and hourly

**Candidate ID:** `de.dwd.cdc.barweiler-bernd-precipitation.2021`  
**Provider:** Deutscher Wetterdienst Climate Data Center  
**Categories:** `precipitation`, `flood`, `weather_observations`, `validation`  
**Spatial scope:** DWD station 03660 Nürburg-Barweiler, Germany; only one point  
**Temporal scope:** Historical archives; July 2021 exact original diagnostic  
**Resolution / granularity:** UTC native labels, 10-minute RWS_10 and hourly R1, millimeters  
**Potential roles:** `partial_point_rainfall_comparison`, `explicit_missingness_gate`, `rainfall_cadence_alignment_check`  
**Access hint:** `public_cc_by_4_original_zip_pair_replayed`  
**Authoritative source:** <https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/10_minutes/precipitation/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** DWD CC BY 4.0 with attribution. Two originals show the 14 July diagnostic is incomplete: 97 of 144 numerical ten-minute observations (87.66 mm subtotal) and 16 of 24 hourly observations (80.0 mm subtotal); not full-day totals. No numeric resumption before 20 July. See docs/research/dwd-barweiler-bernd-precipitation-v0.md.
