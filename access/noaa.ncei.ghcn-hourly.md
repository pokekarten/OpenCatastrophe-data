<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: access/noaa.ncei.ghcn-hourly.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source access contract: `noaa.ncei.ghcn-hourly.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. The JSON remains authoritative; this view does not change rights, admission, scientific meaning or execution authority.

**Schema version:** 1.0.0

**Access id:** noaa.ncei.ghcn-hourly

## Source ids

- noaa.ncei.ghcn-hourly

**Provider:** NOAA National Centers for Environmental Information (NCEI)

**Interface type:** http_file

**Status:** documented_only

**Documentation url:** <https://www.ncei.noaa.gov/products/global-historical-climatology-network-hourly>

**Service root:** <https://www.ncei.noaa.gov>

**Api version:** GHCNh version 1; rolling station-year object as pinned by this receipt

## Access scope

- metadata
- catalogue
- sample

## Authentication

**Mode:** none

**Credential reference:** `null`

**Registration url:** `null`

**Secret in repository:** `false`

## Request contract

### Allowed operations

- read_exact_station_year_psv

### Path templates

- /oa/global-historical-climatology-network/hourly/access/by-year/2024/psv/GHCNh_USW00003812_2024.psv

**Parameter rules:** Records one already checked anonymous station-year asset. Offline replay only; no automated access, wider station/year enumeration, mirror or legacy ISD fallback is authorized by this contract.

## Response contract

### Expected media types

- application/octet-stream

**Format:** Provider-native pipe-separated table with station/date, measurements, report type, quality code and source lineage.

**Scientific semantics:** Station wind-speed and gust reports are separate variables in m/s at irregular UTC times. Source-specific QC flags and reporting streams are not interchangeable; missing reports and blank elements are not calm conditions.

## Operational constraints

**Timeout seconds:** `20`

**Max probe bytes:** `1048576`

**Max sample bytes:** `16000000`

**Retry policy:** none

**Rate limit notes:** One exact station-year original was reviewed; no ongoing network acquisition or provider-wide entitlement is implied.

**Mutability notes:** Rolling asset. Receipt pins exact URL, response ETag, Last-Modified, content length and SHA-256. Changed bytes require review.

## Rights and policy

**Dataset rights status:** not_reviewed

**Api terms status:** unknown

**Terms url:** <https://catalog.data.gov/dataset/global-historical-climatology-network-hourly-ghcnh-version-1>

**Commercial automation status:** unknown

**Redistribution status:** unknown

**Notes:** Federal catalogue labels this dataset CC0. Exact KAVL source codes and IDs were checked; wider underlying rights and unattended access have not been independently reviewed. Cite NOAA/NCEI. No network-wide redistribution or model admission.

## Probe contract

**Mode:** none

**Operation:** `null`

**Requires credentials:** `false`

### Expected evidence

_Empty array._

**Implementation decision:** document_only

**Reviewed at:** 2026-12-03

## Evidence urls

- <https://www.ncei.noaa.gov/products/global-historical-climatology-network-hourly>
- <https://catalog.data.gov/dataset/global-historical-climatology-network-hourly-ghcnh-version-1>
- <https://www.ncei.noaa.gov/oa/global-historical-climatology-network/hourly/doc/ghcnh_DOCUMENTATION.pdf>
- <https://www.ncei.noaa.gov/oa/global-historical-climatology-network/hourly/access/by-year/2024/psv/GHCNh_USW00003812_2024.psv>

**Notes:** Offline parser verifies only the pinned airport/2024 original and selected UTC day. No raw bytes may be copied into Git or production storage; no executable network probe.
