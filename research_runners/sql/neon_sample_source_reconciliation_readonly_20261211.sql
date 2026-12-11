-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
--
-- Source-ID reconciliation drilldown. Read-only and deterministic.
-- No claim of original-byte verification or legal/model approval.
-- Target: insurance-risk-core / research.
BEGIN READ ONLY;
WITH inventory AS (
 SELECT source_id, count(*) AS inventory_rows
 FROM research.all_source_inventory_v0
 WHERE source_id IS NOT NULL AND source_id <> ''
 GROUP BY source_id
), samples AS (
 SELECT source_id, count(*) AS sample_rows,
 count(*) FILTER (WHERE sample_kind='observed_values') AS observations,
 count(*) FILTER (WHERE sample_kind='geospatial_preview') AS previews,
 count(*) FILTER (WHERE sample_kind='public_metadata') AS metadata
 FROM research.source_sample_v0 GROUP BY source_id
)
SELECT COALESCE(i.source_id,s.source_id) AS source_id,
 CASE WHEN i.source_id IS NULL THEN 'ORPHAN_SAMPLE_SOURCE'
      WHEN s.source_id IS NULL THEN 'INVENTORY_WITHOUT_SAMPLE'
      WHEN i.inventory_rows>1 THEN 'DUPLICATE_INVENTORY_SOURCE'
      WHEN s.observations=0 AND s.previews=0 THEN 'METADATA_ONLY'
      ELSE 'HAS_NONMETADATA_SAMPLE_UNVERIFIED' END AS qc_state,
 COALESCE(i.inventory_rows,0) AS inventory_rows,
 COALESCE(s.sample_rows,0) AS sample_rows,
 COALESCE(s.observations,0) AS observations,
 COALESCE(s.previews,0) AS previews,
 COALESCE(s.metadata,0) AS metadata
FROM inventory i FULL OUTER JOIN samples s USING(source_id)
WHERE i.source_id IS NULL OR s.source_id IS NULL
 OR i.inventory_rows>1 OR (s.observations=0 AND s.previews=0)
ORDER BY qc_state,source_id;
ROLLBACK;
