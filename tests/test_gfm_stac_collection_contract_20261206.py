# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import json
import unittest
from research_runners.gfm_stac_collection_contract_20261206 import inspect, LAYERS

def fixture():
    return {"id": "GFM", "type": "Collection", "stac_version": "1.0.0", "license": "other",
            "links": [{"rel": "license", "href": "https://example.org/terms"},
                      {"rel": "items", "href": "https://example.org/items"}],
            "item_assets": {k: {"type": "image/tiff; application=geotiff; profile=cloud-optimized"} for k in LAYERS}}

class Tests(unittest.TestCase):
    def test_valid(self):
        x = inspect(json.dumps(fixture()).encode())
        self.assertFalse(x["model_input_approved"])
        self.assertEqual(len(x["layers"]), 4)
    def test_missing_mask(self):
        x = fixture()
        del x["item_assets"]["exclusion_mask"]
        with self.assertRaisesRegex(ValueError, "layers"):
            inspect(json.dumps(x).encode())
    def test_wrong_version(self):
        x = fixture()
        x["stac_version"] = "0.9.0"
        with self.assertRaisesRegex(ValueError, "identity"):
            inspect(json.dumps(x).encode())
    def test_missing_terms(self):
        x = fixture()
        x["links"] = x["links"][1:]
        with self.assertRaisesRegex(ValueError, "license"):
            inspect(json.dumps(x).encode())
    def test_wrong_media(self):
        x = fixture()
        x["item_assets"]["advisory_flags"]["type"] = "application/json"
        with self.assertRaisesRegex(ValueError, "GeoTIFF"):
            inspect(json.dumps(x).encode())

if __name__ == "__main__":
    unittest.main()
