<!-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0 -->
# Connecticut planning-region crosswalk offline validation

The [Census crosswalk](https://www2.census.gov/geo/docs/reference/ct_change/ct_cou_to_cousub_crosswalk.txt)
maps legacy counties through county subdivisions to new planning regions.
The exact source byte SHA-256 is `13ad002564e30e6dcd1df112fdaa985f2cd0cdb908f7f3017cd2723db294cff8`.
The original verifies 8 old county roles, 9 planning-region roles, 169 actual town roles and 5 distinct undefined subdivision roles. The eight glossary entries are not data. The exact nine PEP planning-region roles join to the 1,558,206 statewide July 2025 housing-unit count, not a storm footprint.

Run with locally acquired original bytes (not distributed in this repo):

```sh
python -m research_runners.us_ct_planning_region_crosswalk_v0 ct-crosswalk.txt
python -m unittest discover -s tests -p test_us_ct_planning_region_crosswalk_v0.py
```

The existing PEP housing validator's exact region role output can be passed to
`attach_stock`. It does not allocate a planning-region total among legacy counties.
A relation is not a population/asset weight, event footprint, deduplicated loss, or
model admission. Preserve undefined subdivision and source identifiers. No raw bytes,
private inputs, or new production rights are implied.
