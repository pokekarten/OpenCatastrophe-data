<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# Asheville Regional Airport: Helene wind observation diagnostic

**Scope:** Point observation context for KAVL on 2024-09-27 UTC, not the
Asheville regional wind footprint, a station's true event maximum, or a calibrated model input.

- [NOAA/NCEI GHCNh product](https://www.ncei.noaa.gov/products/global-historical-climatology-network-hourly);
  [federal catalogue and CC0 label](https://catalog.data.gov/dataset/global-historical-climatology-network-hourly-ghcnh-version-1).
  Credit NOAA/NCEI and retain component provenance. This check is limited to the two
  original U.S. report streams found for KAVL; other stations and network redistribution
  or unattended collection are outside this review.
- [Official year/station PSV](https://www.ncei.noaa.gov/oa/global-historical-climatology-network/hourly/access/by-year/2024/psv/GHCNh_USW00003812_2024.psv):
  13,806,102 bytes, SHA-256 `91be68e08da9329a02bdf348d7464a34bc6fb86ec07e0e9bbe30da6a5d1e9b78`,
  ETag `"a7802d53c436cdf3b1b81c5f3f839e77"`, Last-Modified 2026-07-11 16:02:22 UTC.
  One bounded, anonymous 200 observed at 2026-12-03 06:33 UTC. No original bytes in Git.
  The legacy ISD CSV URL returned an archive-browser HTML page, not a second station source.
- [GHCNh guide](https://www.ncei.noaa.gov/oa/global-historical-climatology-network/hourly/doc/ghcnh_DOCUMENTATION.pdf)
  SHA-256 `df5694efdc2d498f006a343165bae65701d14809174b9bed660149bd4fe591b7`
  documents UTC and m/s. Gust is a short-duration peak, not sustained wind; duration
  and sensor height are not established by this PSV. Gust keeps legacy QC rather
  than the extra integrated QC described for wind speed. Source 343/flag 5 is
  source QA passed, and 223/flag 1 is source good; codes are not interchangeable.

Offline replay: `python research_runners/noaa_ghcnh_asheville_helene_wind_v0.py /path/to/official.psv`.

There are 42 unique reports at (35.4317, -82.5378), 645.6 m station elevation,
between 00:00 and 17:54 UTC. These cover 18 different UTC hours; no reports
occur between 18:00 and midnight in this file. Eleven rows have no wind speed;
29 have no gust. Blanks have not been treated as zero. Wind speed has 28
accepted NCEI archive reports and three separate source-223 SYNOP reports
for the same airport. Of 13 accepted gusts, ten are from special aviation
reports (FM16), three from routine METAR (FM15). The highest **reported** gust
is 20.6 m/s at 10:36 UTC, the same special report as the highest recorded
wind speed 7.7 m/s, whose measurement code V denotes variable direction.
These are peaks of different variables and not estimates of unsampled peaks.

This provider replay independently checks source bytes and internal report
lineage, not the instrument or the storm model. The same-site report
streams are not independent sensors. Comparisons need exact station exposure
and sensor height, compatible averaging/gust definition and timing, and a
separate model result. No comparison to an area maximum, flood, insured loss,
or model admission is supported.
