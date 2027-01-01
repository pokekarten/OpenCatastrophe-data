<!--
SPDX-FileCopyrightText: 2027 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# NOAA Storm Events coordinate roles: offline preflight

The existing relational audit exposes `audit_coordinates(blobs, expected_sha256)` for public bulk Details and Locations gzip files. It preserves the existing three-table relational audit and checks the two spatial input tables without requiring fatalities. It validates the complete CSV headers and hashes, exact parent/child keys, and decimal degree domain. Missing pairs, partial pairs, malformed tokens, out-of-range coordinates and zero pairs are distinct review states. It returns only aggregate diagnostics, not raw locations, narratives or records.

The NOAA [bulk format](https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/Storm-Data-Bulk-csv-Format.pdf) and [location FAQ](https://www.ncei.noaa.gov/access/storm-events-database/faq) distinguish reported beginning/ending and location source coordinates. `LAT2` and `LON2` remain separate uninterpreted fields; they must not be used as decimal degrees or silently converted. A numeric domain check does not establish geographic accuracy, county assignment, footprint or affected assets.

## Actual 2026 bounded original replay

Official NOAA [bulk directory](https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/), release filenames:

- `StormEvents_details-ftp_v1.0_d2026_c20261119.csv.gz`, SHA-256 `dc9f5ada3c40a567a3035a01617c400135fbc4fa64ed79ab9f00aeff1169a237`.
- `StormEvents_locations-ftp_v1.0_d2026_c20261119.csv.gz`, SHA-256 `94dc4c2822ebe4d5384c0cadce4af4d90952bb9844a8aabb09bd62f8a16c7b43`.

The exact supplied originals produced 63,151 detail records, 40,217 valid-domain start and end pairs each, and 22,934 missing pairs each. All 13,988 primary location pairs were within the numeric domain and had matching EVENT_ID and EPISODE_ID. All 13,988 alternative LAT2/LON2 fields were present but remain uninterpreted. This is not complete 2026 event coverage or a scientific model acceptance.

To replay without storing originals in the repository, download the two files into an external working directory, verify the above hashes, then call:

```python
from pathlib import Path
from research_runners.noaa_storm_events_relational_audit_v0 import audit_coordinates

root = Path("/path/to/external/source")
names = {
    "details": "StormEvents_details-ftp_v1.0_d2026_c20261119.csv.gz",
    "locations": "StormEvents_locations-ftp_v1.0_d2026_c20261119.csv.gz",
}
pins = {
    "details": "dc9f5ada3c40a567a3035a01617c400135fbc4fa64ed79ab9f00aeff1169a237",
    "locations": "94dc4c2822ebe4d5384c0cadce4af4d90952bb9844a8aabb09bd62f8a16c7b43",
}
print(audit_coordinates({k: (root / v).read_bytes() for k, v in names.items()}, pins))
```

No change to rights or model admission.
