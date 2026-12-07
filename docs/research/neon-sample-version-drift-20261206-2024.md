<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->
# Neon version-drift audit — 2026-12-06 20:24 CET

Slot 24, read-only on authorized Neon insurance-risk-core (square-resonance-68106861), database insurance, research schema, default branch. Current main AGENTS.md read; open PRs/issues checked. Existing PR #1867 reused, no source-specific PR overlap. Inventory 732 records / 731 distinct source IDs; this is a cross-lane identity overlap, not 732 independent sources.

Executed exact committed `research_runners/sql/neon_sample_version_drift_readonly_20261206.sql` against live Neon. Result 25 source IDs with more than one distinct product_version; zero candidate data rows with empty JSON payload (checked separately across all 284 rows); 143 sampled source IDs, 284 physical sample rows; 13 source IDs have at least one candidate row with persistence authorization, and 115 candidate source IDs have none. The 25 are REVIEW FLAGS, not 25 errors: version strings may encode dates, stations, advisory numbers or legitimate releases. Examples: de.bayern.hausumringe 8 versions/10 rows; nl.cbs.new-housing-permit-eur-per-m3-region-tenure.83673ned 6/28; noaa.coops.water-levels 5/6. Compare native product/version and target coverage before classifying a stale record; never overwrite a historical sample merely because a newer version exists.

New test detects version drift at source-ID level without promoting sample authenticity or conflating rights to persist with actual source-byte verification. SQL is read-only and reproducible; no new native downloads, licensed source sample, original-byte hash replay, model-path run, JSON/MD parity rerun, Neon write or merge in this unit. Current PR head before change 3207e883904336fe9b112cbf5ca4c3cd5844b1b3 had CI 47684890859 success and BLD4 47684890890 success. Recheck new exact-head CI after this change. Next: review the 25 version families against native provider release identifiers, spatial/temporal coverage and existing source-specific claims; obtain and independently hash a legally retainable native data sample for a currently unverified source.
