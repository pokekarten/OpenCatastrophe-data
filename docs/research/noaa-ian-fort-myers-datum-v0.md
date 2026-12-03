<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# Hurricane Ian: vertical datum and tide residual at Fort Myers

This is a fixed historical benchmark for a surge model at NOAA's Fort Myers
gauge 8725520 (26.6478 N, 81.8711 W), not a new source ID or an expansion
of the operational [CO-OPS probe](../../access/noaa.coops.water-levels.md).
Use the verified water level for total-water-level comparison on the same
vertical datum. Compare a surge-only hindcast against the tidal residual,
not against an elevation in NAVD88. No hindcast has been evaluated here.

## Exact replay and provenance

The [CO-OPS Data API](https://api.tidesandcurrents.noaa.gov/api/prod/) returned
six anonymous historical JSON responses on 2026-12-03: verified six-minute
water level requested separately in MHHW and NAVD88 (API token `NAVD`),
and six-minute astronomical tide predictions in MHHW, each for two UTC days.
Every request uses feet. Each observation stream has 240 verified,
unflagged values per day; 480 timestamps join exactly across all streams.
The two observed series represent the **same sensor**, not independent
observations. The [CO-OPS disclaimer](https://tidesandcurrents.noaa.gov/disclaimers.html)
covers public-domain government information unless otherwise noted; credit
NOAA/NOS/CO-OPS and distinguish this derived diagnostic from NOAA products.
The local-only replay retains exact size and SHA-256 per request; the
provider may revise the historical bytes. No originals are in Git.

```sh
python -m research_runners.noaa_ian_fort_myers_datum_v0 --urls
python -m research_runners.noaa_ian_fort_myers_datum_v0 /path/to/local/originals
python -m unittest discover -s tests -p test_noaa_ian_fort_myers_datum_v0.py
```

Save the original responses using the filenames printed by `--urls`.
The runner makes no network requests and fails on changed bytes, wrong
station, incomplete cadence, flagged points or mismatched vertical offsets.

## Result within 28–29 September 2022 UTC

| Quantity | Observed maximum | UTC |
|---|---:|---|
| Water level relative to MHHW | 7.257 ft (2.212 m) | 28 Sep 22:30 |
| Water level relative to NAVD88 | 7.530 ft (2.295 m) | 28 Sep 22:30 |
| Observed minus same-time MHHW tide prediction | 7.249 ft (2.209 m) | 28 Sep 22:18 |

The two delivered elevations differ by 0.272 ft (331 rows) or 0.273 ft
(149 rows). Keep the as-served datum; do not subtract a generic constant or
the difference of the rounded values on the [station datums page](https://tidesandcurrents.noaa.gov/datums.html?id=8725520)
(5.68 ft MHHW and 5.40 ft NAVD88 in the published station table). That table
is not substituted for the exact six-minute observations.

The rounded 7.26 ft MHHW agrees with the [CO-OPS inundation history](https://tidesandcurrents.noaa.gov/inundationdb/inundation.html?id=8725520).
The observation and residual rounding also match the Fort Myers entries in
[NOAA NHC's Hurricane Ian report, Table 3](https://www.nhc.noaa.gov/data/tcr/AL092022_Ian.pdf#page=24).
Both are publication cross-checks, not additional measurements. The two
maxima use different timestamps. The residual is not a pure forcing or
regional flood depth; tidal interaction and other processes can remain.
The test covers a gauge in the Caloosahatchee River and two dates only,
not surrounding land, inundation duration on land, event-wide maximum,
return period, exposure, losses or model admission.
