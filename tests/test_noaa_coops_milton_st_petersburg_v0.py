# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
from copy import deepcopy
import json
import tempfile
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
import unittest

from research_runners import noaa_coops_milton_st_petersburg_v0 as m


class MiltonStPetersburgTests(unittest.TestCase):
    def setUp(self):
        self.o = m.pinned_json(m.FIXTURES/"water_level.json.b64", "water_level")
        self.p = m.pinned_json(m.FIXTURES/"predictions.json.b64", "predictions")

    def test_real_exact_pairs_signed_negative_and_inferred_role(self):
        a = m.replay()
        self.assertEqual(a, m.compare(self.o, self.p))
        self.assertEqual((a["expected_pairs"], a["missing_pairs"]), (720, 0))
        all_data, clean = a["all_verified_including_inferred"], a["unflagged_verified_only"]
        self.assertEqual((all_data["count"], clean["count"]), (720, 719))
        self.assertEqual((all_data["negative_water_level_count"], all_data["negative_residual_count"]), (14, 292))
        self.assertEqual((clean["negative_water_level_count"], clean["negative_residual_count"]), (14, 291))
        self.assertEqual(clean["min_residual"], {
            "utc":"2024-10-10 02:24","water_level_m_mllw":"-0.134",
            "prediction_m_mllw":"0.516","observed_minus_prediction_m":"-0.650",
            "quality":"verified_unflagged"})
        self.assertEqual(clean["max_residual"]["utc"], "2024-10-09 22:06")
        self.assertEqual(clean["max_residual"]["observed_minus_prediction_m"], "0.326")
        self.assertEqual(clean["max_water_level"]["utc"], "2024-10-09 08:42")
        self.assertEqual(clean["max_water_level"]["water_level_m_mllw"], "1.018")
        self.assertEqual(len(a["inferred_rows"]),1)
        self.assertEqual(a["inferred_rows"][0]["utc"],"2024-10-10 13:30")
        self.assertEqual(a["inferred_rows"][0]["quality"],"verified_inferred")
        for k in ("as_known_at_event", "prediction_issue_vintage", "station_water_depth_above_ground",
                  "local_flood_extent", "insured_loss", "calibrated_event_probability"):
            self.assertIsNone(a[k])

    def test_quality_flagged_inferred_extreme_not_unflagged(self):
        a=deepcopy(self.o)
        i=next(x for x in a["data"] if x["f"]=="1,0,0,0")
        i["v"]="-5.000"
        out=m.compare(a,self.p)
        self.assertEqual(out["all_verified_including_inferred"]["min_water_level"]["quality"],"verified_inferred")
        self.assertEqual(out["unflagged_verified_only"]["min_water_level"]["water_level_m_mllw"],"-0.134")

    def test_missing_unknown_and_foreign_rows_fail(self):
        changes=[
            lambda o,p:o["metadata"].update(id="foreign"),
            lambda o,p:o["data"][0].update(q="p"),
            lambda o,p:o["data"][0].update(f="0,1,0,0"),
            lambda o,p:o["data"][0].update(f="1,0,1,0"),
            lambda o,p:o["data"][0].update(v=None),
            lambda o,p:o["data"][0].update(v=""),
            lambda o,p:o["data"][0].update(v="NaN"),
            lambda o,p:o["data"][0].update(s="-0.001"),
            lambda o,p:o["data"].pop(),
            lambda o,p:p["predictions"].pop(),
            lambda o,p:p["predictions"].append(p["predictions"][0]),
            lambda o,p:o["data"][0].update(t="2024-10-09 00:01"),
            lambda o,p:p["predictions"][0].update(v=0.0),
        ]
        for f in changes:
            o,p=deepcopy(self.o),deepcopy(self.p);f(o,p)
            with self.subTest(f=f),self.assertRaises(ValueError):
                m.compare(o,p)

    def test_signed_zero_distinct_from_missing_on_semantic_control(self):
        o,p=deepcopy(self.o),deepcopy(self.p)
        o["data"][0]["v"]="0.000";p["predictions"][0]["v"]="0.000"
        a=m.compare(o,p)
        self.assertEqual(a["expected_pairs"],720)
        self.assertEqual(a["missing_pairs"],0)
        o["data"][0]["v"]=None
        with self.assertRaises(ValueError):m.compare(o,p)

    def test_exact_role_url_and_tamper(self):
        a,b=[parse_qs(urlsplit(m.source_url(k)).query) for k in m.PINS]
        for q in (a,b):
            self.assertEqual((q["station"],q["datum"],q["units"],q["time_zone"]),
                             (["8726520"],["MLLW"],["metric"],["gmt"]))
            self.assertEqual((q["begin_date"],q["end_date"]),(["20241009"],["20241011"]))
        self.assertNotIn("interval",a);self.assertEqual(b["interval"],["6"])
        with self.assertRaises(ValueError):m.source_url("other")
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"changed.b64"
            raw=(m.FIXTURES/"water_level.json.b64").read_bytes()
            p.write_bytes((b"A" if raw[:1]!=b"A" else b"B")+raw[1:])
            with self.assertRaises(ValueError):m.pinned_json(p,"water_level")
            with self.assertRaises(ValueError):
                m.pinned_json(m.FIXTURES/"predictions.json.b64","water_level")
