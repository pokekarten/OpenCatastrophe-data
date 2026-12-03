<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: access/noaa.ndbc.stdmet.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source access contract: `noaa.ndbc.stdmet.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. The JSON remains authoritative; this view does not change rights, admission, scientific meaning or execution authority.

**Schema version:** 1.0.0

**Access id:** noaa.ndbc.stdmet

## Source ids

- noaa.ndbc.stdmet

**Provider:** NOAA National Data Buoy Center (NDBC)

**Interface type:** other_documented_machine_interface

**Status:** documented_only

**Documentation url:** <https://www.ndbc.noaa.gov/obsdes.shtml>

**Service root:** <https://dods.ndbc.noaa.gov>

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

- reviewed_station_year_netcdf_sample

### Path templates

- /thredds/fileServer/data/stdmet/42019/42019h2024.nc

**Parameter rules:** One exact NOAA-owned station/year archive was manually retrieved via THREDDS fileServer for offline scientific assessment. The repository runner takes a local file only, pins its byte length and SHA-256, and assesses 30 hours. No scheduled or generalized retrieval is provided.

## Response contract

### Expected media types

- application/x-netcdf

**Format:** Pinned 2,955,116-byte NetCDF classic archive, COARDS, one-point station axes, seconds since Unix epoch in UTC.

**Scientific semantics:** Native anemometer-height offshore wind speed and gust are distinct fields; report cadence is not averaging time. Sea-level pressure is hPa; significant wave height is in metres and has a different availability count. Archive fill sentinels must not be interpreted as physical zero. See the candidate and replay for event limits.

## Operational constraints

**Timeout seconds:** `60`

**Max probe bytes:** `4000000`

**Max sample bytes:** `4000000`

**Retry policy:** bounded_backoff

**Rate limit notes:** No generalized or scheduled requests are enabled. This work performed one successful exact archive retrieval.

**Mutability notes:** A station-year URL is not immutable; original size and SHA-256 are frozen in the offline replay. Current station metadata need not match a historical deployment.

## Rights and policy

**Dataset rights status:** verified

**Api terms status:** unknown

**Terms url:** <https://www.weather.gov/disclaimer>

**Commercial automation status:** unknown

**Redistribution status:** unknown

**Notes:** For NOAA-owned buoy 42019 only: NOAA/NWS publishes federal material as public domain unless otherwise marked; NHC Table 3 identifies station 42019 as NOAA and the archive carries NOAA NDBC station metadata. Credit NOAA/NDBC, do not imply endorsement or present modification as official. No general station ownership, commercial scripted acquisition, third-party raw asset rights or network-wide redistribution determination is made.

## Probe contract

**Mode:** none

**Operation:** `null`

**Requires credentials:** `false`

### Expected evidence

_Empty array._

**Implementation decision:** document_only

**Reviewed at:** 2026-12-03

## Evidence urls

- <https://dods.ndbc.noaa.gov/thredds/fileServer/data/stdmet/42019/42019h2024.nc>
- <https://www.ndbc.noaa.gov/station_history.php?station=42019>
- <https://www.ndbc.noaa.gov/obsdes.shtml>
- <https://www.ndbc.noaa.gov/faq/adjust_wind.shtml>
- <https://prod-east-nhc.woc.noaa.gov/data/tcr/AL022024_Beryl.pdf#page=22>
- <https://www.weather.gov/disclaimer>

**Notes:** Original replay of one bounded Beryl window completed with SciPy 1.17.0; source and sample attested in the offline runner, no raw bytes retained in Git. Documented-only is the automatic access decision, not a statement that the local original replay is untested. Suitable as one offshore observation reference only; not admitted to models.
