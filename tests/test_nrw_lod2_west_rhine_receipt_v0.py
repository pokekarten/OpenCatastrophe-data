# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from research_runners import nrw_lod2_west_rhine_receipt_v0 as target


def fixture(x=6.96):
    return json.dumps({
        "type": "CityJSON", "version": "1.1",
        "metadata": {
            "referenceSystem": "http://www.opengis.net/def/crs/OGC/0/CRS84h",
            "geographicalExtent": [x, 50.937, 0, x + 0.00001, 50.93701, 1],
        },
        "transform": {
            "scale": [0.00001, 0.00001, 1],
            "translate": [x, 50.937, 0],
        },
        "vertices": [[0, 0, 0], [1, 0, 0], [1, 1, 1]],
        "CityObjects": {
            "synthetic-root": {
                "type": "Building",
                "attributes": {"function": "synthetic"},
                "geometry": [{"type": "MultiSurface", "boundaries": [[[0, 1, 2]]]}],
            },
        },
    }).encode()


def allow_fixture(raw):
    return patch.multiple(target, SIZE=len(raw), SHA256=hashlib.sha256(raw).hexdigest())


class WestRhineReceiptTests(unittest.TestCase):
    def test_synthetic_inside_window_returns_aggregates_only(self):
        raw = fixture()
        with allow_fixture(raw):
            receipt = target.replay(raw)
        self.assertEqual(receipt["buildings"], 1)
        self.assertTrue(receipt["all_roots_intersect_request_bbox"])
        for key in ("model_ready", "raw_geometry_emitted", "original_ids_or_addresses_emitted",
                    "direct_footprint_intersection_verified", "event_year_exposure_verified",
                    "live_http_verified"):
            self.assertFalse(receipt[key])
        self.assertNotIn("synthetic-root", json.dumps(receipt))

    def test_legacy_cologne_window_does_not_pass_west_rhine(self):
        raw = fixture(6.951)
        with allow_fixture(raw), self.assertRaisesRegex(target.SampleError, "outside"):
            target.replay(raw)

    def test_same_size_tampering_is_rejected_before_assess(self):
        raw = fixture()
        with allow_fixture(raw), patch.object(target, "assess") as assess:
            with self.assertRaisesRegex(target.SampleError, "SHA-256"):
                target.replay(b"x" + raw[1:])
            assess.assert_not_called()

    def test_cli_fails_closed_for_wrong_snapshot(self):
        with TemporaryDirectory() as work:
            path = Path(work) / "wrong.city.json"
            path.write_bytes(fixture())
            self.assertEqual(target.main([str(path)]), 1)


if __name__ == "__main__":
    unittest.main()
