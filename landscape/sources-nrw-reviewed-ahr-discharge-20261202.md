<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: landscape/sources-nrw-reviewed-ahr-discharge-20261202.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source landscape: `sources-nrw-reviewed-ahr-discharge-20261202.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. It does not create a second source of truth or change admission, rights or scientific-review state.

**Schema version:** `1.0.0`  
**Review date:** `2026-12-02`  
**Purpose:** Non-admission evidence for observed NRW river discharge and its explicit July 2021 coverage gap.

**Entries:** 1

## LANUK reviewed discharge, Ahrhütte-Neuhof (Ahr)

**Candidate ID:** `de.nrw.lanuk.ahrhuette-neuhof.reviewed-discharge.2026`  
**Provider:** Landesamt für Natur, Umwelt und Klima Nordrhein-Westfalen (LANUK NRW)  
**Categories:** `germany`, `north_rhine_westphalia`, `flood`, `river_flood`, `gauge`, `discharge`  
**Spatial scope:** Single Ahr main-stem NRW gauge 2718193000100; not the Rhine at Cologne and not downstream Ahr coverage.  
**Temporal scope:** Publisher filename says 2020–2025; parsed first timestamp Jan 2020, final line Nov 2026 is NA. No rows during July 14–16 2021 UTC.  
**Resolution / granularity:** One ZIP member, semicolon-delimited UTF-8 CSV, irregular explicitly offset instants, discharge in m³/s and NA sentinels. Source +01:00 preserved, including summer.  
**Potential roles:** `observed_river_discharge_reference_outside_gaps`, `negative_event_coverage_gate`  
**Access hint:** `public_official_zero_2_0_original_zip_bounded_replay_event_gap_not_admitted`  
**Authoritative source:** <https://www.opengeodata.nrw.de/produkte/umwelt_klima/wasser/oberflaechengewaesser/hydro/q/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Exact publisher asset Ahreinzugsgebiet-NRW-Q_2020-2029_EPSG25832_CSV.zip fetched with a 600000-byte cap; 582302 original bytes SHA256 019059d6be7cda032bc313fc181b80786b5e65d6e102b1f664c55a3ae0ef4bb9. Archive directory declares Datenlizenz Deutschland Zero 2.0, not transferable to the Cologne DGJ yearbook. Single 8317720-byte CSV member SHA256 108210906492526f75eafb614ff8d722f6f28c69532f1beb0fd8a6e6619b5397; 132275 rows, 34 explicit NA rows; adjacent NA rows border the fixed July window with no rows. Offline replay: research_runners/nrw_ahr_reviewed_discharge_gap_v0.py. No interpolation, source bytes retained outside Git only for this check, no repository asset admission. Missing event discharge does not mean zero discharge; not a July 2021 holdout, flood-depth raster, design flow, or insured-loss input.
