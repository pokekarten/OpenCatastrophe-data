<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: landscape/sources-usgs-helene-landslide-20261203.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source landscape: `sources-usgs-helene-landslide-20261203.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. It does not create a second source of truth or change admission, rights or scientific-review state.

**Schema version:** `1.0.0`  
**Review date:** `2026-12-03`  
**Purpose:** Non-admission evidence: bounded original USGS landslide occurrence evidence for a 2024 Helene case study; not an observed absence, damage benchmark or model admission.

**Entries:** 1

## USGS Hurricane Helene landslide point service: bounded Swannanoa sample

**Candidate ID:** `us.usgs.helene.2024.landslides.swannanoa.point-service`  
**Provider:** U.S. Geological Survey Landslide Hazards Program / LASER and published mapping collaborators  
**Categories:** `united_states`, `landslide`, `observed_hazard`, `event_validation`, `gis`  
**Spatial scope:** WGS84 longitude/latitude envelope -82.44,35.58,-82.34,35.64 near Swannanoa, North Carolina; not the full Southern Appalachians inventory.  
**Temporal scope:** Occurrence attributed to the 25–27 September 2024 event window; selected service fields do not give point acquisition or failure times. Service mutable: dataLastEditDate reported 2025-09-08T16:08:39.240Z in checked layer metadata.  
**Resolution / granularity:** Mapped occurrence points; source codes may combine multiple observation methods. No footprint, mapping-support mask, horizontal point uncertainty or time per observation proven.  
**Potential roles:** `regional_positive_landslide_occurrence_reference`, `rain_triggered_landslide_susceptibility_spot_check_candidate`  
**Access hint:** `direct_official_usgs_linked_arcgis_original_bounded_public_point_query_no_admission`  
**Authoritative source:** <https://www.usgs.gov/programs/landslide-hazards/science/2024-hurricane-helene-landslide-hazards>  
**Review state:** candidate `evidence_checked`; rights `not_reviewed`; scientific `not_reviewed`; admission `not_admitted`.

**Note:** Use the USGS-linked landslide point feature service (layer zero) and DOI https://doi.org/10.5066/P14CHGKS for related reviewed release context; not a claim that the mutable service is byte-identical to the ZIP or contains the same inventory. Source credit USGS and collaborators; https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits covers USGS-produced data in the U.S. and excludes separately held third-party content. No underlying imagery or point coordinates redistributed and no downstream rights admission. Replaying two exact originals with research_runners/usgs_helene_landslide_sample_v0.py verified 6682-byte feature JSON (SHA-256 6361887780a404b0b288f6ecc99cdcc1689cf7b079c0dbdc200bf50151c4000f) and separate 12-byte count (SHA-256 4bb1c5565a7c3b37ff5b2fe88ab755ec966e906ebfb1983b2a9f2ac5836ca4f2). All 50 FIDs and point positions distinct; no transfer truncation. As-published impact labels Road 14, Building 11, Various 5, Other 1, NONE 6 and UNCLEAR 13; these are neither damage counts nor paid losses. Completeness of the matching query does not prove complete landslide detection. The USGS reviewed inventory documents small slides under canopy and imagery limits. A positive occurrence check is possible; map absence, independent holdout, spatial completeness, damage/depth and frequency scoring are not established. Before quantitative validation identify verified search coverage and avoid shared training sources.
