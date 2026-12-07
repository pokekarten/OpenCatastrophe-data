<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# FABDEM source qualification receipt

Machine-readable payload preserved verbatim as a fenced JSON evidence block; this is a research receipt, not a canonical inventory/projection family.

```json
{
  "date": "2026-12-06",
  "main": "c65a0cd45e95ac135f4e9576fa26ef51b0b1b765",
  "source_ids": [
    "uk.bristol.fabdem.v1-2",
    "eu.randall.inundation-patches.2026.v1"
  ],
  "evidence": {
    "fabdem_version": "V1-2 (2023-01-17)",
    "version_doi": "10.5523/bris.s5hqmjcdj8yo2ibzi9b4ew3sn",
    "provider": "https://research-information.bris.ac.uk/en/datasets/fabdem-v1-2/",
    "commercial_license": "https://www.fathom.global/insight/fabdem-download/",
    "upstream_license": "CC BY-NC-SA 4.0",
    "derived_record": "https://zenodo.org/records/23470601",
    "derived_record_evidence": "Indexed publisher record retrieved; direct record and API open failed. Overall package license field not independently verified.",
    "derived_version": "v1, 2026-10-19",
    "reported_patches": 3027,
    "reported_events": 7,
    "reported_archive_size": "19.0 GB",
    "archive_md5_reported_not_verified": "a32b3986413ced292f72510a8164d435",
    "scales_m_per_pixel": [
      10,
      25,
      100
    ],
    "scientific_boundary": "CEMS segmentation target; class 0 outside AOI not dry land; split by event. DEM contains FABDEM; no assumption that dropping channel clears rights."
  },
  "parity": {
    "method": "Fetched pinned JSON and generated MD through GitHub connector; compared header purpose/date/count, ordered IDs and all 11 rendered entry fields; not repository renderer byte-exact check.",
    "pairs": [
      {
        "stem": "landscape/sources-gis-cross-domain-20261104",
        "json_blob": "978aa186a59cf0d8c21a7f95c7910a91030e03e0",
        "md_blob": "d28775010ebad3c121dc595aaa5a0e9d0bfb6496",
        "entries": 6,
        "mismatches": 0
      },
      {
        "stem": "landscape/sources-paper-upstream-research-20261108",
        "json_blob": "cb85da784a3660f934c7a73ec940cbef0a2eeeec",
        "md_blob": "05a913def3b01359df7bc0b818f6e6229263c938",
        "entries": 5,
        "mismatches": 0
      }
    ],
    "duplicate_ids": 0
  },
  "tests": {
    "command": "python -m unittest discover -s tests -v (isolated checkout with only affected script and test)",
    "python": "3.13.5",
    "passed": 7,
    "failed": 0,
    "added": [
      "duplicate GIS",
      "duplicate upstream",
      "cross-inventory duplicate",
      "blank ID"
    ],
    "code_blob": "15c4570f0b7871dca67c4aa1289e595712c3fd0e",
    "test_blob": "0666164c1d95f8eafdf5bdaa93cf07e1c9f66793",
    "code_sha256": "90c21b04238a4ac4dc11c92911de383222b99d9294c131acf6f086d856a9a3cf",
    "test_sha256": "96f53e5f9b80a350c028a8d0130f6036b75ea870239fce60eaf08fe54dc930ea",
    "local_git_blob_identity_matches_remote": true,
    "full_repo_check": "NOT_RUN: Linux DNS failed for github.com; no full checkout"
  },
  "status": {
    "commercial_model_use": "BLOCKED_UNLESS_SEPARATE_LICENSE",
    "redistribution": "NOT_APPROVED",
    "research_only": "CONDITIONAL_ON_USE_SPECIFIC_RIGHTS",
    "original_bytes": "NOT_DOWNLOADED",
    "neon": "NOT_ATTEMPTED",
    "model_input": "NOT_TESTED",
    "admission": "NOT_ADMITTED"
  },
  "next": "Obtain authoritative package-level rights and FABDEM commercial permission or independently construct replacement features from separately qualified terrain data (e.g. eligible Copernicus GLO-30 tiles); verify other upstream layers and event split. Do not copy restricted archive. Re-run full repo checks when checkout available."
}
```
