# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import json
import unittest
from unittest.mock import patch
from io import BytesIO
from research_runners.gfm_stac_collection_contract_20261206 import inspect, LAYERS, fetch, NoRedirect

def fixture():
    return {"id": "GFM", "type": "Collection", "stac_version": "1.0.0", "license": "other",
            "links": [{"rel": "license", "href": "https://global-flood.emergency.copernicus.eu/terms-of-service/"},
                      {"rel": "items", "href": "https://stac.eodc.eu/api/v1/collections/GFM/items"}],
            "item_assets": {k: {"type": "image/tiff; application=geotiff; profile=cloud-optimized"} for k in LAYERS}}

class Tests(unittest.TestCase):
    def test_valid(self):
        x = inspect(json.dumps(fixture()).encode())
        self.assertFalse(x["model_input_approved"])
        self.assertFalse(x["product_version_verified"])
        self.assertFalse(x["commercial_use_cleared"])
        self.assertFalse(x["redistribution_cleared"])
        self.assertEqual(len(x["layers"]), 4)
    def test_missing_mask(self):
        x = fixture()
        del x["item_assets"]["exclusion_mask"]
        with self.assertRaisesRegex(ValueError, "layers"):
            inspect(json.dumps(x).encode())
    def test_malformed_item_assets_fail_closed(self):
        for malformed in (None, [], "not-an-object"):
            x = fixture()
            x["item_assets"] = malformed
            with self.subTest(malformed=malformed), self.assertRaisesRegex(ValueError, "layers"):
                inspect(json.dumps(x).encode())
        for malformed in (None, [], "not-an-object"):
            x = fixture()
            x["item_assets"]["exclusion_mask"] = malformed
            with self.subTest(malformed=malformed), self.assertRaisesRegex(ValueError, "GeoTIFF"):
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
    def test_foreign_items_host(self):
        x = fixture()
        x["links"][1]["href"] = "https://evil.example/api/v1/collections/GFM/items"
        with self.assertRaisesRegex(ValueError, "items"):
            inspect(json.dumps(x).encode())
    def test_wrong_collection_items_path(self):
        x = fixture()
        x["links"][1]["href"] = "https://stac.eodc.eu/api/v1/collections/OTHER/items"
        with self.assertRaisesRegex(ValueError, "items"):
            inspect(json.dumps(x).encode())
    def test_items_path_prefix_confusion(self):
        x = fixture()
        x["links"][1]["href"] = "https://stac.eodc.eu/api/v1/collections/GFM/items-malicious"
        with self.assertRaisesRegex(ValueError, "items"):
            inspect(json.dumps(x).encode())
    def test_items_path_trailing_segment(self):
        x = fixture()
        x["links"][1]["href"] = "https://stac.eodc.eu/api/v1/collections/GFM/items/other"
        with self.assertRaisesRegex(ValueError, "items"):
            inspect(json.dumps(x).encode())
    def test_items_link_hidden_credentials_or_query(self):
        for suffix in ("?token=secret", "#other"):
            x = fixture()
            x["links"][1]["href"] += suffix
            with self.subTest(suffix=suffix), self.assertRaisesRegex(ValueError, "items"):
                inspect(json.dumps(x).encode())
        for href in (
            "https://user:pass@stac.eodc.eu/api/v1/collections/GFM/items",
            "https://stac.eodc.eu:444/api/v1/collections/GFM/items",
            "https://stac.eodc.eu:invalid/api/v1/collections/GFM/items",
        ):
            x = fixture()
            x["links"][1]["href"] = href
            with self.subTest(href=href), self.assertRaisesRegex(ValueError, "items"):
                inspect(json.dumps(x).encode())
    def test_redirected_metadata_rejected_before_body_read(self):
        class Response:
            status = 200
            headers = {"Content-Type": "application/json"}
            def __init__(self, url): self.url = url; self.read_called = False
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def geturl(self): return self.url
            def read(self, n): self.read_called = True; return b"{}"
        for url in ("https://evil.example/api/v1/collections/GFM",
                    "https://stac.eodc.eu/api/v1/collections/GFM?token=secret",
                    "http://stac.eodc.eu/api/v1/collections/GFM"):
            response = Response(url)
            with self.subTest(url=url), patch("research_runners.gfm_stac_collection_contract_20261206.build_opener") as opener:
                opener.return_value.open.return_value = response
                with self.assertRaisesRegex(ValueError, "redirected"):
                    fetch()
                self.assertFalse(response.read_called)
    def test_redirect_rejected_before_target_request(self):
        from urllib.request import Request
        from email.message import Message
        from io import BytesIO
        headers = Message()
        headers['Location'] = 'https://other.example/collect'
        with self.assertRaisesRegex(ValueError, 'redirects are not allowed'):
            NoRedirect().redirect_request(Request('https://stac.eodc.eu/api/v1/collections/GFM'),
                                          BytesIO(b''), 302, 'Found', headers,
                                          'https://other.example/collect')

    def test_wrong_media(self):
        x = fixture()
        x["item_assets"]["advisory_flags"]["type"] = "application/json"
        with self.assertRaisesRegex(ValueError, "GeoTIFF"):
            inspect(json.dumps(x).encode())

    def test_false_geotiff_substring_rejected(self):
        x = fixture()
        x["item_assets"]["advisory_flags"]["type"] = "application/json; comment=geotiff"
        with self.assertRaisesRegex(ValueError, "GeoTIFF"):
            inspect(json.dumps(x).encode())

    def test_conflicting_geotiff_application_parameter_rejected(self):
        for media in (
            "image/tiff; application=geotiff; application=not-geotiff",
            "image/tiff; application=not-geotiff; application=geotiff",
        ):
            x = fixture()
            x["item_assets"]["advisory_flags"]["type"] = media
            with self.subTest(media=media), self.assertRaisesRegex(ValueError, "GeoTIFF"):
                inspect(json.dumps(x).encode())

    def test_missing_collection_license_rejected(self):
        x = fixture()
        del x["license"]
        with self.assertRaisesRegex(ValueError, "collection license"):
            inspect(json.dumps(x).encode())

    def test_foreign_license_host_rejected(self):
        x = fixture()
        x["links"][0]["href"] = "https://attacker.example/fake-license"
        with self.assertRaisesRegex(ValueError, "license link"):
            inspect(json.dumps(x).encode())

    def test_official_license_wrong_path_rejected(self):
        x = fixture()
        x["links"][0]["href"] = "https://global-flood.emergency.copernicus.eu/terms-of-service/extra"
        with self.assertRaisesRegex(ValueError, "license link"):
            inspect(json.dumps(x).encode())

    def test_malformed_license_url_rejected(self):
        for href in ("https://", "https://user:pass@example.org/terms",
                     "https://global-flood.emergency.copernicus.eu/terms-of-service/#fragment", "http://example.org/terms"):
            x = fixture()
            x["links"][0]["href"] = href
            with self.subTest(href=href), self.assertRaisesRegex(ValueError, "license link"):
                inspect(json.dumps(x).encode())

    def test_malformed_collection_and_links_fail_closed(self):
        for payload in (None, [], 42, "not a collection"):
            with self.subTest(payload=payload), self.assertRaisesRegex(ValueError, "must be an object"):
                inspect(json.dumps(payload).encode())
        for links in (None, 42, "invalid", {}, [None], ["invalid"], [42]):
            x = fixture()
            x["links"] = links
            with self.subTest(links=links), self.assertRaisesRegex(ValueError, "list of objects"):
                inspect(json.dumps(x).encode())

if __name__ == "__main__":
    unittest.main()
