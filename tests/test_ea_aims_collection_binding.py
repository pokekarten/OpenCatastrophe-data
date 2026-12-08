# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline regression: never misattribute a sibling OGC collection."""
import importlib.util
from pathlib import Path
import unittest

PROBE = Path(__file__).resolve().parents[1] / "research_runners" / "ea_aims_bounded_probe_v0.py"
spec = importlib.util.spec_from_file_location("ea_aims_bounded_probe_v0", PROBE)
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)

class CollectionBindingTests(unittest.TestCase):
    def test_exact_collection(self):
        url = "https://" + probe.HOST + probe.PREFIX + "approved-id/items?limit=10"
        self.assertEqual(probe.validate_target(url, "approved-id"), "approved-id")

    def test_official_provider_uuid_route(self):
        collection_id = "Spatial_Flood_Defences_Including_Standardised_Attributes"
        url = "https://" + probe.HOST + probe.PROVIDER_PREFIX + collection_id + "/items?limit=10"
        self.assertEqual(probe.validate_target(url, collection_id), collection_id)
        for candidate in (url.replace("8e5be50f", "8e5be50e"),
                          url.replace("/geoservices/datasets/", "/geoservices/other/"),
                          url + "&offset=1", url.replace("https:", "http:")):
            with self.subTest(candidate=candidate), self.assertRaises(ValueError):
                probe.validate_target(candidate, collection_id)

    def test_sibling_and_encoded_id_rejected(self):
        for suffix in ("other/items", "approved-id%2Fother/items", "approved-id/extra/items", "/items"):
            with self.subTest(suffix=suffix), self.assertRaises(ValueError):
                probe.validate_target("https://" + probe.HOST + probe.PREFIX + suffix + "?limit=10", "approved-id")

    def test_invalid_ids_rejected(self):
        for collection_id in ("", "../other", "x%2Fy", "x/y", "x?z", "x#z"):
            with self.subTest(collection_id=collection_id), self.assertRaises(ValueError):
                probe.validate_target("https://" + probe.HOST + probe.PREFIX + collection_id + "/items?limit=10", collection_id)

    def test_query_and_host_rejected(self):
        url = "https://" + probe.HOST + probe.PREFIX + "approved-id/items"
        for candidate in (url + "?limit=100", url + "?limit=10&offset=0",
                          url.replace(probe.HOST, "example.org") + "?limit=10"):
            with self.subTest(url=candidate), self.assertRaises(ValueError):
                probe.validate_target(candidate, "approved-id")

if __name__ == "__main__":
    unittest.main()
