<!-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors -->
<!-- SPDX-License-Identifier: Apache-2.0 -->

# Ciara 2020 DWD historical station support join

The DWD-to-ERA5 descriptive peak comparison now checks each observed DWD station's
ID and original archive SHA against the separately recorded DWD 2020 site and
instrument attestation before selecting an ERA5 grid cell. The attestation file
is pinned by SHA-256 `062583b23f392c7cd6d903974f154bf2c0e96314d381335e5c791f0db8d65b42`.
It records DWD original metadata byte hashes, historical coordinates, instrument
support, UTC hour labels and the maximum gust over the prior hour. DWD's source
data is CC BY 4.0; attribution to Deutscher Wetterdienst is required.

The observed DWD records are station measurements in m/s, each with 96 valid
hours and QN8=3. ERA5 remains a distinct modelled 0.25-degree grid source. The
comparison only selects the nearest grid centre and compares event-window
maxima descriptively. It does not substitute station values for grid hazard,
assert coincident hourly aggregation, or claim bias, skill, vulnerability,
insured loss or model calibration. Gate tests reject a changed archive pin,
wrong historical station location/cell, a site or device validity interval
outside the event dates, and an unverified hour reference.
