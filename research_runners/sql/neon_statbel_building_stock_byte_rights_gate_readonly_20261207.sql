-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Slot 24: Statbel cadastral building-stock sample rights / QC gate.
-- Read-only. No original-byte admission inferred from rights rows.
-- Source: be.statbel.cadastral-building-stock.2026
-- Expected 2026-12-07 snapshot: 16 observed_values, IDs 214..229,
-- product_version 2026-01-01, all byte-persistence=false.
SELECT source_id, sample_kind, product_version,
       count(*) AS sample_rows,
       min(sample_id) AS first_id, max(sample_id) AS last_id,
       count(*) FILTER (WHERE structural_checks_pass) AS structural_pass,
       count(*) FILTER (WHERE model_input_approved) AS model_approved,
       count(*) FILTER (WHERE source_byte_persistence_authorized) AS byte_persistence_authorized,
       count(*) FILTER (WHERE rights_records > 0) AS linked_rights_rows,
       count(*) FILTER (WHERE allowed_scopes > 0) AS with_some_allowed_scope,
       count(*) FILTER (WHERE 'ORIGINAL_BYTE_PERSISTENCE_NOT_MARKED_AUTHORIZED' = ANY(review_flags)) AS byte_review_flags,
       min(retrieved_at) AS earliest_retrieval, max(retrieved_at) AS latest_retrieval
FROM research.source_sample_quality_audit_v1
WHERE source_id = 'be.statbel.cadastral-building-stock.2026'
GROUP BY source_id, sample_kind, product_version
ORDER BY sample_kind, product_version;
-- Gate: 'with_some_allowed_scope' is NOT proof that the allowed scope
-- covers original bytes, commercial modelling, training or redistribution.
-- Follow-up: inspect exact right scope and authoritative publisher terms,
-- then independently verify original response bytes/hash before any import.
