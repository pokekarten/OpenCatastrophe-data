<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# Original NOAA CO-OPS Charleston water-level probe — 2026-12-06

Source ID (research-only, **not admitted**): `us.noaa.coops.charleston-8665530.water-level.20240927`.

Official bounded original API: https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?begin_date=20240927&end_date=20240927&station=8665530&product=water_level&datum=MLLW&time_zone=gmt&units=metric&format=json

Live retrieval (2026-12-06) via read-only web bytes intermediary: JSON `application/json;charset=UTF-8`, **18,040 bytes**, original SHA-256 `a8fa45bc4417feb222355506ba87d856b30989643b495354fe1eaf79cc6209b6`. Parsed original: **240** six-minute observations, 2024-09-27 00:00–23:54 GMT, station 8665530 Charleston, lat 32.7808 lon -79.9236 (point EPSG:4326), metres relative to **MLLW**; min 0.737 m, max 2.445 m, quality code `v` throughout and `f=0,0,0,0` throughout. Original bytes deliberately not committed.

**Executed local tests:** `cd research/source_originals/noaa_coops_charleston_20261206 && python -m unittest -v test_validate.py`: 4 passed in 0.009s (synthetic valid shape, wrong hash, rejected quality flag, rejected missing record). The parser and tests are stdlib-only; this is a genuine executed *parser test*, **not** an independent local replay of the original downloaded bytes. Live source fields, count and range were independently parsed in the remote retrieval context; the SHA was calculated over its returned original bytes. Exact re-download must verify pinned hash; a later upstream revision should fail closed and require review.

**Scientific limitations:** total observed water level includes tide; it is **not** a storm-surge residual, flood depth, return-period distribution, or gridded coastal hazard. MLLW vertical datum must not be conflated with NAVD88 or a terrestrial DEM. A single day is only a point-observation validation candidate.

**Rights:** official US federal government data, but the product-specific CO-OPS disclaimer at https://tidesandcurrents.noaa.gov/disclaimers.html warns some observations can be preliminary. No blanket rights or commercial model clearance is asserted from this API response alone. Commercial/model reuse and redistribution require explicit recorded review. No original data redistribution or Neon write here.

**Status:** original-access demonstrated, technical JSON format and a pinned parser contract demonstrated; independent local original-byte replay, legal admission, Neon original sample, scientific QC and model-input test remain open. No inventory/admission mutation and no synthetic records presented as real samples. Reproduce: save exact official JSON response to a local file, then `python validate.py response.json`. A changed upstream response hash is a review trigger, not permission to disable the check.

**Next causal action:** obtain and pin explicit CO-OPS reuse/quality guidance; independently re-download original bytes into controlled public Actions or an authorized local runtime, run the validator, then check Neon target project/schema and only insert a legally allowed bounded original sample with SQL read-back.
