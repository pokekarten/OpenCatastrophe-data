<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# Camp Fire 2018: keep three acreage measures separate

Use one archived HTTP response as a **mapped-boundary geometry diagnostic**,
not a burn-severity grid, an unburned/absent mask, or insurer loss evidence.

- Credit [USGS and USDA Forest Service MTBS](https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_MTBS_01/MapServer/71).
  The federal layer is publicly distributed through the
  [Forest Service Geodata Clearinghouse](https://data.fs.usda.gov/geodata/).
  No permission is inferred for imagery, other products or redistribution;
  no original coordinates or files are committed.
- Query that exact layer's `/query` with
  `where=FIRE_ID='CA3982012144020181108'`,
  `outFields=FIRE_ID,FIRE_NAME,YEAR,STARTMONTH,STARTDAY,FIRE_TYPE,ACRES,ASMNT_TYPE,MAP_PROG`,
  `returnGeometry=true`, `outSR=4326`, and `f=geojson`. A separate exact name/date
  attributes probe identified the event; pagination was not supported. The
  response is a 1,059,250-byte bounded acquisition pinned by SHA-256 in the
  replay, not an immutable version claim about the service.
- One feature, November 8, 2018, Wildfire, Extended assessment. One valid
  MultiPolygon, four components, no interior rings encoded in this response.

```sh
python -m research_runners.usfs_mtbs_camp_2018_boundary_v0 <camp-response.geojson>
```

| Measurement | Acres |
| --- | ---: |
| CAL FIRE incident reporting | 153,336 |
| MTBS attribute | 153,619 |
| EPSG:3310 California Albers polygon area | 153,686.370920 |
| WGS84 geodesic polygon area | 153,686.370436 |

The incident figure comes from the [official CAL FIRE incident page](https://www.fire.ca.gov/incidents/2018/11/8/camp-fire/).
It is not a second geometry measurement. The geometry confirms that copying
the attribute would not reproduce the mapped response's area (difference
about 67.37 acres); replacing the incident value would change its definition
(difference from polygon about 350.37 acres). The cause of the discrepancies
has not been resolved. No per-pixel burn coverage, ground observations, absence
labels, nationwide completeness, event frequency, catastrophe-model input
admission, or production update follows from this diagnostic.
