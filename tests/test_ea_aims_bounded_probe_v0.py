# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import json
import unittest
from research_runners.ea_aims_bounded_probe_v0 import inspect_response, fetch, NoRedirect

class ProbeTests(unittest.TestCase):
    def test_valid(self):
        raw = json.dumps({"type":"FeatureCollection","features":[{"type":"Feature","properties":{"asset_id":"x"},"geometry":{"type":"LineString","coordinates":[[0,0],[1,1]]}}]}).encode()
        self.assertEqual(inspect_response(raw, "application/geo+json")["feature_count"], 1)
    def test_missing_coordinates_rejected(self):
        raw = json.dumps({"type":"FeatureCollection","features":[{"type":"Feature","properties":{},"geometry":{"type":"LineString"}}]}).encode()
        with self.assertRaisesRegex(ValueError, "geometry"): inspect_response(raw, "application/geo+json")
    def test_unsupported_geometry_rejected(self):
        raw = json.dumps({"type":"FeatureCollection","features":[{"type":"Feature","properties":{},"geometry":{"type":"GeometryCollection","coordinates":[[0,0]]}}]}).encode()
        with self.assertRaisesRegex(ValueError, "geometry"): inspect_response(raw, "application/geo+json")
    def test_malformed_nested_coordinates_rejected(self):
        for coords in ([["x", "y"]], [[float("nan"), 2]], [[True, 1]], [[]], [[1]]):
            with self.subTest(coords=coords):
                raw = json.dumps({"type":"FeatureCollection", "features":[{"type":"Feature", "properties":{}, "geometry":{"type":"LineString", "coordinates":coords}}]}).encode()
                with self.assertRaisesRegex(ValueError, "geometry|non-finite JSON constant"):
                    inspect_response(raw, "application/geo+json")
    def test_geometry_specific_nesting_rejected(self):
        bad = [
            ("Point", [[0, 0]]),
            ("LineString", [0, 0]),
            ("LineString", [[0, 0]]),
            ("Point", [0, 0, 1, 2]),
            ("LineString", [[0, 0], [1, 1, 2, 3]]),
            ("Polygon", [[[0, 0], [1, 0, 0, 0], [1, 1], [0, 0]]]),
            ("MultiLineString", [[0, 0], [1, 1]]),
            ("Polygon", [[[0, 0], [1, 0], [0, 1]]]),
            ("Polygon", [[[0, 0], [1, 0], [0, 1], [1, 1]]]),
            ("MultiPolygon", [[[0, 0], [1, 0], [0, 1], [0, 0]]]),
        ]
        for kind, coords in bad:
            with self.subTest(kind=kind, coords=coords):
                raw = json.dumps({"type": "FeatureCollection", "features": [
                    {"type": "Feature", "properties": {}, "geometry": {"type": kind, "coordinates": coords}}
                ]}).encode()
                with self.assertRaisesRegex(ValueError, "geometry"):
                    inspect_response(raw, "application/geo+json")

    def test_polygon_complexity_is_bounded_before_quadratic_work(self):
        from unittest.mock import patch
        from research_runners.ea_aims_bounded_probe_v0 import MAX_RING_VERTICES
        oversized = [[i, i % 2] for i in range(MAX_RING_VERTICES + 1)]
        oversized.append(oversized[0])
        def raw(rings):
            return json.dumps({"type": "FeatureCollection", "features": [
                {"type": "Feature", "properties": {}, "geometry":
                 {"type": "Polygon", "coordinates": [ring]}} for ring in rings]}).encode()
        with self.assertRaisesRegex(ValueError, "geometry"):
            inspect_response(raw([oversized]), "application/geo+json")
        square = [[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]]
        module = "research_runners.ea_aims_bounded_probe_v0"
        with patch(module + ".MAX_RESPONSE_EDGE_PAIRS", 6):
            result = inspect_response(raw([square]), "application/geo+json")
            self.assertEqual(result["polygon_ring_pair_budget_used"], 6)
            self.assertFalse(result["full_polygon_topology_verified"])
            with self.assertRaisesRegex(ValueError, "geometry"):
                inspect_response(raw([square, square]), "application/geo+json")

    def test_extreme_or_mixed_dimensional_polygon_rejected(self):
        for ring in (
            [[0, 0], [10**400, 0], [0, 1], [0, 0]],
            [[0, 0], [1e308, 0], [0, 1e308], [0, 0]],
            [[0, 0], [1, 0, 2], [0, 1], [0, 0]],
        ):
            with self.subTest(ring=ring):
                raw = json.dumps({"type": "FeatureCollection", "features": [
                    {"type": "Feature", "properties": {},
                     "geometry": {"type": "Polygon", "coordinates": [ring]}}]}).encode()
                with self.assertRaisesRegex(ValueError, "geometry"):
                    inspect_response(raw, "application/geo+json")

    def test_degenerate_polygon_rejected(self):
        for ring in (
            [[0, 0], [1, 1], [2, 2], [0, 0]],
            [[0, 0], [0, 0], [0, 0], [0, 0]],
        ):
            with self.subTest(ring=ring):
                raw = json.dumps({"type": "FeatureCollection", "features": [
                    {"type": "Feature", "properties": {}, "geometry": {"type": "Polygon", "coordinates": [ring]}}
                ]}).encode()
                with self.assertRaisesRegex(ValueError, "geometry"):
                    inspect_response(raw, "application/geo+json")

    def test_self_crossing_polygon_rejected(self):
        # Nonzero shoelace area alone does not establish a simple ring.
        ring = [[0, 0], [3, 3], [0, 4], [4, 0], [0, 0]]
        raw = json.dumps({"type": "FeatureCollection", "features": [
            {"type": "Feature", "properties": {}, "geometry": {"type": "Polygon", "coordinates": [ring]}}
        ]}).encode()
        with self.assertRaisesRegex(ValueError, "geometry"):
            inspect_response(raw, "application/geo+json")

    def test_large_offset_valid_polygon_accepted(self):
        # Origin-relative shoelace avoids false zero area from cancellation.
        x = 100_000_000
        ring = [[x, x], [x + 1, x], [x, x + 1], [x, x]]
        raw = json.dumps({"type": "FeatureCollection", "features": [
            {"type": "Feature", "properties": {}, "geometry": {"type": "Polygon", "coordinates": [ring]}}
        ]}).encode()
        self.assertTrue(inspect_response(raw, "application/geo+json")["geometry_qc_pass"])

    def test_valid_polygon_accepted(self):
        raw = json.dumps({"type": "FeatureCollection", "features": [
            {"type": "Feature", "properties": {}, "geometry": {"type": "Polygon", "coordinates": [
                [[0, 0], [1, 0], [1, 1], [0, 0]]
            ]}}
        ]}).encode()
        self.assertEqual(inspect_response(raw, "application/geo+json")["feature_count"], 1)

    def test_nonstandard_json_constants_rejected(self):
        for token in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(token=token):
                raw = ('{"type":"FeatureCollection","features":[],"bad":' + token + '}').encode()
                with self.assertRaisesRegex(ValueError, "non-finite JSON"):
                    inspect_response(raw, "application/geo+json")

    def test_duplicate_json_keys_rejected(self):
        raw = b'{"type":"FeatureCollection","features":[],"features":[{"type":"Feature","properties":{},"geometry":null}]}'
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            inspect_response(raw, "application/geo+json")

    def test_empty_and_null_only_are_not_original_geometry_samples(self):
        for features in ([], [{"type": "Feature", "properties": {}, "geometry": None}]):
            with self.subTest(features=features):
                raw = json.dumps({"type": "FeatureCollection", "features": features}).encode()
                with self.assertRaisesRegex(ValueError, "no nonempty original geometry sample"):
                    inspect_response(raw, "application/geo+json")

    def test_geometry_receipt_does_not_assert_crs_verified(self):
        raw = json.dumps({"type": "FeatureCollection", "features": [
            {"type": "Feature", "properties": {}, "geometry": {"type": "Point", "coordinates": [0, 0]}}
        ]}).encode()
        receipt = inspect_response(raw, "application/geo+json")
        self.assertEqual(receipt["non_null_geometry_count"], 1)
        self.assertTrue(receipt["nonempty_original_features"])
        self.assertTrue(receipt["geometry_qc_pass"])
        self.assertFalse(receipt["crs_verified"])
        self.assertIsNone(receipt["response_crs"])

    def test_html_rejected(self):
        with self.assertRaises(ValueError): inspect_response(b"<html/>", "text/html")
    def test_wrong_structure_rejected(self):
        with self.assertRaises(ValueError): inspect_response(b"{}", "application/json")
    def test_oversized_rejected(self):
        with self.assertRaises(ValueError): inspect_response(b" " * 2000001, "application/json")
    def test_wrong_host_rejected(self):
        with self.assertRaises(ValueError): fetch("https://evil.example/spatialdata/spatial-flood-defences-including-standardised-attributes/ogc/features/v1/collections/x/items?limit=10", "x")
    def test_noncanonical_authority_rejected(self):
        base = "https://environment.data.gov.uk/spatialdata/spatial-flood-defences-including-standardised-attributes/ogc/features/v1/collections/x/items?limit=10"
        for url in (
            base.replace("environment.data.gov.uk", "environment.data.gov.uk:444"),
            base.replace("environment.data.gov.uk", "user@environment.data.gov.uk"),
            base + "#ignored-fragment",
        ):
            with self.subTest(url=url), self.assertRaisesRegex(ValueError, "allowlisted"):
                fetch(url, "x")
    def test_redirect_rejected(self):
        from urllib.request import Request
        with self.assertRaisesRegex(ValueError, "redirect"):
            NoRedirect().redirect_request(Request("https://environment.data.gov.uk/"), None, 302, "Found", {}, "https://evil.example/steal")
    def test_unbounded_rejected(self):
        with self.assertRaises(ValueError): fetch("https://environment.data.gov.uk/spatialdata/spatial-flood-defences-including-standardised-attributes/ogc/features/v1/collections/x/items?limit=10000", "x")
if __name__ == "__main__": unittest.main()
