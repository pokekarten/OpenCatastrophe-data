<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# Bernd: verified DWD station-hour rainfall at Kall-Sistig and Bad Neuenahr-Ahrweiler

**Qualified purpose:** comparison to modelled hourly point precipitation at the
matched station coordinates and times on 14 July 2021. DWD CDC [historical hourly
precipitation specification](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/precipitation/BESCHREIBUNG_obsgermany_climate_hourly_precipitation_de.pdf)
is CC BY 4.0; credit Deutscher Wetterdienst. The sums and coverage checks below
are OpenCatastrophe calculations. Two public, anonymous originals replayed on
2026-12-03; member CRCs and SHA-256s verified.

| DWD station archive | Bytes | SHA-256 |
| --- | ---: | --- |
| [02497 Kall-Sistig](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/precipitation/historical/stundenwerte_RR_02497_20040801_20251231_hist.zip) | 552006 | `f45454e5c422b7def11ecacb16363aaa4928359334118d62b7806c9f80a04812` |
| [03490 Bad Neuenahr-Ahrweiler](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/precipitation/historical/stundenwerte_RR_03490_20040901_20251231_hist.zip) | 531136 | `631fc7ab49d86908ed445a704ee57ad656ef29d9de22029478612c38a6a19935` |

Event-date station geography: Kall-Sistig 50.5014° N, 6.5264° E, 505 m;
Bad Neuenahr-Ahrweiler 50.5346° N, 7.0853° E, 111 m. Both have all **24**
numeric DWD R1 observations in the window of UTC labels after 14 July 00:00
through 15 July 00:00 inclusive. Values carry quality level 3. Sum:
**145.9 mm at Kall-Sistig, 67.2 mm at Bad Neuenahr-Ahrweiler**. These are
two point observations, not catchment means or a replacement for Barweiler.

The following UTC-day window at Bad Neuenahr-Ahrweiler has six numeric zero
values, then 18 absent labels; no total is emitted. In the exact archive,
the first subsequent numeric report after 16 July 00:00 UTC is 11 November
15:00 UTC. No reason for the gap inferred.

[DWD's Bernd report, Table 2](https://www.dwd.de/DE/leistungen/besondereereignisse/niederschlag/20210721_bericht_starkniederschlaege_tief_bernd.pdf?__blob=publicationFile&v=6#page=7)
uses MESZ (UTC+02:00). The Kall-Sistig 6-, 12- and 24-hour sums at the
corresponding 20:00 UTC label reproduce 88.5, 111.0 and 152.4 mm.
Its 48-hour published value (165.7 mm) does not agree at the stated
21:00 UTC label (164.7 mm in this archive). Using the next hour reproduces
the number but does not resolve the timestamp discrepancy; the documented
comparison window is not changed. Same station and provider, not an
independent measurement or new frequency estimate.

Offline: `python research_runners/dwd_bernd_kall_ahrweiler_hourly_v0.py kall.zip ahrweiler.zip`.
Outputs preserve native UTC labels, numeric values and absent/missing slots;
complete windows are distinguished from observed subtotals. No raw bytes in Git,
operational model admission, or blanket permission for unattended acquisition.
