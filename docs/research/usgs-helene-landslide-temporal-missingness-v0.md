<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# USGS Helene landslide sample: temporal and missingness semantics

This is a narrow correction to the existing [USGS landslide sample reader](../../research_runners/usgs_helene_landslide_sample_v0.py).
On 2026-12-25 at 10:34:51 UTC, its exact count and feature queries both returned
HTTP 200 and were replayed through the existing source pin and parser:

| Response | Bytes | SHA-256 |
|---|---:|---|
| Independent count | 12 | `4bb1c5565a7c3b37ff5b2fe88ab755ec966e906ebfb1983b2a9f2ac5836ca4f2` |
| Feature points | 6,682 | `6361887780a404b0b288f6ecc99cdcc1689cf7b079c0dbdc200bf50151c4000f` |

The fixed provider paths and all query arguments are emitted by
`python -m research_runners.usgs_helene_landslide_sample_v0 --urls`.
Use the returned `count` and `data` URLs to fetch separate response bodies,
then replay with `python -m research_runners.usgs_helene_landslide_sample_v0
FEATURES_PATH COUNT_PATH`. Original response bodies are not committed: the
public ArcGIS item has `access=public`, but its `licenseInfo` only carries a
non-endorsement notice and its `copyrightText` and `accessInformation` are
empty. The general [USGS copyright guidance](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits)
does not by itself clear all materials contributed to this multi-source
inventory. Keep the two exact byte digests and retrieval instructions; do not
redistribute the response until the exact asset's reuse basis is established.

The selected response contains 50 records and 50 distinct point positions in
the frozen BBOX `[-82.44, 35.58, -82.34, 35.64]`. The service declares `Source`
and `Impact` nullable strings; these 50 records have zero null and zero empty
values for both. The reader now reports null and empty-string counts separately
for later slices and does not turn either into the categorical source value
`NONE`. `UNCLEAR` and `NONE` remain the source's literal labels.

The point coordinates are EPSG:4326 decimal degrees in longitude, latitude
order. The layer metadata has no time dimension, and the selected feature
fields (`FID`, `Source`, `Impact`) contain no per-feature date. The provider's
item description gives a broad Helene context of 2024-09-25 through 2024-09-27
and a mapping period of 2024-09-28 through 2024-10-23. Those windows do not
assign an occurrence date to any particular point. The reader now emits
`feature_event_time=unknown_not_returned_by_selected_fields` and reports the
two separate provider-level context windows.

This inventory is preliminary, records mapped points rather than landslide
footprints, and is not a measure of economic damage, non-occurrence, insured
loss, or a calibrated hazard input.

Focused check: `python -m unittest tests/test_usgs_helene_landslide_sample_v0.py -v`.
