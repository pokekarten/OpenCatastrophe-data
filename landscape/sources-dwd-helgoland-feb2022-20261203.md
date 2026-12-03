<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: landscape/sources-dwd-helgoland-feb2022-20261203.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source landscape: `sources-dwd-helgoland-feb2022-20261203.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. It does not create a second source of truth or change admission, rights or scientific-review state.

**Schema version:** `1.0.0`  
**Review date:** `2026-12-03`  
**Purpose:** Non-admission evidence for a bounded historical DWD coastal station gust sample, not a regional wind footprint.

**Entries:** 1

## DWD Helgoland 02115: 18–19 February 2022 coastal gust reference

**Candidate ID:** `de.dwd.helgoland.02115.feb2022.fx10`  
**Provider:** Deutscher Wetterdienst Climate Data Center (DWD CDC)  
**Categories:** `germany`, `north_sea`, `windstorm`, `observed_hazard`, `station_timeseries`  
**Spatial scope:** One coastal station, Helgoland 02115, not offshore grid or Germany-wide coverage. Event-active metadata indicates a 10 m above-ground sensor.  
**Temporal scope:** Full UTC interval 18–19 February 2022; FX_10 labels are ends of the preceding 10 minutes, so 18 Feb 00:00 excluded and 20 Feb 00:00 included.  
**Resolution / granularity:** Historical ZIP semicolon archive FX_10 maximum wind speed in m/s by 10-minute interval, with QN and maximum wind direction DX_10 in degrees. Not a 10-minute mean.  
**Potential roles:** `coastal_station_event_gust_check`, `observation_operator_reference_for_station_aligned_wind_models`  
**Access hint:** `dwd_cc_by_4_0_original_event_window_and_instrument_metadata_replayed_no_admission`  
**Authoritative source:** <https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/10_minutes/extreme_wind/>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Bounded validation subset of dwd.cdc.obsgermany-climate-10min-extreme-wind.v24.03, not a new national product. Source: Deutscher Wetterdienst (DWD), historical 10minutenwerte_extrema_wind_02115_20200101_20251231_hist.zip (2292161 bytes SHA-256 2719354d80c24f4a2517dd1c79e16e4e7c473e206f09e37151acf33b9a09d66f) and meta_data/Meta_Daten_zehn_min_fx_02115.zip (10015 bytes SHA-256 430d622dedbdac33b573031936aa336feea85a6173db98011b9885445a8b5e49). Terms https://opendata.dwd.de/climate_environment/CDC/Terms_of_use.pdf CC BY 4.0, identify this derived summary as modified. The uniquely matching Maxwind instrument row covers both dates (20210728–20231027), Ultrasonic Anemometer 2D compact, 10 m above ground. Decoded 288 consecutive complete FX_10 observations, all QN 3 as published, not a blanket scientific quality acceptance. Maximum 31.3 m/s, 18 February 22:10 UTC interval end, DX_10 240 degrees; 39 intervals at or above 25 m/s, 2 at or above 30, none at or above 32.7. Intervals are not independent events; selected window is not a nationwide peak or direct storm-track attribution. Replay exact local files with research_runners/dwd_helgoland_feb2022_v0.py; do not treat absent station data as calm or use a modeled nonidentical wind variable. No raw bytes in Git or model/production admission.
