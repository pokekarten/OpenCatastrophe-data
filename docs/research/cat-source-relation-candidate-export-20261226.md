<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# Offline source relationship candidate export (2026-12-26)

The existing risk-core registry relation shape is four fields: origin_key, target_key,
relation_type, note. This offline script produces review candidates in that shape,
with structured JSON notes; it never writes SQL or automatically admits sources.
Existing source_record access and landscape identity validation is reused. Source
documents and both endpoint pins must match the exact reviewed public Git blobs.

In the 2026-12-26 read-only inspection, the relation table was empty. Six selected
canonical source keys matched current public document blobs. Export those public
metadata fields (not raw_metadata, private paths, database connection details or
internal timestamps) to a local JSON array using the existing read-only source
registry access. An explicit select is:

```sql
SELECT source_key, classification, source_id, review_status, rights_status,
       admissible_for_raw, repo, git_path, git_blob_sha, git_commit_sha
FROM registry.source_record
WHERE source_key IN (
 'access:noaa.ncei.ghcn-daily',
 'access:noaa.ncei.ghcnd-central-park-gzip',
 'access:noaa.nodd.ghcnd-central-park-complete',
 'access:noaa.nodd.ghcnd-central-park-range',
 'landscape_file:sources-ghsl-built-s-2026',
 'landscape_file:sources-ghsl-built-v-2026'
);
```

Run from an OCRD checkout matching the source pins:

```sh
python -B -m scripts.export_cat_source_relation_candidates_v0 --source-record-export /path/to/metadata.json
python -B -m unittest discover -s tests -p test_export_cat_source_relation_candidates_v0.py
```

The six candidate links: three NOAA GHCN family memberships, one NODD same-object
different retrieval scope, one NCEI vs NODD alternative station distribution,
one complementary GHSL discovery-shard relation (dependent surface/volume).
All are provenance hints, not independent observations, matching physical
objects, transitive equivalence, derivation authorization, model inputs or
rights transfers. The GHSL actual paired sample was confined to a fixed original
E2020 window. Overture product key remains unresolved; its mixed discovery
shard is not an established product identity. Do not count conflated Overture
providers as separate independent building evidence. No new provider-byte or
geo download, no new database, no live writes, no rights promotion. Exact valid
interval unknown; observation and knowledge times preserved separately.

Any future candidate review requires fresh registry metadata and matching pinned
documents; changed source versions deliberately fail closed. No automatic
relation insertion, source registration, geometric matching or model admission.
