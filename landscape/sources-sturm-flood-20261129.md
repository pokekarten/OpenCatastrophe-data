<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: landscape/sources-sturm-flood-20261129.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source landscape: `sources-sturm-flood-20261129.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. It does not create a second source of truth or change admission, rights or scientific-review state.

**Schema version:** `1.0.0`  
**Review date:** `2026-11-29`  
**Purpose:** Non-admission discovery of STURM-Flood source data and related pretrained model assets.

**Entries:** 3

## STURM-Flood v1.0.0

**Candidate ID:** `weo.sturm-flood.zenodo.12748983`  
**Provider:** Nicla Notarangelo / WEO SAS / Zenodo  
**Categories:** `flood`, `remote_sensing`, `event_extent`  
**Spatial scope:** Global; 60 publisher-reported flood events  
**Temporal scope:** Release 2024-07-16; individual event dates not independently checked  
**Resolution / granularity:** 128 x 128 tiles at 10 m; 21602 Sentinel-1 and 2675 Sentinel-2 tiles reported  
**Potential roles:** `historical_flood_extent_mapping`, `event_level_segmentation_benchmark`  
**Access hint:** `public_cc_by_4_metadata_confirmed_archive_unverified`  
**Authoritative source:** <https://zenodo.org/api/records/12748983>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Publisher API confirms CC BY 4.0, Dataset.zip 3985215183 bytes and MD5 0e4172e74a4cf2e4c608c14d1588d1d9; upstream Sentinel and CEMS rights remain to be reviewed. 2026-12-02 bounded original evidence: 21602 Sentinel-1 and 2675 Sentinel-2 exact image/mask stem pairs across 60 EMS activations (16 shared across sensors); no unpaired, ambiguous, or unrecognized TIFF paths. Pair inventory SHA-256 c008e61388d28ec6413098bc96281e2817e33f6db1780a2856251ebfbac11e76. One original Sentinel-1 pair passed local ZIP header, size, CRC and GDAL grid checks: 128x128, 10 m, EPSG:32632, two Float32 image bands and one Byte mask band, observed codes 0/2/5 and declared mask NoData 99. Full TIFF coverage, capture timing, complete mask codebook, independent activation holdout, dry controls and upstream rights remain unverified. CEMS-derived labels are not independent CEMS validation; extent is not depth or insured loss.

## STURM-Flood Sentinel-1 U-Net

**Candidate ID:** `weo.sturm-flood.zenodo.15189665`  
**Provider:** WEO SAS / Zenodo  
**Categories:** `flood`, `remote_sensing`, `model_weights`  
**Spatial scope:** Transferability outside training events unverified  
**Temporal scope:** Linked to STURM-Flood v1.0.0; model release pinned by record ID  
**Resolution / granularity:** Pretrained Sentinel-1 segmentation model archive  
**Potential roles:** `flood_extent_inference_research`  
**Access hint:** `public_cc_by_4_metadata_confirmed_archive_unverified`  
**Authoritative source:** <https://zenodo.org/api/records/15189665>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Publisher metadata reports CC BY 4.0 and 1757682388 bytes. Model weights not downloaded or executed; upstream rights, safe checkpoint format and event-level independent validation unresolved. Not an independent hazard or loss dataset.

## STURM-Flood Sentinel-2 U-Net

**Candidate ID:** `weo.sturm-flood.zenodo.15189634`  
**Provider:** WEO SAS / Zenodo  
**Categories:** `flood`, `remote_sensing`, `model_weights`  
**Spatial scope:** Transferability outside training events unverified  
**Temporal scope:** Linked to STURM-Flood v1.0.0; model release pinned by record ID  
**Resolution / granularity:** Pretrained Sentinel-2 segmentation model archive  
**Potential roles:** `flood_extent_inference_research`  
**Access hint:** `public_cc_by_4_metadata_confirmed_archive_unverified`  
**Authoritative source:** <https://zenodo.org/api/records/15189634>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Publisher metadata reports CC BY 4.0 and 686663591 bytes. Model weights not downloaded or executed; upstream rights, safe checkpoint format and event-level independent validation unresolved. Not an independent hazard or loss dataset.
