<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: landscape/sources-noaa-nhc-beryl-atcf-20261203.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source landscape: `sources-noaa-nhc-beryl-atcf-20261203.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. It does not create a second source of truth or change admission, rights or scientific-review state.

**Schema version:** `1.0.0`  
**Review date:** `2026-12-03`  
**Purpose:** Non-admission evidence for a minute-resolved NHC post-season track and quadrant wind-radius reference.

**Entries:** 1

## NOAA NHC ATCF B-deck: Hurricane Beryl AL022024 post-season track

**Candidate ID:** `us.noaa.nhc.atcf.2024.beryl.al022024`  
**Provider:** NOAA National Hurricane Center  
**Categories:** `tropical_cyclone`, `windstorm`, `track`, `wind_radii`  
**Spatial scope:** One 2024 Atlantic cyclone; minute-resolved Texas landfall near Matagorda at 28.6° N, 96.0° W.  
**Temporal scope:** 57 distinct UTC fixes, 28 June 12:00 to 11 July 12:00 2024; three nonzero-minute fixes preserved, including Texas landfall 8 July 08:40.  
**Resolution / granularity:** NHC ATCF BEST with tau 0, positions in tenths of degrees, maximum sustained winds in knots, central pressure in mb, radii in nautical miles ordered NE / SE / SW / NW.  
**Potential roles:** `post_event_track_forcing_reference`, `wind_radius_observation_operator_check`  
**Access hint:** `noaa_nhc_public_best_track_original_replayed_no_admission`  
**Authoritative source:** <https://ftp.nhc.noaa.gov/atcf/archive/2024/bal022024.dat.gz>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Source: NOAA/NHC, derived audit only. NWS terms https://www.weather.gov/disclaimer public domain unless noted; this audit implies no endorsement and does not republish original bytes. Exact compressed 2252 bytes SHA-256 04a31372b01b3284311d5b48d52c2d759c60018d6294e6c8a0b8edf808de6d56, decoded 27468 bytes SHA-256 1a91d2c11ab92448caf50b3c91fdc7b85ea615d71937ca0d416911bf5dae7462. NRL format https://science.nrlmry.navy.mil/atcf/docs/database/new/abrdeck.html. 127 records: 45 at 34 kt, 41 at 50 kt, 29 at 64 kt, 12 RAD-0 placeholders; no duplicate fix/threshold and no non-nested jointly reported quadrants. At Texas landfall the post-season deck is 80 kt and 978 mb, matching NHC report table https://prod-east-nhc.woc.noaa.gov/data/tcr/AL022024_Beryl.pdf#page=19 (same provider, not an independent sensor). Landfall radii NE/SE/SW/NW: 34 kt [100,100,60,80], 50 kt [70,70,30,30], 64 kt [50,50,0,0] nautical miles. Preserve numerical zero separately from missing threshold and RAD-0 placeholder. Radii are not uniform circles, wind-speed grids, gusts or an independently observed insured-loss footprint. Replay with research_runners/noaa_nhc_beryl_atcf_v0.py, no raw bytes committed. Next use: time- and component-matched comparison to independently sourced station measurements or a documented wind-field model, not a forecast or calibration claim.
