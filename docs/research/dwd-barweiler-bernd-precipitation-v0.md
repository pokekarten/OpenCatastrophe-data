<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# DWD Nürburg-Barweiler: Bernd station rainfall and measurement gap

**Qualified purpose:** incomplete point rainfall observations and a missing-data
regression during July 2021. DWD station 03660 is Nürburg-Barweiler at
50.3602° N, 6.8697° E and 485.17 m, as stated by the historical hourly archive.
The station is not a catchment rainfall estimate, flood depth, or discharge.

Source: **DWD Climate Data Center**, historical 10-minute and hourly
station precipitation, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/);
see the [ten-minute guide](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/10_minutes/precipitation/BESCHREIBUNG_obsgermany-climate-10min-precipitation_de.pdf)
and [hourly guide](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/precipitation/BESCHREIBUNG_obsgermany_climate_hourly_precipitation_de.pdf).
Credit DWD; the extraction/aggregation is this project's transformation.

| DWD original | Bytes | SHA-256 |
| --- | ---: | --- |
| [Ten-minute historical ZIP](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/10_minutes/precipitation/historical/10minutenwerte_nieder_03660_20200101_20251231_hist.zip) | 925176 | `49bcb792bc36768f31add80ec9bcbd402faddac072198b847bef80abe47b8331` |
| [Hourly historical ZIP](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/precipitation/historical/stundenwerte_RR_03660_19950901_20251231_hist.zip) | 836942 | `da510cf476f5a047a5ff6251448ad59283aa0412a28010924448cdef5a7a0a62` |

Both originals were replayed on 2026-12-03; member CRCs and SHA-256s verified.
The hourly archive instrument metadata names rain[e]H3, weighing technology,
for 2018-09-06 through 2022-08-06. The ten-minute ZIP contains only its
observation member. The ten-minute guide distinguishes nominal interval-end
labels for rain[e]H3 from the timing behavior of Pluvio Ott; do not infer an
additional sensor correction or universal hourly rule from this one test.

UTC labels strictly after 14 July 00:00 through 15 July 00:00 inclusive:

- **10-minute RWS_10:** 97 numeric intervals total **87.66 mm**, one explicit
  `-999` at 16:20 UTC and 46 absent labels. Peak *observed* is **5.21 mm** at
  16:10 UTC. Next numeric observation: 20 July 08:40 UTC. An explicit `-999`
  label at 20 July 00:10 does not resume numeric coverage.
- **Hourly R1:** 16 reported values total **80.0 mm**, with eight absent,
  beginning at the 17:00 UTC label. Next numeric observation: 20 July 10:00 UTC.
  Neither total is a full-day amount. Numeric values are DWD quality level 3.

For the 16 matched hours, six ten-minute labels from 60 to 10 minutes
before each hourly label yield **80.02 mm**, largest hour difference **0.08 mm**.
Using the six labels ending at the hourly label instead yields **82.45 mm**,
with largest difference **3.27 mm**. This compares the two delivered series,
not independent instruments or an explanation for the timing difference.
Report the label and alignment convention rather than silently shifting it.
Missing periods are not dry and are not imputed. No facility outage cause is
established; no storm total, model validation, or operational admission.

Offline replay: `python research_runners/dwd_barweiler_bernd_precipitation_v0.py sample10.zip samplehour.zip`.
Outputs include native UTC label, mm and missingness class for each selected slot;
external source bytes are not committed.
