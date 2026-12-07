# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Static guard of the intentionally grid-free public receipt."""
from pathlib import Path
import unittest


class PublicLandslideProjectionTests(unittest.TestCase):
    def test_select_whitelist_and_research_gate(self):
        path = (Path(__file__).resolve().parents[1] / "research_runners" / "sql"
                / "usgs_helene_landslide_public_projection_v0.sql")
        body = "\n".join(line for line in path.read_text().splitlines()
                         if not line.startswith("--"))
        select, where = body.split("\nFROM ", 1)
        self.assertEqual(select.strip(), """SELECT source_id,
       'positive_occurrence_reference_only'::text AS evidence_scope,
       true AS spatial_grid_withheld,
       false AS independent_holdout_verified,
       false AS model_input_approved""")
        self.assertIn("sample_id=147", where)
        self.assertIn("research_only IS TRUE", where)
        self.assertIn("model_input_approved IS FALSE", where)
        self.assertIn("source_byte_persistence_authorized IS FALSE", where)
        self.assertIn("sample_sha256=encode(sha256", where)
        for word in ("INSERT", "UPDATE", "DELETE", "CREATE", "ALTER", "DROP"):
            self.assertNotIn(word, body.upper())
