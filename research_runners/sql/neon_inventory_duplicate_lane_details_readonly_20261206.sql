-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only duplicate source-ID diagnostic. Run against authorized insurance-risk-core / insurance.
-- A duplicate source ID across inventory lanes is not by itself a duplicate dataset.
-- Never use this query to delete rows or infer original-sample/model admission.
WITH duplicated AS (
  SELECT source_id, count(*) AS inventory_records
  FROM research.all_source_inventory_v0
  GROUP BY source_id HAVING count(*) > 1
), sample_counts AS (
  SELECT source_id,
    count(*) AS sample_rows,
    count(*) FILTER (WHERE sample_kind = 'public_metadata') AS metadata_rows,
    count(*) FILTER (WHERE sample_kind IN ('observed_values','geospatial_preview')) AS candidate_rows,
    count(*) FILTER (WHERE model_input_approved IS TRUE) AS approved_rows
  FROM research.source_sample_v0 GROUP BY source_id
)
SELECT d.source_id, d.inventory_records,
  coalesce(s.sample_rows,0) AS sample_rows,
  coalesce(s.metadata_rows,0) AS metadata_rows,
  coalesce(s.candidate_rows,0) AS candidate_rows,
  coalesce(s.approved_rows,0) AS approved_rows
FROM duplicated d LEFT JOIN sample_counts s USING(source_id)
ORDER BY d.source_id;
