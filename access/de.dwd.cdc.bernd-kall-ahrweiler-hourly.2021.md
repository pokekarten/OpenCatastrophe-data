<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: access/de.dwd.cdc.bernd-kall-ahrweiler-hourly.2021.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source access contract: `de.dwd.cdc.bernd-kall-ahrweiler-hourly.2021.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. The JSON remains authoritative; this view does not change rights, admission, scientific meaning or execution authority.

**Schema version:** 1.0.0

**Access id:** de.dwd.cdc.bernd-kall-ahrweiler-hourly.2021

## Source ids

- de.dwd.cdc.bernd-kall-ahrweiler-hourly.2021

**Provider:** Deutscher Wetterdienst Climate Data Center

**Interface type:** http_file

**Status:** documented_only

**Documentation url:** <https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/precipitation/BESCHREIBUNG_obsgermany_climate_hourly_precipitation_de.pdf>

**Service root:** <https://opendata.dwd.de>

**Api version:** Exact historical station archives linked and pinned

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

- read_selected_historical_station_archives

### Path templates

- /climate_environment/CDC/observations_germany/climate/hourly/precipitation/historical/stundenwerte_RR_02497_20040801_20251231_hist.zip
- /climate_environment/CDC/observations_germany/climate/hourly/precipitation/historical/stundenwerte_RR_03490_20040901_20251231_hist.zip

**Parameter rules:** Static documentation for two explicit 2021-containing station archives. Offline replay only; no all-station download, registration, mirror or forecast.

## Response contract

### Expected media types

- application/zip
- application/octet-stream

**Format:** ZIP with hourly semicolon-delimited station file and dated geography metadata.

**Scientific semantics:** Hourly R1 millimeters at source-native UTC labels, two discrete station points; exact label reconstruction, missingness and elevation metadata retained. No rainfall interpolation, prediction, flood depth, or operational admission.

## Operational constraints

**Timeout seconds:** `15`

**Max probe bytes:** `100000`

**Max sample bytes:** `1200000`

**Retry policy:** none

**Rate limit notes:** Two bounded, anonymous downloads observed. No recurring network collection authorized by this record.

**Mutability notes:** Archive contents may be repackaged; exact byte pins must be reverified if an archive changes.

## Rights and policy

**Dataset rights status:** verified

**Api terms status:** same_as_dataset

**Terms url:** <https://creativecommons.org/licenses/by/4.0/>

**Commercial automation status:** unknown

**Redistribution status:** allowed

**Notes:** Use with DWD/CDC attribution under the CC BY 4.0 notice in the product specification. Distinguish derived comparison from provider output. No raw bytes, official-report republication, or production storage authorized.

## Probe contract

**Mode:** none

**Operation:** `null`

**Requires credentials:** `false`

### Expected evidence

_Empty array._

**Implementation decision:** document_only

**Reviewed at:** 2026-12-03

## Evidence urls

- <https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/precipitation/BESCHREIBUNG_obsgermany_climate_hourly_precipitation_de.pdf>
- <https://www.dwd.de/DE/leistungen/besondereereignisse/niederschlag/20210721_bericht_starkniederschlaege_tief_bernd.pdf?__blob=publicationFile&amp;v=6#page=7>
- <https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/precipitation/historical/stundenwerte_RR_02497_20040801_20251231_hist.zip>
- <https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/precipitation/historical/stundenwerte_RR_03490_20040901_20251231_hist.zip>

**Notes:** Exact point rainfall references for model comparisons, not replacement of missing station values or calibration/operational approval.
