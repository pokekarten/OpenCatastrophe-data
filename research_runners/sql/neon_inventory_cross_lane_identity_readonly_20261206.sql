-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Non-destructive cross-lane identity audit for inventory duplicates.
-- Run on insurance-risk-core / insurance; no writes or model approval.
-- A duplicate source_id across landscape and manifest is not necessarily a
-- duplicate product or erroneous source: inspect canonical files first.
WITH duplicates AS (
 SELECT source_id, count(*) AS inventory_rows,
        count(DISTINCT record_type) AS lane_count,
        string_agg(DISTINCT record_type, ', ' ORDER BY record_type) AS lanes,
        string_agg(DISTINCT source_registry_path, ' | ' ORDER BY source_registry_path) AS paths
 FROM research.all_source_inventory_v0
 GROUP BY source_id HAVING count(*) > 1
), sample_counts AS (
 SELECT source_id, count(*) AS actual_sample_rows,
        count(*) FILTER (WHERE model_input_approved IS TRUE) AS approved_rows
 FROM research.source_sample_v0 GROUP BY source_id
)
SELECT d.source_id,d.inventory_rows,d.lane_count,d.lanes,d.paths,
       coalesce(s.actual_sample_rows,0) AS actual_sample_rows,
       coalesce(s.approved_rows,0) AS approved_rows
FROM duplicates d LEFT JOIN sample_counts s USING(source_id)
ORDER BY d.source_id;
