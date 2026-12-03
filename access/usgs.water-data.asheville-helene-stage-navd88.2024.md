<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0

GENERATED FILE — DO NOT EDIT DIRECTLY
Canonical source: access/usgs.water-data.asheville-helene-stage-navd88.2024.json
Renderer: scripts/render_public_views.py
Change the canonical JSON and run `python scripts/render_public_views.py --write`.
-->

# Source access contract: `usgs.water-data.asheville-helene-stage-navd88.2024.json`

> This Markdown file is a deterministic human-readable projection of the canonical JSON file named above. The JSON remains authoritative; this view does not change rights, admission, scientific meaning or execution authority.

**Schema version:** 1.0.0

**Access id:** usgs.water-data.asheville-helene-stage-navd88.2024

## Source ids

- usgs.water-data.asheville-helene-stage-navd88.2024

**Provider:** NOAA National Centers for Environmental Information

**Interface type:** other_documented_machine_interface

**Status:** documented_only

**Documentation url:** <https://api.waterdata.usgs.gov/docs/ogcapi/>

**Service root:** <https://api.waterdata.usgs.gov>

**Api version:** USGS Water Data OGC API v0 (exact receipt; see provider migration notes)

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

- read_exact_location_metadata
- read_selected_window_and_parameter

### Path templates

- /ogcapi/v0/collections/continuous/items
- /ogcapi/v0/collections/monitoring-locations/items/USGS-03451500

**Parameter rules:** Documentation only for station USGS-03451500, continuous 00065 and 63160, 2024-09-27T18:00:00Z to 2024-09-28T02:00:00Z inclusive, limit 100. No pagination, provider key, broader event data, third-party photo/field note, or automated scheduled access.

## Response contract

### Expected media types

- application/json

**Format:** USGS FeatureCollections for continuous results and one Feature for monitoring metadata.

**Scientific semantics:** 00065 local gage height and 63160 water-surface elevation relative to NAVD88, both in feet. Same gauge and exact timestamps, not independent observations. Neither is depth over terrain, a discharge or an inundation footprint.

## Operational constraints

**Timeout seconds:** `12`

**Max probe bytes:** `100000`

**Max sample bytes:** `300000`

**Retry policy:** none

**Rate limit notes:** Three bounded anonymous public GETs completed for the designated location/window. No provider API key or scheduled live request is needed for offline replay.

**Mutability notes:** Both records may be revised even after approval, response envelope timestamps roll, and the API version may change. Pin exact response size and SHA-256 on any future permitted requalification.

## Rights and policy

**Dataset rights status:** verified

**Api terms status:** unknown

**Terms url:** <https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits>

**Commercial automation status:** unknown

**Redistribution status:** allowed

**Notes:** USGS-created observations and location metadata are U.S. public domain; credit USGS. Scope does not extend to third-party material, photographs, names or notes. No external byte persistence or automated access authorized.

## Probe contract

**Mode:** none

**Operation:** `null`

**Requires credentials:** `false`

### Expected evidence

_Empty array._

**Implementation decision:** document_only

**Reviewed at:** 2026-12-03

## Evidence urls

- <https://api.waterdata.usgs.gov/docs/ogcapi/>
- <https://waterdata.usgs.gov/monitoring-location/USGS-03451500/>
- <https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits>
- <https://api.waterdata.usgs.gov/ogcapi/v0/collections/monitoring-locations/items/USGS-03451500?f=json>

**Notes:** Three original responses reproduced offline. No scientific claim beyond matched one-gauge observations and datum reconciliation. No raw bytes or admitted model data.
