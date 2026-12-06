# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic schema, spatial scope and source-pinning tests."""
from copy import deepcopy
import unittest
from urllib.parse import parse_qs, urlsplit

from research_runners import usgs_helene_landslide_sample_v0 as sample


def fixture():
    return {
        "objectIdFieldName": "FID",
        "geometryType": "esriGeometryPoint",
        "spatialReference": {"wkid": 4326, "latestWkid": 4326},
        "fields": [{"name": n, "type": t} for n, t in sample.FIELDS.items()],
        "features": [
            {"attributes": {"FID": 1, "Source": "FO,UA", "Impact": "Road"},
             "geometry": {"x": -82.40, "y": 35.60}},
            {"attributes": {"FID": 3, "Source": "UA", "Impact": "UNCLEAR"},
             "geometry": {"x": -82.41, "y": 35.61}},
        ],
    }


class HeleneLandslideSampleTests(unittest.TestCase):
    def test_scoped_positive_occurrences_without_impact_inference(self):
        r = sample.summarize(fixture(), {"count": 2})
        self.assertEqual(r["unique_positions"], 2)
        self.assertEqual(r["source_tokens_as_published_nonexclusive"], {"FO": 1, "UA": 2})
        self.assertEqual(r["impact_labels_as_published"], {"Road": 1, "UNCLEAR": 1})
        for key in ("unmapped_is_non_occurrence", "economic_damage_measured",
                    "independent_holdout_verified", "model_input_approved"):
            self.assertIs(r[key], False)

    def test_bad_crs_transfer_flag_and_count_rejected(self):
        d = fixture()
        with self.assertRaisesRegex(ValueError, "count mismatch"):
            sample.summarize(d, {"count": 1})
        for update in ({"spatialReference": {"wkid": 3857}}, {"exceededTransferLimit": True}):
            with self.assertRaisesRegex(ValueError, "wrong-CRS"):
                sample.summarize({**d, **update}, {"count": 2})

    def test_rejects_duplicate_ids_and_outside_bbox(self):
        d = fixture()
        duplicate = deepcopy(d)
        duplicate["features"][1]["attributes"]["FID"] = 1
        with self.assertRaisesRegex(ValueError, "repeated"):
            sample.summarize(duplicate, {"count": 2})
        d["features"][1]["geometry"]["x"] = -82.55
        with self.assertRaisesRegex(ValueError, "out-of-scope"):
            sample.summarize(d, {"count": 2})

    def test_rejects_duplicate_positions_with_distinct_ids(self):
        d = fixture()
        d["features"][1]["geometry"] = deepcopy(d["features"][0]["geometry"])
        with self.assertRaisesRegex(ValueError, "repeated point position"):
            sample.summarize(d, {"count": 2})

    def test_identical_count_query_envelope_and_original_bytes_required(self):
        urls = {k: parse_qs(urlsplit(v).query) for k, v in sample.query_urls().items()}
        for k in ("geometry", "inSR", "geometryType", "where", "spatialRel"):
            self.assertEqual(urls["count"][k], urls["data"][k])
        self.assertEqual(urls["data"]["resultRecordCount"], ["200"])
        self.assertEqual(urls["data"]["outFields"], ["FID,Source,Impact"])
        with self.assertRaisesRegex(ValueError, "pinned USGS"):
            sample.replay(b"x" * sample.SIZE, b'{"count":50}')
