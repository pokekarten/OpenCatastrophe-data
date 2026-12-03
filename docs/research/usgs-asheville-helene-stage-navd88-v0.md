<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# Helene: French Broad gauge stage and NAVD88 elevation at Asheville

**Qualified purpose:** comparison of a hydraulic model's water-surface elevation
in NAVD88 at the reference gauge, at matched times only. The gauge is
[USGS-03451500, French Broad River at Asheville](https://waterdata.usgs.gov/monitoring-location/USGS-03451500/).
These are USGS produced observations; see [USGS Copyrights and Credits](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits)
and credit USGS. No source bytes, automated scheduled acquisition, or operational
model admission in this change.

Three bounded anonymous HTTP 200 originals from [USGS Water Data APIs](https://api.waterdata.usgs.gov/),
obtained 2026-12-03 UTC:

| Original | Bytes | SHA-256 |
| --- | ---: | --- |
| [00065 gage height](https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items?f=json&monitoring_location_id=USGS-03451500&parameter_code=00065&datetime=2024-09-27T18%3A00%3A00Z%2F2024-09-28T02%3A00%3A00Z&limit=100) | 18175 | `dc864d1111092ca2881dfe7baa2f2c2e01ebd724ffa0f7d5530569e33a4ba9cb` |
| [63160 NAVD88 water-surface elevation](https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items?f=json&monitoring_location_id=USGS-03451500&parameter_code=63160&datetime=2024-09-27T18%3A00%3A00Z%2F2024-09-28T02%3A00%3A00Z&limit=100) | 18243 | `04079cde16ec2ed5b4b1a60bbbcdce000ee4dae5f0cbda180c03aa7e47dd83ae` |
| [Monitoring location metadata](https://api.waterdata.usgs.gov/ogcapi/v0/collections/monitoring-locations/items/USGS-03451500?f=json) | 2825 | `e2bc186c208e32e4de5fdc5327e872959d54cdb53a452f1ffdc15e393aad5666` |

Both series returned exactly 34 Approved, unqualified values in feet, bound to
separate published series IDs and the same location. Among 33 regular 15-minute
timestamps from 27 September 18:00 to 28 September 02:00 UTC inclusive, the
largest gage height is **24.67 ft** at **21:30 UTC**. The report at **21:38 UTC**
lies off that grid and is larger, **24.82 ft**, equivalent to **1974.75 ft NAVD88**.
The difference of **1949.93 ft** is constant across all 34 original pairs and
agrees with the separate station metadata. Its recorded altitude accuracy is
0.09 ft; this is not an uncertainty interval for the peak water level. Published
point coordinates are longitude −82.5780555555556, latitude 35.6088888888889;
the [USGS metadata schema](https://api.waterdata.usgs.gov/ogcapi/v0/collections/monitoring-locations/schema?f=html)
distinguishes publication in WGS84 from the original horizontal datum NAD83.

Replay: `python research_runners/usgs_asheville_helene_stage_navd88_v0.py 00065.json 63160.json site.json`.
Output preserves exact decimal feet and UTC times; recheck current USGS API
versions and repin future responses rather than accepting different bytes.
Site elevation and gage height are **not depth over terrain**. The two
series are not independent measurements. This is the highest value within a
bounded window, not a new whole-event peak search. Do not assign a discharge,
land inundation mask, model skill, or insured loss from the offset check.
