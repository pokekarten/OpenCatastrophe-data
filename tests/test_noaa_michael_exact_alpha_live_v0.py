# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Fully offline synthetic tests for NOAA TIFF per-block alpha, ranges, IFD."""

from __future__ import annotations

import io
import hashlib
import json
from unittest.mock import patch
import unittest
import urllib.error
import zlib

from research_runners.noaa_michael_stac_preflight_v0 import STACPreflightError

from research_runners.noaa_michael_exact_alpha_live_v0 import (
    SourceAlphaProbeError, TIFF_URL, fetch_range, measure_alpha,
    stac_failure_fingerprint, stac_failure_code, normalize_pinned_stac_alias, SOURCE_ID,
)

W = 512
H = 512
SIZE = W * H * 4


def predicted_rgba(alpha_fn):
    """Build synthetic 8-bit RGBA and apply TIFF horizontal Predictor=2."""
    data = bytearray(SIZE)
    for y in range(H):
        for x in range(W):
            at = (y * W + x) * 4
            data[at] = x % 251
            data[at + 1] = y % 243
            data[at + 2] = (x + y) % 239
            data[at + 3] = alpha_fn(x, y)
    for y in range(H):
        for x in range(W - 1, 0, -1):
            at = (y * W + x) * 4
            for band in range(4):
                data[at + band] = (data[at + band] - data[at - 4 + band]) & 255
    return zlib.compress(data)


class FakeResponse(io.BytesIO):
    def __init__(self, source: bytes, *, start: int, total: int = 100_000,
                 status: int = 206, target_url: str = TIFF_URL,
                 etag: str = '"source-test-v1"', content_range: str | None = None):
        super().__init__(source)
        self.status = status
        self.target_url = target_url
        self.headers = {
            "ETag": etag,
            "Content-Range": content_range or
            f"bytes {start}-{start + len(source) - 1}/{total}",
        }

    def getcode(self):
        return self.status

    def geturl(self):
        return self.target_url


class NOAAOriginalAlphaLiveOfflineTests(unittest.TestCase):
    def test_rejected_stac_fingerprint_is_bounded_and_redacted(self):
        raw = b'{"type":"FeatureCollection","stac_version":"1.1.0"}'
        report = stac_failure_fingerprint(raw, {
            "type": "FeatureCollection", "stac_version": "1.1.0",
            "id": "PRIVATE-ID", "href": "https://private.invalid/secret",
        })
        self.assertEqual(report["stac_response_sha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual(report["stac_response_bytes"], len(raw))
        self.assertEqual(report["json_top_level_type"], "dict")
        self.assertEqual(report["type"], "FeatureCollection")
        self.assertEqual(report["stac_version"], "1.1.0")
        self.assertNotIn("PRIVATE-ID", repr(report))
        self.assertNotIn("private.invalid", repr(report))
        self.assertFalse(report["source_admitted"])

    def test_stac_asset_shape_diagnostic_never_exposes_provider_keys(self):
        expected = "20181011aC0853300w302100n"
        secret = "PRIVATE-asset-key-and-URL"
        cases = (
            ({}, "missing", "0", False, False),
            ({"id": expected, "assets": {}}, "dict", "0", False, True),
            ({"id": expected, "assets": {secret: {"href": secret}}}, "dict", "1", False, True),
            ({"id": expected, "assets": {expected: {"href": secret}}}, "dict", "1", True, True),
            ({"id": secret, "assets": [secret]}, "list", "0", False, False),
            ({"id": expected, "assets": {str(i): {} for i in range(11)}},
             "dict", "11+", False, True),
        )
        for obj, kind, bucket, present, id_match in cases:
            with self.subTest(kind=kind, bucket=bucket, present=present):
                report = stac_failure_fingerprint(b"{}", obj)
                self.assertEqual(report["asset_container_type"], kind)
                self.assertEqual(report["asset_count_bucket"], bucket)
                self.assertEqual(report["expected_asset_key_present"], present)
                self.assertEqual(report["item_id_matches_expected_tile"], id_match)
                self.assertNotIn(secret, repr(report))
                self.assertFalse(report["source_admitted"])

    def test_single_asset_exact_tiff_href_diagnostic_is_redacted(self):
        expected = "20181011aC0853300w302100n"
        secret = "https://private.invalid/secret?token=redacted"
        cases = (
            ({}, False),
            ({"x": {"href": TIFF_URL}}, True),
            ({"x": {"href": secret}}, False),
            ({"x": {"href": TIFF_URL + "?token=bad"}}, False),
            ({"x": {"href": TIFF_URL}, "y": {"href": TIFF_URL}}, False),
            ({"x": secret}, False),
            ({expected: {"href": TIFF_URL}}, True),
        )
        for assets, match in cases:
            with self.subTest(asset_count=len(assets), match=match):
                report = stac_failure_fingerprint(b"{}", {"assets": assets})
                self.assertIs(report["sole_asset_href_matches_expected_tiff"], match)
                self.assertNotIn(secret, repr(report))
                self.assertNotIn("token=bad", repr(report))
                self.assertFalse(report["source_admitted"])

    def test_alias_normalization_requires_exact_bytes_and_single_expected_href(self):
        module = "research_runners.noaa_michael_exact_alpha_live_v0"
        item = {"id": SOURCE_ID, "stac_version": "1.1.0",
                "assets": {"alternate": {"href": TIFF_URL}}}
        raw = json.dumps(item).encode()
        self.assertEqual(normalize_pinned_stac_alias(raw), (item, False))
        with patch(module + ".PINNED_ALIAS_STAC_SIZE", len(raw)), patch(
                module + ".PINNED_ALIAS_STAC_SHA256", hashlib.sha256(raw).hexdigest()):
            normalized, applied = normalize_pinned_stac_alias(raw)
            self.assertTrue(applied)
            self.assertEqual(normalized["assets"], {SOURCE_ID: {"href": TIFF_URL}})
            self.assertFalse(normalize_pinned_stac_alias(raw + b" ")[1])
        for bad in (
            {**item, "id": "other"},
            {**item, "stac_version": "1.0.0"},
            {**item, "assets": {"x": {"href": TIFF_URL + "?bad=1"}}},
            {**item, "assets": {"x": {"href": TIFF_URL}, "y": {}}},
        ):
            data = json.dumps(bad).encode()
            with self.subTest(case=bad), patch(module + ".PINNED_ALIAS_STAC_SIZE", len(data)), patch(
                    module + ".PINNED_ALIAS_STAC_SHA256", hashlib.sha256(data).hexdigest()):
                self.assertEqual(normalize_pinned_stac_alias(data), (bad, False))

    def test_pinned_alias_media_type_normalization_preserves_projection_gate(self):
        module = "research_runners.noaa_michael_exact_alpha_live_v0"
        for media, epsg, expected in (
            ("image/tiff; application=geotiff", 4326, "image/tiff"),
            ("image/png; application=geotiff", 4326, "image/png; application=geotiff"),
            ("image/tiff; application=geotiff", 32616, "image/tiff; application=geotiff"),
            ("image/tiff; application=geotiff", "4326", "image/tiff; application=geotiff"),
        ):
            item = {"id": SOURCE_ID, "stac_version": "1.1.0", "assets": {
                "alternate": {"href": TIFF_URL, "type": media, "proj:epsg": epsg}}}
            raw = json.dumps(item).encode()
            with self.subTest(media=media, epsg=epsg), patch(
                    module + ".PINNED_ALIAS_STAC_SIZE", len(raw)), patch(
                    module + ".PINNED_ALIAS_STAC_SHA256", hashlib.sha256(raw).hexdigest()):
                normalized, applied = normalize_pinned_stac_alias(raw)
                self.assertTrue(applied)
                self.assertEqual(normalized["assets"][SOURCE_ID]["type"], expected)
                self.assertEqual(normalized["assets"][SOURCE_ID]["proj:epsg"], epsg)
                self.assertEqual(json.loads(raw), item)

    def test_pinned_transform_alternate_requires_full_stac_validation(self):
        from tests.test_noaa_michael_stac_preflight_v0 import fixture
        from research_runners.noaa_michael_stac_preflight_v0 import preflight
        module = "research_runners.noaa_michael_exact_alpha_live_v0"
        item = fixture()
        asset = item["assets"].pop(item["id"])
        item["id"] = SOURCE_ID
        item["stac_version"] = "1.1.0"
        item["links"][0]["href"] = TIFF_URL.replace(SOURCE_ID + ".tif", "stac/" + SOURCE_ID + ".json")
        asset["href"] = TIFF_URL
        canonical = asset["proj:transform"]
        c, a, b, f, d, e = canonical
        asset["proj:transform"] = [a, b, c, d, e, f]
        item["assets"] = {"alternate": asset}
        raw = json.dumps(item).encode()
        with patch(module + ".PINNED_ALIAS_STAC_SIZE", len(raw)), patch(
                module + ".PINNED_ALIAS_STAC_SHA256", hashlib.sha256(raw).hexdigest()):
            normalized, _ = normalize_pinned_stac_alias(raw)
            self.assertEqual(normalized["assets"][SOURCE_ID]["proj:transform"], canonical)
            self.assertTrue(preflight(normalized)["source_item_metadata_valid"])
        asset["proj:transform"][2] += 1
        raw = json.dumps(item).encode()
        with patch(module + ".PINNED_ALIAS_STAC_SIZE", len(raw)), patch(
                module + ".PINNED_ALIAS_STAC_SHA256", hashlib.sha256(raw).hexdigest()):
            normalized, _ = normalize_pinned_stac_alias(raw)
            with self.assertRaises(STACPreflightError):
                preflight(normalized)

    def test_extended_prefix_is_explicit_and_preserves_full_metadata_gate(self):
        from tests.test_noaa_michael_tiff_header_v0 import synthetic_tiff, item, modify_tag
        from research_runners.noaa_michael_tiff_header_v0 import preflight, TIFFHeaderError
        import struct
        original = synthetic_tiff()
        n = struct.unpack_from("<H", original, 8)[0]
        start = next(struct.unpack_from("<I", original, 18 + 12*i)[0]
                     for i in range(n) if struct.unpack_from("<H", original, 10 + 12*i)[0] == 325)
        # Reposition the 1444-byte tile-length array to its observed offset.
        extended = bytearray(original + bytes(4762 - len(original)))
        extended[3318:4762] = original[start:start+1444]
        extended = modify_tag(bytes(extended), 325, new_offset=3318)
        with self.assertRaises(TIFFHeaderError):
            preflight(extended, item())
        result = preflight(extended, item(), allow_live_prefix=True)
        self.assertEqual(result["range_bytes_read"], 4762)
        self.assertFalse(result["original_full_file_hash_verified"])
        self.assertFalse(result["model_input_admitted"])
        with self.assertRaises(TIFFHeaderError):
            preflight(extended[:-1], item(), allow_live_prefix=True)

    def test_nested_declared_self_link_requires_explicit_pinned_context(self):
        from tests.test_noaa_michael_stac_preflight_v0 import fixture
        from research_runners.noaa_michael_stac_preflight_v0 import preflight
        item = fixture()
        asset = item["assets"].pop(item["id"])
        item["id"] = SOURCE_ID
        item["stac_version"] = "1.1.0"
        asset["href"] = TIFF_URL
        item["assets"] = {SOURCE_ID: asset}
        nested = TIFF_URL.replace(SOURCE_ID + ".tif", "stac/" + SOURCE_ID + "/" + SOURCE_ID + ".json")
        item["links"] = [{"rel": "self", "href": nested}]
        with self.assertRaisesRegex(STACPreflightError, "self-link missing"):
            preflight(item)
        self.assertTrue(preflight(item, allow_pinned_nested_self=True)["source_item_metadata_valid"])
        self.assertEqual(item["links"][0]["href"], nested)
        for bad in (nested + "?x=1", nested.replace("https://", "http://"),
                    nested.replace(SOURCE_ID + ".json", "other.json")):
            item["links"][0]["href"] = bad
            with self.assertRaisesRegex(STACPreflightError, "self-link missing"):
                preflight(item, allow_pinned_nested_self=True)

    def test_matrix_order_correction_does_not_hide_later_strict_rejection(self):
        from tests.test_noaa_michael_stac_preflight_v0 import fixture
        from research_runners.noaa_michael_stac_preflight_v0 import preflight
        module = "research_runners.noaa_michael_exact_alpha_live_v0"
        item = fixture()
        asset = item["assets"].pop(item["id"])
        item["id"] = SOURCE_ID
        item["stac_version"] = "1.1.0"
        asset["href"] = TIFF_URL
        canonical = asset["proj:transform"]
        c, a, b, f, d, e = canonical
        asset["proj:transform"] = [a, b, c, d, e, f]
        item["assets"] = {"alternate": asset}
        item["links"] = []  # Independent downstream failure, not affine drift.
        raw = json.dumps(item).encode()
        with patch(module + ".PINNED_ALIAS_STAC_SIZE", len(raw)), patch(
                module + ".PINNED_ALIAS_STAC_SHA256", hashlib.sha256(raw).hexdigest()):
            normalized, _ = normalize_pinned_stac_alias(raw)
            self.assertEqual(normalized["assets"][SOURCE_ID]["proj:transform"], canonical)
            with self.assertRaisesRegex(STACPreflightError, "self-link missing"):
                preflight(normalized)

    def test_affine_diagnostic_distinguishes_orientation_from_bbox(self):
        from tests.test_noaa_michael_stac_preflight_v0 import fixture
        from research_runners.noaa_michael_exact_alpha_live_v0 import transform_diagnostic
        item = fixture()
        asset = item["assets"][item["id"]]
        good = transform_diagnostic(asset, item["bbox"])
        self.assertTrue(good["gdal_orientation_matches"])
        self.assertTrue(good["gdal_bbox_matches"])
        x, dx, rx, y, ry, dy = asset["proj:transform"]
        asset["proj:transform"] = [dx, rx, x, ry, dy, y]
        alternate = transform_diagnostic(asset, item["bbox"])
        self.assertTrue(alternate["matrix_orientation_matches"])
        self.assertTrue(alternate["matrix_bbox_matches"])
        self.assertFalse(alternate["gdal_orientation_matches"])
        asset["proj:transform"][2] += 1
        shifted = transform_diagnostic(asset, item["bbox"])
        self.assertTrue(shifted["matrix_orientation_matches"])
        self.assertFalse(shifted["matrix_bbox_matches"])
        asset["proj:transform"] = ["untrusted"] * 6
        invalid = transform_diagnostic(asset, item["bbox"])
        self.assertFalse(invalid["transform_six_finite_numbers"])
        self.assertTrue(all(type(v) is bool for v in invalid.values()))

    def test_projection_diagnostic_is_boolean_only(self):
        item = {"assets": {"alternate": {"href": TIFF_URL,
                "type": "image/tiff; application=geotiff",
                "proj:code": "EPSG:4326"}}}
        report = stac_failure_fingerprint(b"{}", item)
        self.assertTrue(report["sole_asset_media_type_tiff_with_parameters"])
        self.assertFalse(report["sole_asset_media_type_exact_tiff"])
        self.assertTrue(report["sole_asset_proj_code_epsg_4326"])
        self.assertFalse(report["sole_asset_proj_epsg_present"])
        self.assertFalse(report["sole_asset_epsg_integer_4326"])
        self.assertFalse(report["sole_asset_epsg_string_4326"])
        item["assets"]["alternate"]["proj:code"] = "PRIVATE-UNKNOWN"
        report = stac_failure_fingerprint(b"{}", item)
        self.assertFalse(report["sole_asset_proj_code_epsg_4326"])
        self.assertNotIn("PRIVATE-UNKNOWN", repr(report))
        self.assertFalse(report["source_admitted"])

    def test_stac_fingerprint_rejects_unknown_tokens_and_oversize(self):
        report = stac_failure_fingerprint(b"{}", {
            "type": "Feature\\nSECRET", "stac_version": "unknown-secret",
        })
        self.assertEqual(report["type"], "<unrecognized>")
        self.assertEqual(report["stac_version"], "<unrecognized>")
        self.assertEqual(stac_failure_fingerprint(b"[]", [])["json_top_level_type"], "list")
        with self.assertRaises(SourceAlphaProbeError):
            stac_failure_fingerprint(b"x" * 200_001, {})

    def test_stac_rejection_codes_are_allowlisted_and_redacted(self):
        self.assertEqual(stac_failure_code(STACPreflightError(
            "official STAC item self-link missing")), "self_link")
        self.assertEqual(stac_failure_code(STACPreflightError(
            "reviewed STAC item license value changed: verify provider")),
            "license_identifier")
        self.assertEqual(stac_failure_code(STACPreflightError(
            "properties.datetime must be UTC, not a local/naive time")),
            "temporal_format")
        secret = "PRIVATE-URL=https://private.invalid/token"
        self.assertEqual(stac_failure_code(STACPreflightError(secret)),
                         "unclassified_validation_failure")
        self.assertNotIn(secret, stac_failure_code(STACPreflightError(secret)))

    def test_all_zero_decoded_alpha_is_not_by_itself_image_admission(self):
        report = measure_alpha(zlib.compress(bytes(SIZE)))
        self.assertEqual(report["valid_pixels"], W * H)
        self.assertEqual(report["alpha_zero_pixels"], W * H)
        self.assertEqual(report["alpha_nonzero_pixels"], 0)
        self.assertIsNone(report["nonzero_alpha_pixel_extent_xy_in_block"])
        self.assertFalse(report["fema_point_on_visible_pixel_proven"])

    def test_predictor_two_restores_per_sample_alpha_row_boundaries(self):
        encoded = predicted_rgba(lambda x, y: 255 if x < 70 and y < 80 else 0)
        report = measure_alpha(encoded)
        self.assertEqual(report["alpha_nonzero_pixels"], 70 * 80)
        self.assertEqual(report["alpha_opaque_pixels"], 70 * 80)
        self.assertEqual(report["alpha_zero_pixels"], W * H - 70 * 80)
        self.assertEqual(report["nonzero_alpha_pixel_extent_xy_in_block"],
                         [0, 0, 69, 79])
        for key in ("full_image_alpha_mask_verified",
                    "fema_point_on_visible_pixel_proven", "model_input_admitted"):
            self.assertFalse(report[key])

    def test_partial_bottom_raster_tile_excludes_out_of_bounds_rows(self):
        # TIFF compressed edge blocks always decode 512 x 512, but the
        # source's final pixel-row has only 124 in-image rows.
        encoded = predicted_rgba(lambda x, y: 255 if y >= 124 else 0)
        report = measure_alpha(encoded, valid_width=512, valid_height=124)
        self.assertEqual(report["valid_pixels"], 512 * 124)
        self.assertEqual(report["alpha_nonzero_pixels"], 0)
        self.assertEqual(report["alpha_zero_pixels"], 512 * 124)

    def test_source_deflate_and_adler32_corruption_fail_closed(self):
        valid = zlib.compress(bytes(SIZE))
        for bad in (valid[:-1], valid + b"trailing", b"bad", valid[:-4] + b"\x00"*4):
            with self.subTest(length=len(bad)):
                with self.assertRaises(SourceAlphaProbeError):
                    measure_alpha(bad)
        too_many = zlib.compress(bytes(SIZE + 1))
        with self.assertRaisesRegex(SourceAlphaProbeError, "truncated, oversize"):
            measure_alpha(too_many)
        for invalid in (None, 0, -1, 512.0, True, 513):
            with self.subTest(invalid=repr(invalid)):
                with self.assertRaises(SourceAlphaProbeError):
                    measure_alpha(valid, valid_height=invalid)

    def test_exact_http206_byte_ranges_and_etag_are_mandatory(self):
        source = b"\x00\x01\x02\x03"
        calls = []
        def opener(req, *, timeout):
            calls.append(req)
            return FakeResponse(source, start=40)
        b, etag, total = fetch_range(40, 4, opener=opener)
        self.assertEqual(b, source)
        self.assertEqual(etag, '"source-test-v1"')
        self.assertEqual(total, 100_000)
        self.assertEqual(calls[0].headers["Range"], "bytes=40-43")
        self.assertEqual(calls[0].headers["Accept-encoding"], "identity")
        self.assertEqual(calls[0].full_url, TIFF_URL)

    def test_range_rejects_wrong_source_status_size_and_etag(self):
        source = b"\x00\x01\x02\x03"
        for kwargs in (
            {"status": 200},
            {"target_url": "https://other.invalid/tiff"},
            {"content_range": "bytes 39-42/100000"},
            {"content_range": "bytes 40-43/40"},
            {"etag": '"changed"'},
        ):
            with self.subTest(kwargs=kwargs):
                def opener(req, *, timeout):
                    return FakeResponse(source, start=40, **kwargs)
                with self.assertRaises(SourceAlphaProbeError):
                    fetch_range(40, 4, if_match='"source-test-v1"', opener=opener)

    def test_range_invalid_scope_and_response_bytes_fail(self):
        for start, size in ((-1, 3), (0, 0), (0, 1_048_577), (1_000_000_000, 1)):
            with self.subTest(start=start, size=size):
                with self.assertRaises(SourceAlphaProbeError):
                    fetch_range(start, size, opener=lambda **k: None)
        def opener(req, *, timeout):
            return FakeResponse(b"tiny", start=0, content_range="bytes 0-9/100000")
        with self.assertRaisesRegex(SourceAlphaProbeError, "byte size mismatch"):
            fetch_range(0, 10, opener=opener)


if __name__ == "__main__":
    unittest.main()
