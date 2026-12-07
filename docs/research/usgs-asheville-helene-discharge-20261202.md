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

## 6 December 2026 independent two-hour science and sample gate

An independent arithmetic replay of the **rounded displayed** original-derived
comparison above gives signed differences of +1,860.51 and +2,254.85 m³/s,
with model/observed ratios 1.5919 and 1.7174. The two-point mean signed
difference is +2,057.68 m³/s and the two-point root-mean-square difference
is approximately 2,067.10 m³/s. These are **descriptive two-hour diagnostics,
not an independent validation, calibrated bias estimate, or model skill
score**. Both displayed observed values are 3,143.17 m³/s; observations are
temporally correlated, and displayed rounding limits numerical precision.
The 21:38 off-grid peak cannot substitute for either same-hour observation.

The exact-head [CI run 47699777053](https://github.com/pokekarten/OpenCatastrophe-data/actions/runs/47699777053)
on commit `89fc16b80b3fb42f243a1e6374da23cb8066725f` executed
`SyntheticNetCDFTests.test_raw_pack_decoded_once_and_exact_schema_rejections`
as **ok**, not skipped, in the specialist job with netCDF4 1.7.5.1.post1;
26 specialist tests passed. This establishes synthetic decoder coverage,
not a new original-object download.

A read-only SQL check of the authorized Neon research sample table on
2026-12-06 returned **zero** rows for exact source IDs
`usgs.water-data.asheville-helene-discharge.2024` and
`noaa.nwm.asheville.helene.2024`:

```sql
SELECT sample_id, source_id,
       to_jsonb(s)->>'sample_kind' AS sample_kind,
       to_jsonb(s)->>'model_input_approved' AS approved
FROM research.source_sample_v0 AS s
WHERE source_id IN (
  'usgs.water-data.asheville-helene-discharge.2024',
  'noaa.nwm.asheville.helene.2024'
)
ORDER BY sample_id;
-- 0 rows; no original Neon sample proven for either exact ID
```

The NOAA ID here is a **lookup candidate**, not a claim that a canonical
NOAA source ID has been registered. A broader earlier substring lookup found
an unrelated Asheville precipitation sample (ID 156), which must not be
counted as USGS discharge. The absence of these exact IDs does not prove
that no differently named historical receipt exists. No database write,
rights promotion, or original sample admission occurred.

**Next scientific gate:** reacquire and hash the exact bounded USGS and NOAA
provider bytes under reviewed use rights; verify a genuine source-ID-matched
original-data sample in Neon by read-back; then challenge the reach/time
crosswalk with an independent reference and quantify observational and
forcing uncertainty before any model input admission.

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


### Paired-output provenance and current execution boundary (2026-12-07)

The paired JSON now carries both `usgs_original_response_sha256` (two raw provider
response receipts, in continuous/annual order) and
`usgs_canonical_values_sha256` (stable time/value identity), alongside the
two original NOAA object SHA-256 values. These are **different** checks:
a canonical observation digest cannot authenticate the original HTTP response
bytes, and raw response hashes cannot by themselves establish scientific
independence. A deterministic mock-based regression asserts that the receipts
survive the complete paired-output assembly without treating mock values as
provider observations. No additional original bytes are committed.

At previous exact head `be9d80ef17383999144b7a178af41785dbcc79d2`,
[CI run 47730477463](https://github.com/pokekarten/OpenCatastrophe-data/actions/runs/47730477463),
job `146338464730`, installed `netCDF4==1.7.5.1.post1` and actually
executed all four Asheville test methods, including the packed NetCDF
regression, with `ok`; 26 specialist tests ran. This is a **prior-head**
result, not a pass claim for the new provenance changes. The new head must
complete its own CI before integration. No new USGS/NOAA provider retrieval,
Neon original sample, independent hydrological holdout, depth mapping or
model admission is claimed.
