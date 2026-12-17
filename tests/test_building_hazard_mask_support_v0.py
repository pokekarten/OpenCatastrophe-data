# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from shapely.geometry import box, mapping
from research_runners.building_hazard_mask_support_v0 import classify


def rect(*bounds):
    return mapping(box(*bounds))


def make(buildings):
    return {"event_id": "synthetic-event", "crs": "EPSG:32653",
            "support": rect(0, 0, 10, 10), "positive": rect(2, 2, 4, 4),
            "buildings": buildings}


class BuildingHazardMaskSupport(unittest.TestCase):
    def test_boundary_contact_not_positive_area(self):
        r = classify(make([rect(4, 2, 6, 4)]))
        self.assertEqual(r["counts"]["COVERED_NO_MAPPED_POSITIVE"], 1)
        self.assertEqual(r["positive_boundary_contacts_without_area"], 1)

    def test_positive_area_even_with_center_outside(self):
        self.assertEqual(classify(make([rect(3, 3, 9, 9)]))["counts"]["MAPPED_POSITIVE"], 1)

    def test_positive_with_partial_support_is_flagged(self):
        m = make([rect(3, 3, 11, 11)])
        r = classify(m)
        self.assertEqual(r["counts"]["MAPPED_POSITIVE"], 1)
        self.assertEqual(r["mapped_positive_with_partial_support"], 1)

    def test_absence_outside_or_straddling_support_stays_unknown(self):
        r = classify(make([rect(11, 1, 12, 2), rect(8, 1, 12, 2)]))
        self.assertEqual(r["counts"]["UNKNOWN_SUPPORT"], 2)

    def test_support_hole_is_not_covered(self):
        x = make([rect(6, 6, 7, 7)])
        x["support"] = {"type": "Polygon", "coordinates": [
            [(0, 0), (10, 0), (10, 10), (0, 10), (0, 0)],
            [(5, 5), (8, 5), (8, 8), (5, 8), (5, 5)],
        ]}
        self.assertEqual(classify(x)["counts"]["UNKNOWN_SUPPORT"], 1)

    def test_missing_empty_and_unsupported_masks_are_distinct(self):
        x = make([rect(1, 1, 3, 3)])
        x["positive"] = []
        self.assertEqual(classify(x)["counts"]["COVERED_NO_MAPPED_POSITIVE"], 1)
        for positive in (None, rect(9, 9, 11, 11)):
            with self.subTest(positive=positive), self.assertRaises(ValueError):
                classify(dict(x, positive=positive))

    def test_reject_invalid_or_nonpolygon_and_invalid_crs(self):
        x = make([rect(1, 1, 3, 3)])
        for crs in ("EPSG:4326", "EPSG:2263", "EPSG:999999", "unknown"):
            with self.subTest(crs=crs), self.assertRaises(ValueError):
                classify(dict(x, crs=crs))
        for b in ({"type": "Point", "coordinates": [0, 0]},
                  {"type": "Polygon", "coordinates": [[(0, 0), (3, 3), (0, 3), (3, 0), (0, 0)]]}):
            with self.subTest(building=b), self.assertRaises(ValueError):
                classify(dict(x, buildings=[b]))

    def test_independent_discrete_area_oracle(self):
        for right in range(3, 7):
            buildings, expected = [], dict.fromkeys((
                "MAPPED_POSITIVE", "COVERED_NO_MAPPED_POSITIVE", "UNKNOWN_SUPPORT"), 0)
            for x in range(11):
                for y in range(10):
                    for w in (1, 3):
                        cells = {(a, b) for a in range(x, x + w) for b in range(y, y + 2)}
                        wet = any(2 <= a < right and 2 <= b < 4 for a, b in cells)
                        covered = all(a < 10 and b < 10 for a, b in cells)
                        label = ("MAPPED_POSITIVE" if wet else
                                 "COVERED_NO_MAPPED_POSITIVE" if covered else "UNKNOWN_SUPPORT")
                        expected[label] += 1
                        buildings.append(rect(x, y, x + w, y + 2))
            self.assertEqual(classify(dict(make(buildings), positive=rect(2, 2, right, 4)))["counts"], expected)

    def test_cli_returns_only_aggregate_research_evidence(self):
        with TemporaryDirectory() as directory:
            p = Path(directory) / "case.json"
            p.write_text(json.dumps(make([rect(3, 3, 5, 5)])), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-m", "research_runners.building_hazard_mask_support_v0", str(p)],
                check=True, capture_output=True, text=True,
            )
        r = json.loads(result.stdout)
        self.assertEqual(r["counts"]["MAPPED_POSITIVE"], 1)
        self.assertTrue(r["research_only"])
        self.assertFalse(r["model_input_approved"])
        self.assertNotIn("buildings", r)
