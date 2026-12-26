<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# NOAA CO-OPS St. Petersburg: Milton-period signed water-level anomaly

**Source intake only.** Station 8726520 St. Petersburg, Florida, 27.7606 N,
82.6269 W [station page](https://tidesandcurrents.noaa.gov/stationhome.html?id=8726520).
This local gauge samples water elevation relative to its mean lower low
water datum (MLLW), not above-ground water depth. The period surrounds
NHC Milton (AL142024) [official report](https://www.nhc.noaa.gov/data/tcr/AL142024_Milton.pdf).
It creates a useful Globus Atlas source input for signed coastal water-level
diagnostics: a negative anomaly cannot be treated as an unknown or clamped
to zero. It is not an event loss, an inundation footprint, a hydrodynamic
validation or an annual return-period estimate.

Two direct NOAA CO-OPS Data API responses retrieved 2026-12-26 UTC, status
success. Actual exact response body pins and original request URLs are
printed by the replay below (same station, metric metres, MLLW, GMT/UTC,
October 9–11 inclusive; 6-minute predictions, native 6-minute water level
product). No datum/units fields are invented inside the response. Those
roles are bound by the exact URL and NOAA
[API documentation](https://api.tidesandcurrents.noaa.gov/api/dev/).

| Product | Exact original bytes | SHA-256 |
|---|---:|---|
| water_level | 53,983 | f83c3878e1cc01cb380ce6e390b7f7cf6844e5de464f6359385b7d613f201d24 |
| predictions | 27,297 | 391513dd75caa60f53a8c045b022bec0b50e607d03c8ec023dd433c0697124d5 |

Both response bodies (81,280 bytes total) are preserved losslessly under
fixtures/noaa_coops_milton_st_petersburg/*.json.b64. Base64 is transport
only, not a transformed NOAA product. Exact source bytes are decoded and
hashed before parsing. No independent second live fetch is claimed;
future NOAA revisions must be separately identified, not silently adopted.

All 720 timestamps (2024-10-09 00:00 to 2024-10-11 23:54 UTC inclusive)
pair exactly. NOAA's verified water-level response records one inferred
value (first quality flag = 1) at 2024-10-10 13:30 UTC, 0.475 m observed
against 0.57 m predicted, residual -0.095 m. The reported sigma is 0.0 for
that row, not evidence of zero uncertainty. The original inferred value
is retained and labelled, but only the separate 719 unflagged verified
sample subset should be used for a non-inferred diagnostic. See NOAA
[verified flag definitions](https://api.tidesandcurrents.noaa.gov/api/prod/responseHelp.html).

| Diagnostic (unflagged verified) | UTC | Value |
|---|---|---:|
| Minimum water level | Oct 10 02:24 | -0.134 m MLLW |
| Minimum observed minus predicted | Oct 10 02:24 | -0.650 m |
| Maximum water level | Oct 9 08:42 | 1.018 m MLLW |
| Maximum observed minus predicted | Oct 9 22:06 | +0.326 m |

14 water-level values are negative, not absent. 292 residuals are
negative among all verified responses, 291 among the unflagged subset.
The extrema remain unchanged if the inferred row is excluded. The
difference between contemporaneous observed elevation and astronomical
tide prediction may include meteorology, tide interactions, measurement
and prediction errors. It is not an isolated physically attributed storm
surge. This is retrospective data; the as-known-at-event and tide
prediction issuance vintage are unknown. No stock, exposure, property
damage, policy, portfolio, capital or calibrated event probability is inferred.

Missing/null/foreign/duplicate times and unreviewed flags fail closed;
zero is a valid explicit value, not a missing fill. The existing Beryl
decimal parser is reused unchanged. Tests exercise the exact original
pair, separate inferred-extreme control, signed zero and missing value
discriminator, station/timestamp/quality/byte/role negatives.

Attribution: NOAA National Ocean Service, Center for Operational
Oceanographic Products and Services. NOAA agency-produced data is public
domain except when noted ([NOS use policy](https://oceanservice.noaa.gov/about/faq.html),
[NOAA reuse FAQ](https://www.noaa.gov/office-education/outreach-communication/faq));
neither response has third-party source or restriction. Rights are recorded
as NOAA public domain, no agency endorsement implied, and derived statistics
are not NOAA-authored. See LICENSES/LicenseRef-NOAA-Public-Domain.txt.

Run offline from repo root:

    python -m research_runners.noaa_coops_milton_st_petersburg_v0
    python -m unittest discover -s tests -p 'test_noaa_coops_milton_st_petersburg_v0.py' -v
    python -O -m unittest discover -s tests -p 'test_noaa_coops_milton_st_petersburg_v0.py' -v

Normal and optimized replay output both SHA-256
65ef0437fe69db8da0ab4f8ff9bde7c25f5d3e95e01e942daa8ae8cbe2df79e7;
five tests in each mode passed.

Exact original request URL available with --url water_level or --url predictions.
