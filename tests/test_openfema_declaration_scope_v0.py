# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic regressions only; no original external rows."""
import json
import unittest
from research_runners.openfema_declaration_scope_v0 import validate, SourceError, FLAGS

def row(i, **changes):
    r={"id":f"synthetic-{i}","disasterNumber":999999,"state":"XY",
       "declarationType":"DR","femaDeclarationString":"DR-999999-XY",
       "fipsStateCode":"99","fipsCountyCode":f"{i:03d}","designatedArea":f"synthetic-{i}",
       "tribalRequest":False,**{f:f=="paProgramDeclared" for f in FLAGS}}
    r.update(changes)
    return r

def fixture(rows, **changes):
    m={"entityname":"DisasterDeclarationsSummaries","version":"v2","format":"json",
       "filter":"disasterNumber eq 999999","top":100,"skip":0,"count":0,
       "url":"/api/open/v2/DisasterDeclarationsSummaries?%24filter=disasterNumber+eq+999999&%24top=100"}
    m.update(changes)
    return json.dumps({"metadata":m,"DisasterDeclarationsSummaries":rows}).encode()

class ScopeTest(unittest.TestCase):
    def test_count_disagreement_and_flags(self):
        r=validate(fixture([row(1,ihProgramDeclared=True),row(2)]),999999)
        self.assertEqual(r["returned_rows"],2)
        self.assertEqual(r["unique_declarations"],1)
        self.assertEqual(r["county_roles"],2)
        self.assertEqual(r["program_true_row_counts"]["ihProgramDeclared"],1)
        self.assertEqual(r["program_true_row_counts"]["iaProgramDeclared"],0)
        self.assertFalse(r["metadata_count_matches_returned"])
        self.assertFalse(r["complete_catalog_verified"])
        self.assertFalse(r["model_input_approved"])
    def test_noncounty_and_tribal_remain_roles(self):
        r=validate(fixture([row(1,fipsCountyCode=None),row(2,tribalRequest=True),row(3)]),999999)
        self.assertEqual(r["noncounty_or_tribal_roles"],2)
        self.assertEqual(r["county_roles"],1)
    def test_invalid_rows(self):
        for bad in [row(2,ihProgramDeclared=None),row(2,iaProgramDeclared=0),
                    row(2,fipsCountyCode="001"),row(2,disasterNumber=123),
                    row(2,fipsStateCode="9"),row(2,id="synthetic-1")]:
            with self.subTest(bad=bad), self.assertRaises(SourceError):
                validate(fixture([row(1),bad]),999999)
    def test_bad_boundary(self):
        for changes in [{"count":True},{"skip":1},{"top":1},{"url":"https://example.org/bad"},
                        {"filter":"disasterNumber eq 1"}]:
            with self.subTest(changes=changes), self.assertRaises(SourceError):
                validate(fixture([row(1),row(2)],**changes),999999)
