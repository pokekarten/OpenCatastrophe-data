# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import copy
import json
from pathlib import Path
import unittest
from scripts import export_cat_source_relation_candidates_v0 as owner

ROOT=Path(__file__).resolve().parents[1]

class SourceRelationCandidates(unittest.TestCase):
    def setUp(self):
        self.rows=copy.deepcopy(list(owner.EXPECTED.values()))
    def read(self,path):
        return owner.read_bounded(ROOT,path)
    def export(self):
        return owner.candidates(self.rows,self.read)
    def test_actual_public_evidence_and_relation_scope(self):
        result=self.export()
        edges=result["relation_candidates"]
        self.assertEqual(len(edges),6)
        self.assertEqual(len({(e["origin_key"],e["target_key"],e["relation_type"]) for e in edges}),6)
        for edge in edges:
            self.assertEqual(set(edge),{"origin_key","target_key","relation_type","note"})
            self.assertNotEqual(edge["origin_key"],edge["target_key"])
            note=json.loads(edge["note"])
            self.assertIs(note["raw_admission"],False)
            self.assertIs(note["model_input_approved"],False)
            self.assertIs(note["physical_identity"],False)
            self.assertIs(note["independence_claim"],False)
            self.assertIsNone(note["valid_from"])
            self.assertIsNone(note["valid_to"])
            self.assertTrue(note["observed_source_utc"])
            self.assertTrue(note["knowledge_as_of"])
            for pin in note["evidence"]:
                self.assertEqual(owner.git_blob(self.read(pin["path"])),pin["git_blob_sha"])
                self.assertEqual(pin["url"],owner.evidence_url(pin["path"]))
        self.assertEqual(len(result["unmatched_product_keys"]),2)
        self.assertFalse(result["registry_write_authorized"])
        self.assertFalse(result["physical_asset_matches_created"])
        self.assertFalse(result["raw_data_downloaded"])
        volume=next(e for e in edges if e["origin_key"]==owner.VOLUME)
        self.assertIn("m3",json.loads(volume["note"])["scope"])
        self.assertIn("m2",json.loads(volume["note"])["scope"])
        self.assertIn("discovery",volume["relation_type"])
    def test_order_independent(self):
        expected=self.export()
        self.rows.reverse()
        self.assertEqual(self.export(),expected)
    def test_missing_canonical_id_not_alias(self):
        self.rows[0]["source_key"]="fake:"+self.rows[0]["source_id"]
        with self.assertRaisesRegex(ValueError,"missing canonical"):
            self.export()
    def test_duplicate_source_key(self):
        self.rows.append(copy.deepcopy(self.rows[0]))
        with self.assertRaisesRegex(ValueError,"duplicate source key"):
            self.export()
    def test_source_record_pin_mismatch(self):
        self.rows[0]["git_blob_sha"]="1"*40
        with self.assertRaisesRegex(ValueError,"changed source record pin"):
            self.export()
    def test_no_rights_promotion(self):
        self.rows[0]["admissible_for_raw"]=True
        with self.assertRaises(ValueError):
            self.export()
    def test_changed_document_pin(self):
        with self.assertRaisesRegex(ValueError,"changed evidence blob"):
            owner.candidates(self.rows,lambda p:self.read(p)+b"\n")
    def test_caller_supplied_alias_cycle_or_self_not_transferred(self):
        original=self.export()
        # Caller extras never define relation edges; only immutable owner rules do.
        for i,row in enumerate(self.rows):
            row["relation_type"]="derived_from"
            row["origin_key"]=row["source_key"]
            row["target_key"]=self.rows[(i+1)%len(self.rows)]["source_key"]
        self.rows[0]["target_key"]=self.rows[0]["source_key"]
        self.assertEqual(self.export(),original)
        self.assertNotIn("derived_from",[e["relation_type"] for e in original["relation_candidates"]])
    def test_rolling_access_is_not_hash_alias(self):
        result=self.export()
        e=next(x for x in result["relation_candidates"] if x["relation_type"]=="same_object_different_retrieval_scope")
        self.assertIn("prefix hash",json.loads(e["note"])["scope"])
        self.assertNotIn("same_bytes",[x["relation_type"] for x in result["relation_candidates"]])

if __name__=="__main__":
    unittest.main()
