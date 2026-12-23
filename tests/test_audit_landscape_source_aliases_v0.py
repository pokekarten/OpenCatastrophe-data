# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Real catalog and controlled identity-preservation cases for alias audit."""
from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import unittest

from scripts.audit_landscape_source_aliases_v0 import audit, _url_key

ROOT = Path(__file__).resolve().parents[1]


class LandscapeSourceAliasTests(unittest.TestCase):
    def test_real_register_is_valid_and_has_no_automatic_changes(self):
        payload = json.loads((ROOT / "landscape/sources.json").read_text(encoding="utf-8"))
        result = audit(payload)
        self.assertEqual(result["entries_checked"], len(payload["entries"]))
        self.assertEqual(result["review_needed"], bool(result["possible_alias_groups"]))
        self.assertFalse(result["automatic_merge_authorized"])

    def test_transport_alias_flags_version_and_rights_without_merging(self):
        a = {"candidate_id": "sample.v1", "authoritative_url": "https://EXAMPLE.org:443/data/",
             "name": "Sample v1", "provider": "P", "temporal_scope": "2020",
             "resolution_or_granularity": "1 km", "rights_review_status": "not_reviewed",
             "admission_status": "not_admitted"}
        b = deepcopy(a)
        b.update(candidate_id="sample.v2", authoritative_url="https://example.org/data",
                 name="Sample v2", temporal_scope="2021", rights_review_status="reviewed")
        result = audit({"entries": [a, b]})
        group = result["possible_alias_groups"][0]
        self.assertEqual(group["candidate_ids"], ["sample.v1", "sample.v2"])
        self.assertEqual(group["identity_or_rights_differences"]["temporal_scope"], ["2020", "2021"])
        self.assertEqual(group["identity_or_rights_differences"]["rights_review_status"], ["not_reviewed", "reviewed"])
        self.assertFalse(group["automatic_merge_authorized"])

    def test_resource_query_is_not_discarded_and_duplicate_ids_fail(self):
        base = {"candidate_id": "a", "authoritative_url": "https://example.org/data?release=1"}
        other = {"candidate_id": "b", "authoritative_url": "https://example.org/data?release=2"}
        self.assertFalse(audit({"entries": [base, other]})["review_needed"])
        with self.assertRaises(ValueError):
            audit({"entries": [base, dict(base)]})


    def test_ipv6_ports_and_control_characters(self):
        self.assertEqual(_url_key("https://[2001:db8::1]:443/a/"), "https://[2001:db8::1]/a")
        self.assertEqual(_url_key("https://[2001:db8::1]:8443/a"), "https://[2001:db8::1]:8443/a")
        for invalid in ("https://example.org/with space", "https://example.org/a\nb", "https://u:p@example.org"):
            with self.assertRaises(ValueError):
                _url_key(invalid)

    def test_unknown_value_is_not_a_literal_label(self):
        a = {"candidate_id":"a","authoritative_url":"https://example.org","temporal_scope":None}
        b = {"candidate_id":"b","authoritative_url":"https://example.org/","temporal_scope":"None"}
        group = audit({"entries":[a,b]})["possible_alias_groups"][0]
        self.assertIn(None, group["identity_or_rights_differences"]["temporal_scope"])
        self.assertIn("None", group["identity_or_rights_differences"]["temporal_scope"])


if __name__ == "__main__":
    unittest.main()
