# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

import csv
import io
import json
import unittest

from research_runners.wa_wildfire_claims_socrata_v0 import FIELDS, audit


class WildfireClaimsQA(unittest.TestCase):
    def setUp(self):
        self.row = dict(zip(FIELDS, ("2026-10-30T00:00:00.000", "Residential Property", "99999", "10", "20.10", "3.01")))
        self.meta = {"id": "4iha-unm9", "columns": [{"fieldName": f} for f in FIELDS],
                     "description": "At least 10 wildfire claims, residential property, June 1, 2026."}

    def run_pair(self, left=None, right=None):
        if left is None:
            left = [self.row]
        if right is None:
            right = left
        stream = io.StringIO()
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(right)
        return audit(json.dumps(left).encode(), stream.getvalue().encode(), json.dumps(self.meta).encode())

    def test_same_pair_unknown_zip_and_no_admission(self):
        result = self.run_pair()
        self.assertEqual(result["unknown_zip_roles"], 1)
        self.assertIsNone(result["statewide_total"])
        self.assertFalse(result["model_input_approved"])

    def test_suppression_and_duplicate(self):
        for rows in ([dict(self.row, total_claims_reported="9")], [self.row, self.row]):
            with self.assertRaises(ValueError):
                self.run_pair(rows)

    def test_pair_mismatch(self):
        with self.assertRaises(ValueError):
            self.run_pair(right=[dict(self.row, total_paid_loss="3.02")])

    def test_scope_and_numeric_changes(self):
        for row in (dict(self.row, line_of_business="Commercial"), dict(self.row, total_incurred_loss="NaN"), dict(self.row, claims_reported_asofdate="2026-02-30T00:00:00.000")):
            with self.assertRaises(ValueError):
                self.run_pair([row])
        self.meta["description"] = "All claims"
        with self.assertRaises(ValueError):
            self.run_pair()
