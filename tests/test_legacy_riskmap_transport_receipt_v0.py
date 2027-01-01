# SPDX-FileCopyrightText: 2027 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import json,unittest
from research_runners.legacy_riskmap_transport_receipt_v0 import BOOK,run,validate
class LegacyRiskmapTransport(unittest.TestCase):
    def test_actual_recovered_receipts(self):
        r=run()
        self.assertEqual(r["records"],36)
        self.assertEqual(r["archive_transport_bytes"],1996603917)
        self.assertFalse(r["archive_content_validated"])
        self.assertFalse(r["model_input_approved"])
    def test_reject_admission_and_corrupt_hash(self):
        d=json.loads(BOOK.read_bytes())
        r=next(x for x in d["records"] if x["receipt"] and x["receipt"]["status"]=="ARCHIVE_RECEIVED_RESEARCH_ONLY")
        r["receipt"]["model_input_approved"]=True
        with self.assertRaises(ValueError):validate(d)
        r["receipt"]["model_input_approved"]=False
        r["receipt"]["sha256"]="invalid"
        with self.assertRaises(ValueError):validate(d)
    def test_missing_failed_job_is_not_complete(self):
        d=json.loads(BOOK.read_bytes())
        d["records"]=[x for x in d["records"] if x["source"]!="gwis"]
        with self.assertRaises(ValueError):validate(d)
