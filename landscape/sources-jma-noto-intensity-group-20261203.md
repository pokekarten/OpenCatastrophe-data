<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: landscape/sources-jma-noto-intensity-group-20261203.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source landscape: `sources-jma-noto-intensity-group-20261203.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. It does not create a second source of truth or change admission, rights or scientific-review state.

**Schema version:** `1.0.0`  
**Review date:** `2026-12-03`  
**Purpose:** Non-admission evidence to qualify an original Japanese station-intensity product as a combined-event reference; explicitly block single-mainshock validation.

**Entries:** 1

## JMA Seismological Bulletin: combined 16:10 JST Noto station intensities

**Candidate ID:** `jp.jma.seismological-bulletin.intensity.noto2024.group`  
**Provider:** Japan Meteorological Agency  
**Categories:** `japan`, `earthquake`, `observed_hazard`, `seismic_intensity`  
**Spatial scope:** Japan station bulletin; 2846 distinct station codes in the selected combined group match the accompanying 7258-code station directory. Directory membership does not establish physical coverage or negative observations.  
**Temporal scope:** 1 January 2024 at 16:10 JST (07:10 UTC). JMA lists origins at seconds 22.57, 09.54 and 08.33 in publication order. The first is not the USGS origin timestamp.  
**Resolution / granularity:** 96-byte records with a shared instrument-station sequence and categorical JMA intensity. JMA intensity is not Modified Mercalli Intensity, PGA or a rupture distance.  
**Potential roles:** `combined_event_station_intensity_reference`, `exclude_unseparated_observations_from_single_event_holdout`  
**Access hint:** `jma_public_data_license_1_0_original_group_and_roster_replayed_no_admission`  
**Authoritative source:** <https://www.data.jma.go.jp/eqev/data/bulletin/shindo_e.html>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Source: Japan Meteorological Agency website; derived summary, not official JMA output. Terms https://www.jma.go.jp/jma/en/copyright.html apply subject to specific notices and third-party rights; no redistribution of raw data or individual station rows. Exact original https://www.data.jma.go.jp/eqev/data/bulletin/data/shindo/i2024.zip, 2085102 bytes SHA-256 16b2a04accabdc87dc03c042ffa2fd80ccefd63ad319f64ef7d1c33672b89fd5, and directory https://www.data.jma.go.jp/eqev/data/bulletin/data/shindo/code_p.zip, 118682 bytes SHA-256 7eff32414c0f1fa47dfe6f5150e6a06cb2c015a63e3f6d70877cbe64e80cc506. The pinned bulletin has three consecutive B hypocenters; per https://www.data.jma.go.jp/eqev/data/bulletin/data/shindo/format_e.txt the intensities cannot be separated for these nearby earthquakes. 2846 distinct station codes match the first header count and all are found in the separately versioned directory. Published code counts 1:400, 2:1065, 3:962, 4:259, A:82, B:58, C:9, D:9, 7:2. Use research_runners/jma_noto_intensity_group_v0.py with the two local ZIPs. Do not assign these rows to USGS us6000m0xl alone, convert intensity to MMI/PGA, infer event-count coverage, or score a model. Next step: an independently attributable waveform or station observation with explicit rights and a compatible ground-motion measure; NIED waveform registration is a separate access gate.
