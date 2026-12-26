# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic matrix checks; no provider geography, model or rights admitted."""
from __future__ import annotations

from copy import deepcopy
import json
import unittest

from scripts.region_peril_coverage_matrix_v0 import (
    _load_json, build_matrix, VERSION, MAX_CELLS,
)
from scripts.region_peril_readiness_v0 import RegionPerilError, region_key


class RegionPerilMatrixTests(unittest.TestCase):
    @staticmethod
    def fixture():
        return {
            "schema_version": VERSION,
            "regions": [
                {"country_iso3": "USA", "admin_system": "US_CENSUS_TIGER_2026",
                 "admin_level": "ADM2", "admin_id": "22071",
                 "boundary_year": 2026},
                {"country_iso3": "USA", "admin_system": "US_CENSUS_TIGER_2026",
                 "admin_level": "ADM2", "admin_id": "22073",
                 "boundary_year": 2026},
            ],
            "perils": ["windstorm", "flood_river"],
            "evidence": [],
        }

    @staticmethod
    def original_boundary_evidence(doc, *, peril="flood_river", region_index=0):
        geo = doc["regions"][region_index]
        key = region_key({**geo, "peril": peril})
        return {
            "schema_version": "OC_REGION_PERIL_EVIDENCE_V0",
            "scope": {**geo, "peril": peril},
            "evidence": [
                {"role": "admin_boundary",
                 "source_id": "official.census.2026",
                 "source_sha256": "a"*64,
                 "region_key": key,
                 "peril": "all",
                 "evidence_level": "original_qc_claimed"},
            ],
        }

    def test_all_declared_cells_remain_visible_and_empty_when_no_evidence(self):
        out = build_matrix(self.fixture())
        self.assertEqual(out["target_region_count"], 2)
        self.assertEqual(out["target_peril_count"], 2)
        self.assertEqual(out["target_cell_count"], 4)
        self.assertEqual(out["no_evidence_cell_count"], 4)
        self.assertEqual(len(out["cells"]), 4)
        self.assertTrue(all(len(r["missing_catalogued_roles"]) == 8
                            for r in out["cells"]))
        self.assertFalse(out["true_global_geography_or_peril_coverage_proven"])

    def test_one_submitted_parish_peril_does_not_populate_other_three_cells(self):
        doc = self.fixture()
        doc["evidence"] = [self.original_boundary_evidence(doc)]
        out = build_matrix(doc)
        self.assertEqual(out["evidence_supplied_cell_count"], 1)
        self.assertEqual(out["no_evidence_cell_count"], 3)
        hit = [x for x in out["cells"] if x["source_receipt_count"]][0]
        self.assertEqual(hit["region_key"], "USA:US_CENSUS_TIGER_2026:ADM2:22071:2026")
        self.assertEqual(hit["peril"], "flood_river")
        self.assertEqual(hit["claimed_original_qc_roles"], ["admin_boundary"])
        self.assertEqual(hit["missing_catalogued_roles"],
                         sorted(set(["asset_geometry", "asset_values",
                                     "hazard_event_catalogue", "hazard_intensity",
                                     "vulnerability", "policy_terms", "validation_holdout"])))
        self.assertFalse(out["automatic_model_admission_allowed"])

    def test_original_claim_is_not_external_source_validation(self):
        doc = self.fixture()
        doc["evidence"] = [self.original_boundary_evidence(doc)]
        out = build_matrix(doc)
        self.assertFalse(out["independent_provider_bytes_or_licences_verified"])
        self.assertEqual(out["all_eight_roles_claimed_original_qc_cell_count"], 0)

    def test_input_region_order_and_peril_order_do_not_change_rows(self):
        doc = self.fixture()
        doc["evidence"] = [self.original_boundary_evidence(doc)]
        shuffled = deepcopy(doc)
        shuffled["regions"].reverse()
        shuffled["perils"].reverse()
        self.assertEqual(build_matrix(doc), build_matrix(shuffled))

    def test_repeated_peril_is_rejected(self):
        doc = self.fixture()
        doc["perils"] = ["windstorm", "windstorm"]
        with self.assertRaises(RegionPerilError):
            build_matrix(doc)

    def test_ambiguous_all_perils_is_rejected(self):
        doc = self.fixture()
        doc["perils"] = ["all"]
        with self.assertRaises(RegionPerilError):
            build_matrix(doc)

    def test_repeated_administrative_id_is_rejected(self):
        doc = self.fixture()
        doc["regions"].append(deepcopy(doc["regions"][0]))
        with self.assertRaises(RegionPerilError):
            build_matrix(doc)

    def test_outside_target_parish_or_different_vintage_rejected(self):
        for mutation in ("outside_parish", "different_year", "unlisted_peril"):
            doc = self.fixture()
            receipt = self.original_boundary_evidence(doc)
            if mutation == "outside_parish":
                receipt["scope"]["admin_id"] = "22075"
            elif mutation == "different_year":
                receipt["scope"]["boundary_year"] = 2025
                receipt["scope"]["admin_system"] = "OTHER_2025"
            else:
                receipt["scope"]["peril"] = "earthquake"
            receipt["evidence"] = []
            doc["evidence"] = [receipt]
            with self.subTest(mutation=mutation):
                with self.assertRaises(RegionPerilError):
                    build_matrix(doc)

    def test_duplicate_document_same_parish_peril_rejected(self):
        doc = self.fixture()
        receipt = self.original_boundary_evidence(doc)
        doc["evidence"] = [receipt, deepcopy(receipt)]
        with self.assertRaises(RegionPerilError):
            build_matrix(doc)

    def test_injected_claimed_model_status_cannot_grant_admission(self):
        doc = self.fixture()
        receipt = self.original_boundary_evidence(doc)
        receipt["evidence"][0]["evidence_level"] = "model_admitted"
        doc["evidence"] = [receipt]
        with self.assertRaises(RegionPerilError):
            build_matrix(doc)

    def test_cross_peril_reused_hazard_rejected(self):
        doc = self.fixture()
        receipt = self.original_boundary_evidence(doc)
        receipt["evidence"] = [
            {"role": "hazard_intensity",
             "source_id": "fictional.river-hazard", "source_sha256": None,
             "region_key": region_key(receipt["scope"]), "peril": "windstorm",
             "evidence_level": "catalogued"}
        ]
        doc["evidence"] = [receipt]
        with self.assertRaises(RegionPerilError):
            build_matrix(doc)

    def test_budget_blocks_large_cartesian_product(self):
        doc = self.fixture()
        doc["regions"] = [
            {**doc["regions"][0], "admin_id": f"{20000+i:05d}"}
            for i in range(200)
        ]
        doc["perils"] = [f"peril_{i:02d}" for i in range(24)]
        self.assertGreater(len(doc["regions"])*len(doc["perils"]), MAX_CELLS)
        with self.assertRaises(RegionPerilError):
            build_matrix(doc)

    def test_byte_parser_rejects_duplicate_json_keys(self):
        with self.assertRaises(RegionPerilError):
            _load_json(b'{"schema_version":"v1","schema_version":"v2"}')

    def test_byte_parser_rejects_nonfinite_numbers(self):
        with self.assertRaises(RegionPerilError):
            _load_json(b'{"value": NaN}')

    def test_byte_parser_rejects_oversized_and_invalid_utf8(self):
        for raw in (b"0" * 1_000_001, b"\xff"):
            with self.subTest(raw=raw[:8]):
                with self.assertRaises(RegionPerilError):
                    _load_json(raw)



class GermanStatisticalCoverageQuestionTests(unittest.TestCase):
    def receipt(self):
        from scripts.region_peril_coverage_matrix_v0 import DEU_CROSSWALK_RECEIPT
        return DEU_CROSSWALK_RECEIPT.read_bytes()

    def test_exact_logged_aggregate_builds_all_32_questions_without_coverage(self):
        from scripts.region_peril_coverage_matrix_v0 import build_deu_nuts2021_questions, DEU_CROSSWALK_RECEIPT_SHA256
        import hashlib
        raw=self.receipt()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),DEU_CROSSWALK_RECEIPT_SHA256)
        result=build_deu_nuts2021_questions(raw)
        self.assertEqual((result["target_region_count"],result["target_peril_count"],result["target_cell_count"]),(16,2,32))
        self.assertEqual((result["historical_provisional_region_count"],result["historical_withheld_region_count"],
                          result["candidate_question_count"],result["unresolved_question_count"]),(14,2,28,4))
        self.assertEqual((result["no_evidence_cell_count"],result["evidence_supplied_cell_count"]),(32,0))
        self.assertIn("ADM1",result["source_crosswalk_direction"])
        self.assertIn("NUTS1",result["source_crosswalk_direction"])
        self.assertFalse(result["original_geometry_revalidated_this_run"])
        self.assertFalse(result["coverage_or_risk_measured"])
        self.assertFalse(result["automatic_model_admission_allowed"])
        self.assertFalse(result["true_global_geography_or_peril_coverage_proven"])
        for cell in result["cells"]:
            self.assertIn(":NUTS1:",cell["region_key"])
            self.assertEqual(cell["geographic_scope_kind"],"statistical_NUTS1_2021_not_administrative_ADM1")
            self.assertEqual(len(cell["missing_catalogued_roles"]),8)
            self.assertEqual(len(cell["missing_original_qc_roles"]),8)
            self.assertFalse(cell["evidence_document_supplied"])
            self.assertFalse(cell["legal_admin_equivalence_verified"])
            self.assertIsNone(cell["geoboundaries_source_shape_id"])
            self.assertIsNone(cell["risk_estimate"])
            self.assertIsNone(cell["peril_coverage"])
            self.assertIsNone(cell["insured_exposure"])

    def test_held_out_regions_never_receive_a_candidate_code(self):
        from scripts.region_peril_coverage_matrix_v0 import build_deu_nuts2021_questions
        result=build_deu_nuts2021_questions(self.receipt())
        held=[r for r in result["cells"] if r["crosswalk_status"]=="unresolved_withheld_competing_overlap"]
        self.assertEqual({(r["target_statistical_region_code"],r["peril"]) for r in held},
                         {(code,peril) for code in ("DE3","DE5") for peril in ("windstorm","flood_river")})
        for r in held:
            self.assertIsNone(r["candidate_nuts1_code"])
            self.assertEqual(r["withheld_best_nuts1_code"],r["target_statistical_region_code"])
            exact=.112443 if r["target_statistical_region_code"]=="DE3" else .176251
            self.assertEqual(r["withheld_diagnostic"]["runner_up_share_rounded"],exact)
        provisional=[r for r in result["cells"] if r["crosswalk_status"]=="provisional_polygon_supported_candidate_only"]
        self.assertEqual(len(provisional),28)
        self.assertTrue(all(r["candidate_nuts1_code"]==r["target_statistical_region_code"] for r in provisional))

    def test_statistical_namespace_cannot_alias_administrative_region(self):
        from scripts.region_peril_readiness_v0 import DEU_NUTS2021_SYSTEM
        scope=dict(country_iso3="DEU",admin_system=DEU_NUTS2021_SYSTEM,admin_level="NUTS1",
                   admin_id="DE1",boundary_year=2021,peril="windstorm")
        self.assertIn(":NUTS1:",region_key(scope))
        adm=dict(scope,admin_system="GEOBOUNDARIES_DEU_2021",admin_level="ADM1")
        self.assertNotEqual(region_key(scope),region_key(adm))
        for altered in (dict(scope,admin_level="ADM1"),dict(scope,admin_system="GEOBOUNDARIES_DEU_2021"),
                        dict(scope,admin_id="DEZ"),dict(scope,boundary_year=2016),dict(scope,country_iso3="AUT")):
            with self.assertRaises(RegionPerilError):region_key(altered)

    def test_changed_crosswalk_receipt_never_self_authorizes(self):
        from scripts.region_peril_coverage_matrix_v0 import build_deu_nuts2021_questions
        raw=self.receipt()
        for key,value in (("withheld_count",0),("insurance_model_input_admitted",True),
                          ("nuts_vintage","2016"),("original_geoboundaries_sha256","0"*64),
                          ("polygon_supported_provisional_nuts_codes",["DE3"])):
            doc=json.loads(raw);doc[key]=value
            with self.assertRaisesRegex(RegionPerilError,"independent retained CAT3"):
                build_deu_nuts2021_questions(json.dumps(doc).encode())
        with self.assertRaises(RegionPerilError):
            build_deu_nuts2021_questions(raw+b" ")

    def test_frozen_aggregate_replay_is_deterministic(self):
        from scripts.region_peril_coverage_matrix_v0 import build_deu_nuts2021_questions
        raw=self.receipt()
        self.assertEqual(build_deu_nuts2021_questions(raw),build_deu_nuts2021_questions(raw))


if __name__ == "__main__":
    unittest.main()
