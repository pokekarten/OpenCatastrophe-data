<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# DWD Ciara observed gust conversion to km/h

The existing DWD CDC hourly extreme-wind consumer now emits an exact decimal
km/h equivalent for each measured 96-hour `FX_911` maximum. `FX_911` is the
provider's maximum hourly measured gust in m/s; km/h is derived as
`m/s × 3.6`. The original m/s field remains present. DWD missing marker `-999`
is not converted or treated as zero.

The live consumer was run against DWD's official station list, archive index,
and three original hourly station ZIPs. Results reproduced the already
recorded original ZIP pins:

| DWD station | Original peak | Converted peak | Original ZIP SHA-256 |
| --- | ---: | ---: | --- |
| Köln/Bonn `02667` | 26.4 m/s | 95.04 km/h | `e88536b7eebb6c7f94de63de56b1af85a0981fdd769e727f45f6d7db7c93ae78` |
| Wuppertal `15200` | 31.1 m/s | 111.96 km/h | `748ffdbc8f6ebf04a014ebf3d8fdc177e9a903349cc5b36e19f4c425998bfaa0` |
| Königswinter-Heiderhof `00603` | 25.5 m/s | 91.8 km/h | `4a61a6394344bba05a06553794ac1a2d5edb4c4e3ac39ae1f26407e5f4e2f62b` |

DWD CDC data terms are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
with attribution to Deutscher Wetterdienst. The existing source and receipt
details, including the original product and quality semantics, are in
[`ciara2020-dwd-original-hourly-fx911-station-validation-20261113.md`](ciara2020-dwd-original-hourly-fx911-station-validation-20261113.md).
The source observations are point-station measurements, not ERA5 grid-node
gusts; the existing receipt leaves historic UTC label interpretation and
historical station-coordinate placement unverified. No raw archive bytes are
redistributed.

The focused tests verify a positive conversion and reject negative,
non-finite, out-of-bound, and missing-marker inputs. The actual live command
is `python research_runners/ciara2020_dwd_hourly_fx_original_station_observations_v0.py --live-dwd`.
