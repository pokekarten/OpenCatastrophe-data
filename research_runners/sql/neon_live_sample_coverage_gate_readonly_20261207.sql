-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only live coverage gate; run on insurance-risk-core / insurance.
-- Inventory lane duplicates are not automatically duplicate source IDs in the registry.
-- Candidate payload kind is not proof of independently verified original bytes.
WITH inventory AS (
 SELECT source_id, count(*) AS lane_rows
 FROM research.all_source_inventory_v0 GROUP BY source_id
), samples AS (
 SELECT source_id, count(*) AS sample_rows,
 count(*) FILTER (WHERE sample_kind='observed_values') AS observed_rows,
 count(*) FILTER (WHERE sample_kind='geospatial_preview') AS preview_rows,
 count(*) FILTER (WHERE sample_kind='public_metadata') AS metadata_rows,
 count(*) FILTER (WHERE model_input_approved IS TRUE) AS approved_rows,
 count(*) FILTER (WHERE sample_json IS NULL OR sample_json='{}'::jsonb) AS empty_payload_rows,
 count(*) FILTER (WHERE retrieved_at IS NULL OR product_version IS NULL OR btrim(product_version)='') AS missing_version_or_retrieval
 FROM research.source_sample_v0 GROUP BY source_id
)
SELECT (SELECT sum(lane_rows) FROM inventory) AS inventory_records,
 (SELECT count(*) FROM inventory) AS distinct_inventory_sources,
 (SELECT count(*) FROM inventory WHERE lane_rows>1) AS multi_lane_source_ids,
 (SELECT count(*) FROM samples) AS sources_with_samples,
 (SELECT coalesce(sum(sample_rows),0) FROM samples) AS sample_rows,
 (SELECT count(*) FROM inventory i LEFT JOIN samples s USING(source_id) WHERE s.source_id IS NULL) AS sources_without_samples,
 (SELECT count(*) FROM samples s LEFT JOIN inventory i USING(source_id) WHERE i.source_id IS NULL) AS orphan_sample_source_ids,
 (SELECT coalesce(sum(observed_rows),0) FROM samples) AS observed_kind_rows,
 (SELECT coalesce(sum(preview_rows),0) FROM samples) AS preview_kind_rows,
 (SELECT coalesce(sum(metadata_rows),0) FROM samples) AS metadata_kind_rows,
 (SELECT coalesce(sum(approved_rows),0) FROM samples) AS approved_rows,
 (SELECT coalesce(sum(empty_payload_rows),0) FROM samples) AS empty_payload_rows,
 (SELECT coalesce(sum(missing_version_or_retrieval),0) FROM samples) AS missing_version_or_retrieval;
