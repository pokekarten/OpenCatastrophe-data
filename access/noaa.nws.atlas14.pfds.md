<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: access/noaa.nws.atlas14.pfds.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source access contract: `noaa.nws.atlas14.pfds.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. The JSON remains authoritative; this view does not change rights, admission, scientific meaning or execution authority.

**Schema version:** 1.0.0

**Access id:** noaa.nws.atlas14.pfds

## Source ids

- noaa.nws.atlas14.pfds

**Provider:** NOAA National Centers for Environmental Information

**Interface type:** http_file

**Status:** documented_only

**Documentation url:** <https://www.weather.gov/owp/hdsc_faqs>

**Service root:** <https://hdsc.nws.noaa.gov>

**Api version:** Atlas 14 Volume 2 Version 3; AMS metric point depth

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

- read_selected_point_csv
- read_selected_point_literal_table

### Path templates

- /cgi-bin/new/fe_text_mean.csv
- /cgi-bin/new/cgi_readH5.py

**Parameter rules:** Documentation only for exact point latitude 35.4317, longitude -82.5378, data=depth, units=metric, series=ams; type=pf on cgi_readH5.py only. Do not execute provider script text. Other points, products, credentials, continuous crawling and requester-paid access are outside the contract.

## Response contract

### Expected media types

- text/html

**Format:** Despite the observed media type, exact delivery bodies were a CSV attachment and a table of literal arrays with product identifiers. Never use HTML rendering or JavaScript execution to parse them.

**Scientific semantics:** Stationary annual maximum point precipitation depth with 90% confidence bounds, millimeters, exact duration and discrete AEP. No rainfall observation or areal estimate, forecast, hydrology, losses or model admission.

## Operational constraints

**Timeout seconds:** `15`

**Max probe bytes:** `100000`

**Max sample bytes:** `100000`

**Retry policy:** none

**Rate limit notes:** Two bounded GETs completed for the exact point. No scheduled production acquisition is authorized by this record.

**Mutability notes:** CSV date and both runtime fields can change between calls; retain fresh receipt and hashes if requalifying. The exact numerical basis is product volume/version, point, unit, duration and AMS/AEP identity.

## Rights and policy

**Dataset rights status:** verified

**Api terms status:** separate_reviewed

**Terms url:** <https://www.weather.gov/disclaimer>

**Commercial automation status:** unknown

**Redistribution status:** allowed

**Notes:** HDSC FAQ 2.9 explicitly permits reuse of Atlas 14 with appropriate reference. Cite NOAA/NWS HDSC and Bonnin et al., Atlas 14 Volume 2 Version 3. No endorsement, alteration presented as official, bulk automation, or raw data persistence authorized by this record.

## Probe contract

**Mode:** none

**Operation:** `null`

**Requires credentials:** `false`

### Expected evidence

_Empty array._

**Implementation decision:** document_only

**Reviewed at:** 2026-12-03

## Evidence urls

- <https://hdsc.nws.noaa.gov/pfds/>
- <https://www.weather.gov/owp/hdsc_faqs>
- <https://www.weather.gov/disclaimer>
- <https://repository.library.noaa.gov/view/noaa/22610>
- <https://hdsc.nws.noaa.gov/cgi-bin/new/fe_text_mean.csv?lat=35.4317&amp;lon=-82.5378&amp;data=depth&amp;units=metric&amp;series=ams>
- <https://hdsc.nws.noaa.gov/cgi-bin/new/cgi_readH5.py?lat=35.4317&amp;lon=-82.5378&amp;type=pf&amp;data=depth&amp;units=metric&amp;series=ams>

**Notes:** Both originals replayed offline; typed research reference only. Keep the distinction between rights and scope-specific scientific use; no source bytes or admitted model data in Git.
