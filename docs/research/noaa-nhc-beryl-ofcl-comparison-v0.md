<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# Beryl: operational forecast versus post-season track on common timestamps

A repeatable reference for matching **forecast valid time, storm center, and
maximum sustained wind**. It is not a forecast of the actual landfall instant,
a wind footprint, or validation of a catastrophe or insured-loss model.

- Source: NOAA/NHC [forecast A-deck](https://ftp.nhc.noaa.gov/atcf/archive/2024/aal022024.dat.gz)
  (3,196,388 bytes) and [post-season B-deck](https://ftp.nhc.noaa.gov/atcf/archive/2024/bal022024.dat.gz)
  (2,252 bytes), exact encoded SHA-256 values bound in the runner.
- [NHC terms](https://www.nhc.noaa.gov/disclaimer.shtml): U.S. government material
  is public domain unless noted. Attribute NOAA/NHC; the comparison is ours.
  The archives include other guidance outside scope; do not extend rights
  conclusions to those inputs. No original bytes in Git.
- The [forecast advisory archive](https://www.nhc.noaa.gov/archive/2024/BERYL.shtml)
  separates issuance timestamps from the ATCF synoptic cycle. The tabulated
  lead is the deck's tau from the **synoptic cycle**, not elapsed time from
  public issuance. The two requested bulletin HTML downloads returned HTTP
  403 in the execution environment; only the deck is an original replay here.

```sh
python -m research_runners.noaa_nhc_beryl_ofcl_comparison_v0 <a-deck.gz> <b-deck.gz>
```

| OFCL cycle UTC | Valid UTC | Tau (h) | Center separation (km, spherical) | OFCL minus BEST wind (kt) |
| --- | --- | ---: | ---: | ---: |
| 7 Jul 00:00 | 8 Jul 00:00 | 24 | 29.696 | +15 |
| 7 Jul 00:00 | 8 Jul 12:00 | 36 | 80.577 | +5 |
| 7 Jul 12:00 | 8 Jul 00:00 | 12 | 0.000 | +5 |
| 7 Jul 12:00 | 8 Jul 12:00 | 24 | 22.364 | +5 |

Group wind-radius threshold rows only to verify consistent repeated centers
and winds. Do not equate reported centers to spatial wind radii. Zero center
separation means equality at the deck's tenth-degree resolution, not perfect
position truth or intensity agreement. The BEST fixes are retrospective and
from the same center, not independent instruments. No interpolation to the
08:40 UTC special landfall fix, no season-wide skill claim, and no model
admission. NHC's own wider verification has different scope and conventions:
[methodology](https://www.nhc.noaa.gov/verification/).
