<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# ECB EXR daily foreign currency per EUR — bounded Christmas week

This is a **source-intake fixture only** for three official ECB series
`EXR.D.{JPY,INR,THB}.EUR.SP00.A`, 2025-12-22 through 2025-12-28,
not an FX conversion/settlement quote, transaction fixing, hedge,
real insurance exposure, inferred loss or calibrated risk input.
This fixture supplies three currencies, an explicit calendar grid and a
holiday gap; it is not an economic model.

Source: ECB statistics.
[Official CSV endpoint](https://data-api.ecb.europa.eu/service/data/EXR/D.JPY+INR+THB.EUR.SP00.A?startPeriod=2025-12-22&endPeriod=2025-12-28&format=csvdata).
HTTP 200 on 2026-12-26 01:34:29 UTC, 2,238 bytes, SHA-256
`7af32a3af753f736118889d5543afc99d20c3b922b0e5bfc7426c530105e97bd`.
HTTP last-modified was 2026-12-24 14:57:06 UTC (response metadata,
not the observation date or precise historical publication time).
The retrieval timestamp is the known availability of this captured
version, not evidence that the same bytes were available in 2025.
No second successful same-response live retrieval is claimed.
Other API queries timed out with zero body bytes; do not substitute
another vintage silently.

Raw standard CSV retained without modification via lossless
base64 in `fixtures/ecb_exr_reference/jpy-inr-thb-2025-12-22-to-28.csv.b64`.
All nine observed values have public status A/F, source agency 4F0,
daily frequency, spot reference, multiplier zero, and unit foreign
currency per one EUR. Source precision is 2 decimals for JPY and
4 for INR/THB; exact source strings retain omitted trailing zeros.
The parser builds 21 currency-date cells with nine observed and
12 absence/null cells (Dec 25–28), explicitly not published in this
response. Those include Christmas dates and weekend dates; absence
does not imply a zero rate or availability of the previous observation.
No filling, conversion or normalization of the observed quote is done.

[ECB reference-rate policy](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html)
limits use to information and excludes use as a transaction benchmark.
[ESCB statistical reuse policy](https://www.ecb.europa.eu/stats/ecb_statistics/governance_and_quality_framework/html/usage_policy.en.html)
allows public ECB statistical data in standard form to be reused
with attribution and preserved data/metadata, except third-party data;
the [ECB disclaimer/copyright conditions](https://www.ecb.europa.eu/services/using-our-site/disclaimer/html/index.en.html)
also apply. This sample is the ECB's own published series, not underlying
third-party trades. Source information is freely obtainable at the ECB.
The raw fixture has specific ECB rights, not the repository's code license,
and no ECB endorsement is implied. The derived calendar availability labels
and field names are this repository's transformation, not ECB metadata;
the original data remains unchanged.

Offline checks from repository root:

```sh
python -m unittest discover -s tests -p 'test_ecb_exr_reference_sample_v0.py' -v
python -O -m unittest discover -s tests -p 'test_ecb_exr_reference_sample_v0.py' -v
```

Tests verify exact bytes, complete calendar grid, units, statuses, decimal
precision, positive finite rates and rejection of malformed/duplicate/
missing/substituted values. A different official response needs its own
versioned source metadata and new hash rather than bypassing the pin.
