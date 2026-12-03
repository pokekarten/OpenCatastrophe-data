<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# USGS Asheville Helene discharge observation reference

The [USGS monitoring station at Asheville](https://waterdata.usgs.gov/monitoring-location/USGS-03451500/)
provides French Broad River records. The
[USGS modern OGC field guide](https://api.waterdata.usgs.gov/docs/ogcapi/migration/)
identifies parameter 00060 as discharge and documents Approved versus
Provisional continuous data. [USGS-produced data policy](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits)
says such data are public domain in the United States and asks users to
credit USGS. The agency [documents programmatic access](https://api.waterdata.usgs.gov/docs/agents/).
This proof used two small anonymous requests; it does not authorize bulk
ingestion or commit any original GeoJSON.

## Exact original and local replay

On 2 December 2026, the two bounded USGS JSON responses were 18,334 and
1,731 bytes. Their exact raw SHA-256 values were respectively
`a29d2fa611074ffcc67c070b3ca5ac0ba486d8ffc4dfa9b27f9fd3f59163a5db` and
`d790963fafcdd41d603e76bd0230f2ec9e158369634a68354a86407bd2b0a629`.
Top-level response timestamps are volatile. The parser verifies exact
collection coverage, instantaneous statistic 00011, station/series identities,
unqualified Approved records, UTC cadence, raw ft³/s, and the annual-event
peak agreement before hashing canonical sorted UTC time/value pairs
(`454a0ce97c6aaefee604d1a910d7f5862f3abfcf01bcd4612024c8859dad2889`).
It rejects provider observation revisions for this frozen benchmark rather
than hiding them behind a stable request URL. Raw receipt digests and
canonical observation identity are intentionally different.

```sh
curl -fsS --max-time 20 --max-filesize 32768 \\
  'https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items?f=json&limit=100&monitoring_location_id=USGS-03451500&parameter_code=00060&datetime=2024-09-27T18%3A00%3A00Z%2F2024-09-28T02%3A00%3A00Z' \\
  -o /private/asheville-continuous.json
curl -fsS --max-time 20 --max-filesize 8192 \\
  'https://api.waterdata.usgs.gov/ogcapi/v1/collections/peaks/items?f=json&limit=2&monitoring_location_id=USGS-03451500&parameter_code=00060&water_year=2024' \\
  -o /private/asheville-peak.json
python -m research_runners.usgs_asheville_helene_discharge_v0 \\
  --continuous /private/asheville-continuous.json --annual-peak /private/asheville-peak.json \\
  --include-regular-series
```

The optional regular series contains 33 exact 15-minute observations
from 18:00 to 02:00 UTC, converted with 1 ft³/s = 0.028316846592 m³/s.
The continuous collection also contains a 21:38 UTC off-grid observation:
113,000 ft³/s (approximately 3,200 m³/s). That time and value agree with the
water-year 2024 annual EVENT peak from the distinct peaks collection.
This is corroboration within one USGS provider, not an independent gauge.
The regular grid maximum is 111,000 ft³/s (approximately 3,143 m³/s).
The 21:38 peak is never appended to the uniform export or matched to a
different model time. Conversion precision is not measurement accuracy.

## Model use and limitations

Both the [NOAA NWPS gauge crosswalk](https://api.water.noaa.gov/nwps/v1/gauges/AVLN7)
and the [USGS NLDI station crosswalk](https://api.water.usgs.gov/nldi/linked-data/nwissite/USGS-03451500)
identify reach 22162094; the [NOAA reach service](https://api.water.noaa.gov/nwps/v1/reaches/22162094)
identifies French Broad River. Use the actual model archive's reach and
valid-time axes before scoring exact common timestamps. A historical
`analysis_assim_no_da` NWM object exists for 21:00 UTC on 27 September
2024; it is an operational non-streamflow-assimilating analysis, not a
guaranteed calibration-independent event or an a priori forecast.
A single gauge/event cannot establish regional validity. Approved
discharge can be estimated from stage rather than directly measured.
This is neither inundation extent/depth nor observed losses, and no
production model input is admitted.

## Two same-hour NOAA operational comparisons

The [NOAA configuration definition](https://water.noaa.gov/about/nwm)
and [channel output definition](https://api.water.noaa.gov/about/output_file_contents)
identify the Standard Open Loop companion as `analysis_assim_no_da`;
the file's generic `analysis_and_assimilation` metadata alone does not
identify this variant. The [NOAA data dissemination programme](https://www.noaa.gov/big-data-project-frequently-asked-questions)
lists the public cloud distribution route. Attribution: NOAA/NWS National
Water Model generated the open-loop outputs and USGS supplied the
observations. Nothing here rebundles a provider file.

Two bounded exact original objects returned HTTP 200 without redirects.
Generation and provider-header MD5 were verified against locally computed
MD5 and independent SHA-256. These are NOAA's single valid-time CONUS
channel objects at 21:00 and 22:00 UTC on 27 September 2024, not the
retrospective archive or modeled values at the 21:38 observation peak.

| Original pinned object | Bytes | Provider MD5 (Base64) | Local SHA-256 |
| --- | ---: | --- | --- |
| [21:00 UTC, generation 1727473644319505](https://storage.googleapis.com/national-water-model/nwm.20240927/analysis_assim_no_da/nwm.t21z.analysis_assim_no_da.channel_rt.tm00.conus.nc?generation=1727473644319505) | 8,398,996 | `PiZxlqKeFKTy9dJrpimeHQ==` | `279542e9bea7b553c0e74efc01844515fd0414fd2663a85102e00018ebb3b15f` |
| [22:00 UTC, generation 1727477260736516](https://storage.googleapis.com/national-water-model/nwm.20240927/analysis_assim_no_da/nwm.t22z.analysis_assim_no_da.channel_rt.tm00.conus.nc?generation=1727477260736516) | 8,395,924 | `lIXlgZ5LLmQ7+AtcpbZ8dA==` | `8607d0bebd8b777f3b5cf68785f6ff092fdbd0dfd65e5e619a824cadffcea82e` |

Both originals declare NWM v3.0, code v5.3.0-alpha1, and CF-1.6.
The numeric time axes and metadata agree (reference hours 18:00 and
19:00 UTC respectively). Each 2,776,734-entry COMID axis contains exactly
one 22162094. The offline replay reads packed integer streamflow and
nudge only for that reach, verifies the exact CF fill, raw valid ranges,
scale and zero offset, then applies the scale once. Nudge is zero at the
reach in both objects; this is a consistency check, not the definition of
open-loop. Only exact UTC hours appear in the paired output; the observed
off-grid annual peak is labelled context only.

| UTC on 2024-09-27 | NWM flow (m³/s) | Approved USGS flow (m³/s) | Relative difference |
| --- | ---: | ---: | ---: |
| 21:00 | 5,003.68 | 3,143.17 | +59.19% |
| 22:00 | 5,398.02 | 3,143.17 | +71.74% |

Use these comparisons as a reproducible check on two hours at one gauge.
They do not estimate general model bias/skill or prove independence
from model calibration or meteorological forcing. Do not equate discharge
with flood extent, building-level depth or insurance loss.

For replay, save only the four explicitly pinned/bounded provider responses
to a temporary local directory; cap the two generation-pinned NetCDF
requests at their exact sizes (do not follow redirects). Use netCDF4
1.7.5.1.post1, as in the repository's existing NetCDF environment.

```sh
python -m research_runners.noaa_nwm_asheville_helene_v0 \\
  --continuous /private/asheville-continuous.json --annual-peak /private/asheville-peak.json \\
  --t21 /private/noaa-t21.nc --t22 /private/noaa-t22.nc
python -m unittest tests.test_noaa_nwm_asheville_helene_v0
```
