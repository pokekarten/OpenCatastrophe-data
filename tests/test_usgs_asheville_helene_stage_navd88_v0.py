# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
from decimal import Decimal
from pathlib import Path
import tempfile
import unittest

from research_runners import usgs_asheville_helene_stage_navd88_v0 as stage


def fixture(code):
    rows = []
    for stamp in sorted(stage.REGULAR | {stage.EXTRA}):
        value = Decimal("5.00") if stamp in stage.REGULAR else Decimal("5.25")
        if code == "63160":
            value += stage.ZERO_FT
        rows.append({"type": "Feature", "properties": {
            "time_series_id": stage.SERIES[code], "monitoring_location_id": stage.LOCATION,
            "parameter_code": code, "statistic_id": "00011", "unit_of_measure": "ft",
            "approval_status": "Approved", "qualifier": None,
            "time": stamp.isoformat(), "value": str(value),
        }})
    return {"type": "FeatureCollection", "features": rows, "numberReturned": len(rows),
            "links": [{"rel": "self"}]}


def site():
    return {"type": "Feature", "id": stage.LOCATION, "geometry": {
        "type": "Point", "coordinates": [Decimal("-82.5780555555556"), Decimal("35.6088888888889")]},
        "properties": {"vertical_datum": "NAVD88", "altitude": Decimal("1949.93"),
                       "altitude_accuracy": Decimal(".09"), "altitude_method_code": "X",
                       "original_horizontal_datum": "NAD83"}}


class AshevilleStageTests(unittest.TestCase):
    def test_exact_offset_and_offgrid_peak(self):
        x = stage.compare(fixture("00065"), fixture("63160"), site())
        self.assertEqual(x["pairs"], 34)
        self.assertEqual(x["peak_in_window"]["water_surface_navd88_ft"], "1955.18")
        self.assertFalse(x["peak_in_window"]["on_15_min_grid"])
        self.assertEqual(x["regular_only_peak_in_window"]["gage_height_ft"], "5.00")
        self.assertFalse(x["model_admission"])

    def test_rejects_bad_routing_units_status_and_datums(self):
        for key, value in [("monitoring_location_id", "USGS-0"), ("unit_of_measure", "m"),
                           ("approval_status", "Provisional"), ("parameter_code", "00060")]:
            payload = fixture("00065")
            payload["features"][0]["properties"][key] = value
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "identity"):
                stage.parse(payload, "00065")
        wrong = site()
        wrong["properties"]["vertical_datum"] = "NGVD29"
        with self.assertRaisesRegex(ValueError, "datum"):
            stage.compare(fixture("00065"), fixture("63160"), wrong)

    def test_rejects_missing_timestamp_and_pagination(self):
        x = fixture("00065")
        x["features"].pop()
        x["numberReturned"] -= 1
        with self.assertRaisesRegex(ValueError, "coverage"):
            stage.parse(x, "00065")
        x = fixture("63160")
        x["links"].append({"rel": "next"})
        with self.assertRaisesRegex(ValueError, "incomplete"):
            stage.parse(x, "63160")

    def test_rejects_nonconstant_offset_and_unpinned_original(self):
        x = fixture("63160")
        x["features"][0]["properties"]["value"] = "1954.94"
        with self.assertRaisesRegex(ValueError, "offset"):
            stage.compare(fixture("00065"), x, site())
        with tempfile.TemporaryDirectory() as work:
            p = Path(work) / "wrong.json"
            p.write_text("{}")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                stage._original(p, "site")
