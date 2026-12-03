<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: landscape/sources-noaa-nhc-beryl-ofcl-20261203.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source landscape: `sources-noaa-nhc-beryl-ofcl-20261203.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. It does not create a second source of truth or change admission, rights or scientific-review state.

**Schema version:** `1.0.0`  
**Review date:** `2026-12-03`  
**Purpose:** Non-admission: pin a time-matched NOAA/NHC OFCL forecast reference, not calibration or insured loss.

**Entries:** 1

## NOAA NHC Beryl operational OFCL archive vs post-season reference

**Candidate ID:** `us.noaa.nhc.atcf.2024.beryl.ofcl.adeck`  
**Provider:** NOAA/National Hurricane Center  
**Categories:** `tropical_cyclone`, `wind`, `forecast`  
**Spatial scope:** AL022024 Beryl near the western Gulf of Mexico and Texas; four point comparisons only  
**Temporal scope:** Synoptic cycles 7 July 2024 at 00 and 12 UTC; common valid times 8 July at 00 and 12 UTC  
**Resolution / granularity:** ATCF tenths-degree storm centers and maximum sustained winds in knots; synoptic forecast tau  
**Potential roles:** `cyclone_forecast_reference`, `storm_track_and_intensity_diagnostics`  
**Access hint:** `public_nhc_pinned_atcf_a_and_b_decks`  
**Authoritative source:** <https://ftp.nhc.noaa.gov/atcf/archive/2024/aal022024.dat.gz>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** NHC A-deck OFCL and separate B-deck BEST are verified originals; four exact timestamp matches, no interpolation or extrapolation. This is a same-provider comparison and not wind-footprint or model validation. See docs/research/noaa-nhc-beryl-ofcl-comparison-v0.md.
