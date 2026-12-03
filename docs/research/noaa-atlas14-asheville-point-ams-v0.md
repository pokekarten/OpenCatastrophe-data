<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# NOAA Atlas 14: Asheville point precipitation-frequency reference

**Qualified purpose:** comparison with a model's stationary, annual-maximum
point precipitation depths at **35.4317° N, 82.5378° W**, using matched
duration and annual exceedance probability (AEP). This is an interpolated NOAA
reference at those coordinates, not a bucket gauge, storm total, catchment rainfall
or flood observation. No interpolation between table entries is implemented.

- [Bonnin et al., NOAA Atlas 14 Volume 2 Version 3](https://repository.library.noaa.gov/view/noaa/22610).
  The [NOAA/NWS HDSC FAQ, sections 2.5/2.9](https://www.weather.gov/owp/hdsc_faqs)
  publishes point-query parameters and permits reuse with appropriate reference.
  Cite NOAA/NWS HDSC and the volume; no endorsement and no unattended service enabled.
- [Official metric AMS mean CSV](https://hdsc.nws.noaa.gov/cgi-bin/new/fe_text_mean.csv?lat=35.4317&lon=-82.5378&data=depth&units=metric&series=ams),
  1,286 bytes, SHA-256 `bb4ec8c1ae100e34bfcbd2611eaee6fec39b49d4b4f21ec23dc9964481ff7190`.
  Provider reported 2026-12-03 07:01:39 UTC in the CSV; the historical `/cgi-bin/hdsc/new/`
  URL redirected once on the same government host to the linked path.
- [Official metric AMS table](https://hdsc.nws.noaa.gov/cgi-bin/new/cgi_readH5.py?lat=35.4317&lon=-82.5378&type=pf&data=depth&units=metric&series=ams),
  3,879 bytes, SHA-256 `d9546cc0231ec6cf448cf3ad8658883c69ce659af3afcb421de246b9deda95d7`,
  served 2026-12-03 07:01:38 UTC, names backing grid `orb_ams.h5`. The two
  responses are served with an HTML content type, but the bodies are a CSV attachment
  and literal table, respectively; the reader neither interprets markup nor runs JavaScript.
  Timestamps/runtime can alter raw bytes on future acquisitions; pin and verify
  the new originals before comparing their outputs.

Offline replay: `python research_runners/noaa_atlas14_asheville_point_ams_v0.py /path/to/point.csv /path/to/point.js`.

The two delivery paths agree at **all 171 entries** (19 durations from 5 minutes
to 60 days; nine AEPs from 1/2 to 1/1000). Central depths are positive and
nondecreasing toward longer durations and lower AEPs. All 90% confidence bounds
contain the central depth. For a 24-hour duration, 1/10 AEP is **124 mm** with
90% confidence bounds **115–134 mm**, and 1/100 is **184 mm** with
bounds **168–199 mm**. The output preserves integer depth in millimeters, duration
in minutes, and exact AEP labels; a consuming diagnostic can join on those exact keys.

Agreement establishes cross-delivery consistency, not independent climate
validation (both are PFDS products). Confidence limits are estimation uncertainty,
not event bounds, regional variation or forecast intervals. Do not assign Helene
a recurrence interval from a daily station report or multi-day total using this
table. No precipitation-to-runoff conversion, future-climate adjustment,
operational admission or production write. Neither original response is in Git.
