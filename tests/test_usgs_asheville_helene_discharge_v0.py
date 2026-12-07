# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

import copy
import json
import unittest
from unittest.mock import patch

from research_runners import usgs_asheville_helene_discharge_v0 as b


def fixture():
    common = {"monitoring_location_id": b.SITE, "parameter_code": "00060", "unit_of_measure": "ft^3/s"}

    def feature(**p):
        return {"type": "Feature", "properties": {**common, **p}}

    def page(records):
        return {"type": "FeatureCollection", "numberReturned": len(records), "features": records, "links": []}

    records = [
        feature(time_series_id=b.CONTINUOUS_SERIES, qualifier=None, statistic_id="00011",
                approval_status="Approved", time=t.isoformat(), value=str(100 + i))
        for i, t in enumerate(b.GRID)
    ]
    peak = copy.deepcopy(records[0])
    peak["properties"].update(time=b.PEAK_TIME.isoformat(), value=str(b.PEAK_CFS))
    return page(records + [peak]), page([
        feature(time_series_id=b.ANNUAL_PEAK_SERIES, water_year=2024, qualifier=["EVENT"],
                time="2024-09-27", time_of_day="21:38:00+00:00", value=str(b.PEAK_CFS))
    ])


def encode(x):
    return json.dumps(x).encode()


class BenchmarkTests(unittest.TestCase):
    def test_regular_grid_keeps_off_grid_peak_separate(self):
        c, p = fixture()
        h = b.canonical_digest(b.parse(encode(c), encode(p)))
        with patch.object(b, "DATA_SHA", h):
            a = b.benchmark(encode(c), encode(p), True)
            self.assertEqual(len(a["regular_series"]), 33)
            self.assertNotIn(b.PEAK_TIME.isoformat(), [t for t, _ in a["regular_series"]])
            self.assertEqual(a["off_grid_annual_peak"]["time"], b.PEAK_TIME.isoformat())
            self.assertEqual(a["off_grid_annual_peak"]["discharge_m3_s"], 3199.803664896)
            self.assertFalse(a["model_admission"])
            c["timeStamp"] = "changed"
            c["features"].reverse()
            w = b.benchmark(encode(c), encode(p), True)
            self.assertEqual(w["regular_series"], a["regular_series"])
            self.assertNotEqual(w["original_response_sha256"], a["original_response_sha256"])

    def test_continuous_quality_time_units_rejected(self):
        for delta in ({"approval_status": "Provisional"}, {"qualifier": ["X"]}, {"statistic_id": "00003"},
                      {"unit_of_measure": "m3/s"}, {"time": b.GRID[1].isoformat()},
                      {"time": b.GRID[0].replace(tzinfo=None).isoformat()}, {"value": "NaN"}):
            c, p = fixture()
            c["features"][0]["properties"].update(delta)
            with self.subTest(delta=delta), self.assertRaises(ValueError):
                b.parse(encode(c), encode(p))

    def test_pagination_and_annual_peak_conflict_rejected(self):
        c, p = fixture()
        c["links"] = [{"rel": "next"}]
        with self.assertRaisesRegex(ValueError, "collection"):
            b.parse(encode(c), encode(p))
        c, p = fixture()
        p["features"][0]["properties"]["value"] = "113001"
        with self.assertRaisesRegex(ValueError, "annual peak"):
            b.parse(encode(c), encode(p))

    def test_response_revision_rejected_separately_from_envelope_drift(self):
        c, p = fixture()
        old = b.canonical_digest(b.parse(encode(c), encode(p)))
        c["features"][0]["properties"]["value"] = "250"
        with patch.object(b, "DATA_SHA", old), self.assertRaisesRegex(ValueError, "revision"):
            b.benchmark(encode(c), encode(p))

    def test_duplicate_json_keys_and_oversize_reject(self):
        c, p = fixture()
        with self.assertRaisesRegex(ValueError, "duplicate JSON"):
            b.parse(b'{"type":1,"type":2}', encode(p))
        with self.assertRaisesRegex(ValueError, "response size"):
            b.parse(b" " * (b.CONTINUOUS_CAP + 1), encode(p))
