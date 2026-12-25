<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# NOAA NCEI original hail row: unit and time boundary

The existing [original NCEI row consumer](../../research_runners/noaa_ncei_2024_hail_row_direct_preflight_v0.py)
already pins the exact annual details release:

- `StormEvents_details-ftp_v1.0_d2024_c20260728.csv.gz`
- 12,693,243 compressed bytes
- SHA-256 `2070b83eccab041b36360ab73645b9a249c3eefc5b92b5b3fc0cbba4d9fcc09c`
- verified source row `EVENT_ID=1186553`, `EPISODE_ID=190994`

The earlier direct NOAA HTTPS receipt is recorded in
[`noaa-hail-ground-reports-independent-validation-sources-20261104.md`](noaa-hail-ground-reports-independent-validation-sources-20261104.md).
The current environment could not repeat that external GET (`Network is
unreachable`); no new source-byte claim is made for this turn. Original annual
bytes are not committed or copied into this branch.

The row's local time is `27-MAY-24 18:43:00` with `CZ_TIMEZONE=CST-6`. The
consumer now emits `2024-05-28T00:43:00Z` using the fixed UTC−6 label, not a
daylight-saving CDT interpretation. It emits the provider location as
32.71° latitude and −97.1° longitude in degrees, with the source precision
and approximate-location limitation retained.

The row has `EVENT_TYPE=Hail` and `MAGNITUDE=3.25`, but the original
`MAGNITUDE_TYPE` is empty. The consumer now binds that empty field in the
expected row identity and returns the magnitude unit as unknown. It does not
borrow the separate preliminary mPING/NWS `E3.25 inch` label or convert the
NCEI value to millimetres. An empty qualifier is not a zero magnitude.

This closes the source consumer's unit/time/location interpretation gap for
this exact row. It does not prove identity with a phone submission, measurement
method, an independent storm, insured loss, event frequency or model fitness.
Rights and CAT/model admission remain false; the exact original source response
is not redistributed here.

Focused check: `python -m unittest tests/test_noaa_ncei_2024_hail_row_direct_preflight_v0.py -v`.
