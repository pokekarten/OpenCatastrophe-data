<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: landscape/sources-jma-noto-strong-motion-20261203.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source landscape: `sources-jma-noto-strong-motion-20261203.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. It does not create a second source of truth or change admission, rights or scientific-review state.

**Schema version:** `1.0.0`  
**Review date:** `2026-12-03`  
**Purpose:** Non-admission evidence for two JMA-operated strong-motion station records, not an independently held-out ground-motion validation set.

**Entries:** 1

## JMA Noto 2024 strong-motion waveforms for Ushitsu 42325 and Wajima 47600

**Candidate ID:** `jp.jma.kyoshin.noto2024.strong-motion.42325-47600`  
**Provider:** Japan Meteorological Agency  
**Categories:** `japan`, `earthquake`, `observed_hazard`, `ground_motion`  
**Spatial scope:** Two JMA-operated stations from a selected-event publication; not local-authority starred stations, a station census, an area-wide peak or an unbiased site sample.  
**Temporal scope:** JMA 1 January 2024 Noto 16:10 event page. Header start 16:10:00; 30,000 recorded samples per station at 100 Hz, 0 to 299.99 s relative to header. No assertion that all signal can be assigned to the mainshock alone.  
**Resolution / granularity:** Three simultaneous NS/EW/UD acceleration channels in gal (cm/s²); full-record discrete peaks and component definitions are kept separate.  
**Potential roles:** `station_ground_motion_metric_replay`, `future_matched_station_and_component_benchmark`  
**Access hint:** `jma_stations_original_replayed_specific_no_raw_third_party_transfer_no_admission`  
**Authoritative source:** <https://www.data.jma.go.jp/eqev/data/kyoshin/jishin/2401011610_noto/index.html>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Source: Japan Meteorological Agency. The special strong-motion terms at https://www.data.jma.go.jp/eqev/data/kyoshin/jishin/index.html prohibit providing the source data to third parties and require attribution of public results; only the two unstarred JMA stations were processed and no waveforms are stored or distributed in Git. Original acc20240101000142325.csv 636053 bytes SHA-256 f72201bbaae50a899e6783dc4fb4d4490af6407759dea3f5fd5cc1359ca3d174 and acc20240101000147600.csv 642454 bytes SHA-256 7226d8592d0d3ca6536ae92fb10c7761ff126e955313dbaf6641f54cfc9cda33, linked on the authoritative event page. Full-record absolute NS/EW/UD at 42325: 255.200/325.933/584.327 gal; at 47600: 452.245/579.289/763.507 gal. Horizontal simultaneous-vector peaks 383.676/608.472 gal at elapsed 28.59/35.97 s; three-component vector peaks 591.544/795.752 gal at 31.12/33.78 s. The event page warns table maxima can use an intensity subwindow; the replay is not a table replication. Horizontal vector, larger of the two component peaks, and RotD50 are not interchangeable. The nearby earlier origins documented by the independent JMA bulletin product are not separated here; no claim of independence from ShakeMap inputs, rupture calibration or model admission. Replay with research_runners/jma_noto_strong_motion_v0.py using both local originals. ShakeMap v10 us6000m0xl input roster screened with research_runners/usgs_noto_jma_station_crosswalk_v0.py, using its original stationlist.json and info.json from https://earthquake.usgs.gov/product/shakemap/us6000m0xl/us/1710009202676/download/. Source: U.S. Geological Survey; no third-party input rows redistributed, see https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits. Both files agree on 404 instrumental BO and 12 macroseismic DYFI rows. Neither JMA station has an exact published instrument ID match or an instrument within the diagnostic 1 km threshold. Nearest published instrument distances (spherical point-to-point, not rupture distance) are 9.3574 km for 42325 and 1.1211 km for 47600. Absence by direct ID and proximity in the published file is not independent model provenance: aliases, near-site spatial dependence and use in event-specific calibration are unresolved. A separate two-site interface diagnostic uses USGS ShakeMap v10 grid.xml, 7559752 bytes SHA-256 c93c08868b5e79d6141bef44d141dee6c8930ef40805c24803480d046b072a81. The 416 by 324 rectangular grid has 134784 unique nodes; PGA is supplied in %g. Per the USGS product specification https://ghsc.code-pages.usgs.gov/hazdev/pdl/userguide-3.5.5/products/known-types/shakemap.html, the grid represents greater-of-two-horizontal, so compare to the larger absolute NS/EW sample peak (not the simultaneous horizontal norm). Using standard gravity 980.665 gal and bilinear interpolation on the published node coordinates: model 74.754 vs JMA 33.236 %g at 42325, and model 114.975 vs JMA 59.071 %g at 47600. Differences 41.518 and 55.904 percentage points of g computed before rounding. Replay with python -m research_runners.usgs_noto_jma_pga_grid_v0 using the exact local grid; it reuses the already checked JMA component maxima. Unverified station conditions, instrument processing and nearby input dependence mean these are diagnostics, not calibration, skill scores or causal attribution.
