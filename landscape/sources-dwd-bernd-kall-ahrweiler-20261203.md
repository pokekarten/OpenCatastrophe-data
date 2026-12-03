<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: landscape/sources-dwd-bernd-kall-ahrweiler-20261203.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source landscape: `sources-dwd-bernd-kall-ahrweiler-20261203.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. It does not create a second source of truth or change admission, rights or scientific-review state.

**Schema version:** `1.0.0`  
**Review date:** `2026-12-03`  
**Purpose:** Non-admission original hourly point-rainfall qualification for the Bernd event diagnostic.

**Entries:** 1

## DWD Bernd hourly station rain: Kall-Sistig and Bad Neuenahr-Ahrweiler

**Candidate ID:** `de.dwd.cdc.bernd-kall-ahrweiler-hourly.2021`  
**Provider:** Deutscher Wetterdienst Climate Data Center  
**Categories:** `precipitation`, `flood`, `weather_observations`, `validation`  
**Spatial scope:** Two DWD point stations, 02497 (Kall-Sistig) and 03490 (Bad Neuenahr-Ahrweiler), Germany, no area coverage  
**Temporal scope:** Historical archives, exact July 2021 event diagnostic  
**Resolution / granularity:** Hourly R1 mm, original UTC labels, no imputation  
**Potential roles:** `matched_station_point_rainfall_comparison`, `source_gap_detection`, `labelled_multihour_accumulation_check`  
**Access hint:** `public_cc_by_4_original_zip_pair_replayed`  
**Authoritative source:** <https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/precipitation/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** DWD CC BY 4.0 with attribution. Both original station archives have all 24 numeric hourly observations for 14 July UTC labels. Point totals 145.9 mm and 67.2 mm. The three shorter Kall-Sistig report windows agree; the 48-hour figure does not at its stated label. No model admission. See docs/research/dwd-bernd-kall-ahrweiler-hourly-v0.md.
