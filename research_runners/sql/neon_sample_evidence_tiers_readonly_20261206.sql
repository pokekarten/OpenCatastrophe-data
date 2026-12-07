-- SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
-- SPDX-License-Identifier: Apache-2.0
-- Read-only evidence tiers: source-byte persistence authorization is not proof
-- of byte identity, source coverage, native values or model approval.
SELECT sample_kind, source_byte_persistence_authorized,
       count(*) AS sample_rows, count(DISTINCT source_id) AS distinct_source_ids,
       count(*) FILTER (WHERE structural_checks_pass IS TRUE) AS structural_pass_rows
FROM research.source_sample_quality_audit_v1
GROUP BY sample_kind, source_byte_persistence_authorized
ORDER BY sample_kind, source_byte_persistence_authorized;
