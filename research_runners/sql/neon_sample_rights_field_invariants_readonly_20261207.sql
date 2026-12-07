-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only rights-field completeness and model-admission invariant.
-- Executed 2026-12-07 against insurance-risk-core / research.source_sample_v0.
-- Nonempty strings are not evidence of legally verified rights.
SELECT sample_kind,
       count(*) AS sample_rows,
       count(*) FILTER (WHERE btrim(rights_scope) = '') AS empty_rights_scope,
       count(*) FILTER (WHERE btrim(provider_license) = '') AS empty_provider_license,
       count(*) FILTER (WHERE btrim(licence_evidence_url) = '') AS empty_licence_evidence_url,
       count(*) FILTER (WHERE source_byte_persistence_authorized) AS byte_persistence_authorized,
       count(*) FILTER (WHERE model_input_approved) AS model_approved,
       count(*) FILTER (WHERE NOT research_only) AS non_research
FROM research.source_sample_v0
GROUP BY sample_kind
ORDER BY sample_kind;
-- Observed: geospatial_preview 71, observed_values 140, public_metadata 96.
-- Empty fields: 0 in all categories. Byte persistence flags: 10, 9, 2.
-- Model approved: 0. Non-research: 0.
-- No conclusion about original-byte SHA verification or actual reuse rights.
