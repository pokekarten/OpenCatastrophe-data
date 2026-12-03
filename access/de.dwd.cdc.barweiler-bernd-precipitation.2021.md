<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: access/de.dwd.cdc.barweiler-bernd-precipitation.2021.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source access contract: `de.dwd.cdc.barweiler-bernd-precipitation.2021.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. The JSON remains authoritative; this view does not change rights, admission, scientific meaning or execution authority.

**Schema version:** 1.0.0

**Access id:** de.dwd.cdc.barweiler-bernd-precipitation.2021

## Source ids

- de.dwd.cdc.barweiler-bernd-precipitation.2021

**Provider:** Deutscher Wetterdienst Climate Data Center

**Interface type:** http_file

**Status:** documented_only

**Documentation url:** <https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/10_minutes/precipitation/BESCHREIBUNG_obsgermany-climate-10min-precipitation_de.pdf>

**Service root:** <https://opendata.dwd.de>

**Api version:** Exact historical station archives pinned in the replay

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

- read_exact_station_precipitation_archives

### Path templates

- /climate_environment/CDC/observations_germany/climate/10_minutes/precipitation/historical/10minutenwerte_nieder_03660_20200101_20251231_hist.zip
- /climate_environment/CDC/observations_germany/climate/hourly/precipitation/historical/stundenwerte_RR_03660_19950901_20251231_hist.zip

**Parameter rules:** Offline replay of two pinned archive files only. No near-real-time stream, station enumeration, credentials or automated recurring download authorized.

## Response contract

### Expected media types

- application/zip
- application/octet-stream

**Format:** ZIP with DWD semicolon-delimited station product member; hourly archive also contains station/device metadata.

**Scientific semantics:** Ten-minute RWS_10 and hourly R1 observations in millimeters at source-native UTC labels. Point only; missing sentinel and absent label cannot be zero.

## Operational constraints

**Timeout seconds:** `15`

**Max probe bytes:** `100000`

**Max sample bytes:** `1500000`

**Retry policy:** none

**Rate limit notes:** Two bounded, anonymous historical archive GETs executed. No automatic scraping or wider traffic authorized.

**Mutability notes:** Historical archives/metadata may be repackaged; require exact hash attestation before accepting new bytes.

## Rights and policy

**Dataset rights status:** verified

**Api terms status:** same_as_dataset

**Terms url:** <https://creativecommons.org/licenses/by/4.0/>

**Commercial automation status:** unknown

**Redistribution status:** allowed

**Notes:** Both exact product guides declare CC BY 4.0. Attribute Deutscher Wetterdienst / Climate Data Center; identify the extraction and cadence comparison as OpenCatastrophe-derived, not original DWD output. Scope does not permit persistence of source bytes here or model admission.

## Probe contract

**Mode:** none

**Operation:** `null`

**Requires credentials:** `false`

### Expected evidence

_Empty array._

**Implementation decision:** document_only

**Reviewed at:** 2026-12-03

## Evidence urls

- <https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/10_minutes/precipitation/BESCHREIBUNG_obsgermany-climate-10min-precipitation_de.pdf>
- <https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/precipitation/BESCHREIBUNG_obsgermany_climate_hourly_precipitation_de.pdf>
- <https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/10_minutes/precipitation/historical/10minutenwerte_nieder_03660_20200101_20251231_hist.zip>
- <https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/precipitation/historical/stundenwerte_RR_03660_19950901_20251231_hist.zip>

**Notes:** Pinned offline source qualification only. No full storm input: the event-day source gap must remain explicit.
