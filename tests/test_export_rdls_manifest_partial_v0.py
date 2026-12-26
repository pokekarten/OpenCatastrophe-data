# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from scripts import export_rdls_manifest_partial_v0 as adapter
from scripts.manifest_identity import manifest_sha256
from scripts.validate_manifest import ManifestError, assert_public_asset_allowed, load_manifest

ROOT = Path(__file__).resolve().parents[1]
GOOGLE = "google.open-buildings.v3"
MICROSOFT = "microsoft.globalml-building-footprints"


class RDLSManifestPartialTests(unittest.TestCase):
    def setUp(self) -> None:
        self.manifests = {
            key: load_manifest(ROOT / "manifests" / (key + ".json"))
            for key in (GOOGLE, MICROSOFT)
        }

    def test_actual_building_sources_preserve_unknowns_and_review_scope(self) -> None:
        for key, manifest in self.manifests.items():
            with self.subTest(source=key):
                result = adapter.project_manifest(manifest)
                draft = result["rdls_partial"]
                self.assertEqual(draft["id"], key)
                self.assertEqual(draft["risk_data_type"], ["exposure"])
                self.assertEqual(draft["publisher"]["name"], manifest["provider"])
                self.assertEqual(draft["license"], manifest["licensing"]["spdx_expression"])
                self.assertEqual(draft["links"][0], {"href": adapter.RDLS_URL, "rel": "describedby"})
                self.assertEqual(result["source_manifest_sha256"], manifest_sha256(manifest))
                self.assertEqual(result["missing_required"], ["contact_point", "creator", "spatial", "resources"])
                self.assertEqual(result["unmapped_source_metadata"]["spatial"], manifest["spatial"])
                self.assertEqual(result["unmapped_source_metadata"]["temporal"], manifest["temporal"])
                self.assertEqual(result["unmapped_source_metadata"]["licensing"], manifest["licensing"])
                self.assertEqual(result["rdls_schema_validation"], "not_run")
                self.assertFalse(result["rdls_conformant"])
                self.assertFalse(result["raw_or_derived_admission"])
                self.assertFalse(result["model_input_admitted"])
                self.assertNotIn("exposure", draft)
                self.assertNotIn("temporal", draft)
                for field in result["missing_required"]:
                    self.assertNotIn(field, draft)
                for kind in ("raw", "derived"):
                    with self.assertRaises(ManifestError):
                        assert_public_asset_allowed(manifest, kind)
        google = adapter.project_manifest(self.manifests[GOOGLE])
        ms = adapter.project_manifest(self.manifests[MICROSOFT])
        self.assertEqual(google["rdls_partial"]["version"], "v3")
        self.assertNotIn("version", ms["rdls_partial"])
        self.assertIsNone(ms["unmapped_source_metadata"]["version_or_release"])
        self.assertEqual(google["rdls_partial"]["license"], "CC-BY-4.0")
        self.assertEqual(ms["rdls_partial"]["license"], "CDLA-Permissive-2.0")
        self.assertEqual(json.dumps(google, sort_keys=True),
                         json.dumps(adapter.project_manifest(self.manifests[GOOGLE]), sort_keys=True))

    def test_unknown_rights_role_or_model_layer_fails_closed(self) -> None:
        for field, value in (("dataset_id", "other.dataset"), ("provider", "Other"),
                             ("canonical_source", "https://example.org/"),
                             ("modelling_layer", "observed_loss")):
            manifest = copy.deepcopy(self.manifests[GOOGLE])
            manifest[field] = value
            with self.subTest(field=field), self.assertRaises(ManifestError):
                adapter.project_manifest(manifest)
        manifest = copy.deepcopy(self.manifests[GOOGLE])
        manifest["licensing"]["status"] = "unknown"
        with self.assertRaises(ManifestError):
            adapter.project_manifest(manifest)
        manifest = copy.deepcopy(self.manifests[GOOGLE])
        manifest["privacy"]["personal_data_status"] = "unknown"
        with self.assertRaises(ManifestError):
            adapter.project_manifest(manifest)

    def test_raw_artifact_or_broader_review_are_not_silently_projected(self) -> None:
        manifest = copy.deepcopy(self.manifests[GOOGLE])
        manifest["review"]["status"] = "approved_raw"
        with self.assertRaises(ManifestError):
            adapter.project_manifest(manifest)
        manifest = copy.deepcopy(self.manifests[GOOGLE])
        manifest["raw_artifact"] = {"byte_size": 1, "sha256": "a" * 64,
                                    "storage_reference": "external://test/fixture"}
        with self.assertRaises(ManifestError):
            adapter.project_manifest(manifest)

    def test_optional_schema_rejects_unpinned_payload(self) -> None:
        result = adapter.project_manifest(self.manifests[GOOGLE])
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            adapter.check_against_pinned_schema(result, b'{"$id":"https://docs.riskdatalibrary.org/en/1__0__0/rdls_schema.json"}')
        self.assertFalse(result["rdls_conformant"])
        self.assertEqual(result["rdls_schema_validation"], "not_run")


if __name__ == "__main__":
    unittest.main()
