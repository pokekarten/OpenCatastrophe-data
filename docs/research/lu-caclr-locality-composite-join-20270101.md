<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->
# Luxembourg CACLR locality composite-key audit

The [ACT national locality and street register](https://data.public.lu/en/datasets/registre-national-des-localites-et-des-rues/) provides reference names and identifiers, not geographic coordinates. The original 21 December 2026 edition was retrieved on 1 January 2027: 1,957,782 bytes, SHA-256 `70d32cbb247539269e38c6fe79ec9bffa95675242339b778ab3b45f1beeca795`. The precise original URL is pinned in the runner. This research does not redistribute the archive or any address, locality or household-level records.

Only four reference members are inspected. Across 132 commune rows, commune codes alone give only 17 distinct values, whereas the canton+commune composite gives 132 distinct keys. All 590 unique locality IDs join on the composite, with 104 distinct locality-side composite keys and no unmatched references. For the matching commune terminal suffix O/N (literal meaning not interpreted), there are 565 blank locality end-date rows with O, 20 nonblank with O and 5 nonblank with N. The 13 source canton roles and 3 legacy district roles are register categories, not guaranteed present administrative boundaries.

The official [localities with coordinates](https://data.public.lu/en/datasets/liste-des-localites-avec-coordonnees/) is a complementary source for point-label reference and LAU2 identifiers. Its metadata API returned 503 during this run. No coordinates, geographic crosswalk, building inventory or matched exposure inferred. Future linkage must verify stable identifier definitions, name ambiguity, period and source geography; the coordinate source's map label position is not a building position.

Reproduce using the original local archive:
```sh
CACLR_ORIGINAL=/path/to/caclr.zip python -B -m unittest tests.test_lu_caclr_locality_join_v0
python -B -m research_runners.lu_caclr_locality_join_v0 /path/to/caclr.zip
```
Three actual tests normal and three optimized, including independent SQLite composite-key and end-date category checks, mutation rejection and synthetic collision. Both CLI outputs identical SHA-256 `300ba4ab3132edbe7c749be34d45f64ffd09f8b6f3b555989e2611d43eb203dd`. Model input admission remains false. Citation: Administration du cadastre et de la topographie (Luxembourg), CACLR, 21 December 2026.
