<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: access/usgs.3dep.seamless-third-arcsecond-dem.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source access contract: `usgs.3dep.seamless-third-arcsecond-dem.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. The JSON remains authoritative; this view does not change rights, admission, scientific meaning or execution authority.

**Schema version:** 1.0.0

**Access id:** usgs.3dep.seamless-third-arcsecond-dem

## Source ids

- usgs.3dep.seamless-third-arcsecond-dem

**Provider:** U.S. Geological Survey / The National Map (TNM staged product)

**Interface type:** http_file

**Status:** documented_only

**Documentation url:** <https://data.usgs.gov/datacatalog/data/USGS%3A3a81321b-c153-416f-98b7-cc8e5f0e17c3>

**Service root:** <https://prd-tnm.s3.amazonaws.com>

**Api version:** `null`

## Access scope

- sample

## Authentication

**Mode:** none

**Credential reference:** `null`

**Registration url:** `null`

**Secret in repository:** `false`

## Request contract

### Allowed operations

- reviewed_one_native_tiff_block_and_metadata

### Path templates

- /StagedProducts/Elevation/13/TIFF/current/n36w083/USGS_13_n36w083.tif
- /StagedProducts/Elevation/13/TIFF/current/n36w083/USGS_13_n36w083.xml

**Parameter rules:** Manual validated sample only. Exact TIFF GET ranges bytes=0-262143 and bytes=271155171-271933778. Require HTTP 206 with exact span/481732380 total, image/tiff, same ETag "2d0ed9c4dd7468f1ee30798073c9dae9-92", and exact lengths 262144 and 778608. Bind the second request to that ETag with If-Match. Separately retrieve 14525-byte FGDC XML and match all three SHA-256 values in offline runner. Do not fetch a full tile, follow redirects, or schedule generic acquisition.

## Response contract

### Expected media types

- image/tiff
- application/xml
- text/xml

**Format:** Little-endian classic GeoTIFF prefix and one authenticated 512 x 512 encoded LZW block, plus companion FGDC XML.

**Scientific semantics:** Primary-size Float32 native raster (no resampling); fixed 96 x 96 pixel window within one authenticated block, EPSG:4269 geographic NAD83; NAVD88 metres per exact FGDC metadata, NoData -999999. No claim for other blocks, topography at event time, building height, flood depth or losses.

## Operational constraints

**Timeout seconds:** `25`

**Max probe bytes:** `1048576`

**Max sample bytes:** `2097152`

**Retry policy:** bounded_backoff

**Rate limit notes:** No generalized scheduled acquisition; only the bounded successful original sample was reviewed.

**Mutability notes:** Current path may be replaced. ETag is only a multipart response identifier, not whole-file SHA-256. Companion XML links the versioned historical path; the replay pins the actual current-response ranges with SHA-256 and exact XML.

## Rights and policy

**Dataset rights status:** verified

**Api terms status:** unknown

**Terms url:** `null`

**Commercial automation status:** unknown

**Redistribution status:** unknown

**Notes:** USGS Science Data Catalog identifies this 1/3 arc-second 3DEP product family as public domain. The exact tile XML asks for credit, changes to be labelled and no implication of USGS endorsement. Scope is this exact reviewed original sample and derivative metadata only; no service automation or broader scope is inferred.

## Probe contract

**Mode:** none

**Operation:** `null`

**Requires credentials:** `false`

### Expected evidence

_Empty array._

**Implementation decision:** document_only

**Reviewed at:** 2026-12-03

## Evidence urls

- <https://data.usgs.gov/datacatalog/data/USGS%3A3a81321b-c153-416f-98b7-cc8e5f0e17c3>
- <https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n36w083/USGS_13_n36w083.tif>
- <https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n36w083/USGS_13_n36w083.xml>
- <https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/historical/n36w083/USGS_13_n36w083_20220512.tif>
- <https://www.usgs.gov/faqs/can-national-map-data-be-downloaded-direct-links>

**Notes:** Original range and metadata acquisition plus offline pixel read succeeded. Status remains documented_only for scheduled acquisition and no raw data bytes are retained in Git. For replay use research_runners/usgs_3dep_n36w083_native_window_v0.py with the three local response files.
