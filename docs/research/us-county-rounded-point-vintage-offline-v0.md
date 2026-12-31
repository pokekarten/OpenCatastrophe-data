<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# County boundary vintage: rounded point uncertainty

This bounded pilot uses original public US Census TIGER/Line nationwide county
archives, 2025 and 2026, selected Connecticut, New Jersey and New York.
The two releases are independently hashed; the runner refuses other byte
editions. Official download pattern:

- https://www2.census.gov/geo/tiger/TIGER2025/COUNTY/tl_2025_us_county.zip
- https://www2.census.gov/geo/tiger/TIGER2026/COUNTY/tl_2026_us_county.zip

Use local files only (GDAL ogr2ogr and Shapely required):
```sh
python -m research_runners.us_county_rounded_point_vintage_v0 2025.zip 2026.zip
```

The pilot verifies each 92-county roster and exact source GEOID/ANSI/name
identity. It creates one geometry-derived synthetic representative point per
2025 county, rounds to hundredths of a degree, and requires the entire
conditional 0.0051-degree envelope to have exactly one polygon candidate
in both years, with matching GEOID. The 0.0001-degree guard is a stated
pilot assumption, not a source measurement uncertainty claim.

Actual original-file run: 92/92 synthetic points had the expected unique
county in both vintages. Synthetic counterexamples check boundary, partial
coverage, no candidate and unsupported precision. No original geometry,
coordinates or real asset locations are retained. County polygons can include
legal waters; this does not prove land exposure. Same codes and a local
point match do not establish countrywide boundary equivalence, actual
building location, insurance loss or any usage admission.
