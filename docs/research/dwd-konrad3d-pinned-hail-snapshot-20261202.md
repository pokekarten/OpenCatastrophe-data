<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# DWD KONRAD3D historical hail: pinned offline snapshot gate

This check consumes one previously captured April 2019 archive. It does not activate the [documented-only source route](../../access/dwd.konrad3d.zenodo.18087045.documented.md), request a download, extract to disk, log locations, or grant model admission.

The [DWD deposit at Zenodo](https://zenodo.org/records/18087045) lists the April 2019 asset and its source MD5. The existing access receipt records the independently captured 8,792,122-byte archive and SHA-256. The gate requires that prior byte identity before looking up the exact 2019-04-01 19:35 UTC XML snapshot. It validates the analysis time at both XML levels, the reviewed version, uniqueness of cell identifiers, and integer hail-class counts. The [DWD XML format](https://www.dwd.de/EN/ourservices/radar_products/format_konrad3d.pdf?__blob=publicationFile&v=2) describes class values 0–3 and says 3 does not occur in its documented implementation. The gate counts any explicit 3 separately so historic implementation differences remain visible. Missing or unsupported hail classes are not silently converted to no hail.

With an independently authorized, already-local copy, run from the repository root:

```bash
python -m research_runners.dwd_konrad3d_hail_snapshot_v0 --local-archive /private/input/KONRAD3D_201904.tar.bz2
python -m unittest tests.test_dwd_konrad3d_hail_snapshot_v0
```

Offline fixtures exercise the schema gate and archive limits. This change did not replay the original archive. No new original-byte or positive-hail counts are claimed. Actual replay outcomes, including schema mismatches, must be recorded before constructing a multi-frame input.

Hail flags are radar diagnoses, not observed hailstone diameters, calibrated annual frequency, or loss inputs. The underlying detection uses lightning, so it is not an independent lightning-validation target. Exact asset rights, any embedded inputs, stable tracks and a holdout independent of predictor lineage remain separate gates. No original bytes, cell IDs, coordinates or database writes are part of this change.
