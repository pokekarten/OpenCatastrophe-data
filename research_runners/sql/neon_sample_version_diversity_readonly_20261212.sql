-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
--
-- Version-diversity QC, not a stale-version verdict. READ ONLY.
-- Different endpoint snapshots, periods and release identifiers can legitimately
-- coexist under one Source-ID. Inspect product semantics before reconciliation.
-- Sample counts are NOT independently verified original-data coverage.
BEGIN READ ONLY;
WITH inventory AS (
 SELECT DISTINCT source_id
 FROM research.all_source_inventory_v0
 WHERE source_id IS NOT NULL AND source_id <> ''
), grouped AS (
 SELECT s.source_id,
  count(*) AS sample_rows,
  count(*) FILTER (WHERE s.product_version IS NULL OR btrim(s.product_version)='') AS missing_version_rows,
  count(DISTINCT NULLIF(btrim(s.product_version),'')) AS distinct_nonempty_version_labels,
  count(*) FILTER (WHERE s.sample_kind='public_metadata') AS metadata_rows,
  count(*) FILTER (WHERE s.sample_kind IN ('observed_values','geospatial_preview')) AS nonmetadata_rows,
  count(*) FILTER (WHERE s.model_input_approved IS TRUE) AS model_approved_rows,
  min(s.retrieved_at) AS first_retrieved_at,
  max(s.retrieved_at) AS last_retrieved_at
 FROM research.source_sample_v0 s
 GROUP BY s.source_id
)
SELECT g.*, EXISTS (SELECT 1 FROM inventory i WHERE i.source_id=g.source_id)
 AS inventory_matched,
 CASE
  WHEN NOT EXISTS (SELECT 1 FROM inventory i WHERE i.source_id=g.source_id)
   THEN 'ORPHAN_SOURCE_ID'
  WHEN g.missing_version_rows>0 THEN 'MISSING_VERSION_LABEL_REVIEW'
  WHEN g.distinct_nonempty_version_labels>1 THEN 'MULTIPLE_VERSION_LABELS_REVIEW'
  ELSE 'NO_VERSION_LABEL_CONFLICT_DETECTED'
 END AS version_qc_state
FROM grouped g
WHERE g.missing_version_rows>0 OR g.distinct_nonempty_version_labels>1
 OR NOT EXISTS (SELECT 1 FROM inventory i WHERE i.source_id=g.source_id)
ORDER BY version_qc_state,g.source_id;
ROLLBACK;
-- No automatic deduplication, deletion, rewriting, rights change or admission.
