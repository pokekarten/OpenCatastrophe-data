# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
from copy import deepcopy
import importlib.util
import unittest

from research_runners.usfs_mtbs_camp_2018_boundary_v0 import EVENT, one_event, summarize


def synthetic():
    # A fictional square bearing the test identity, not original coordinates.
    ring = [[-121.4,39.8],[-121.39,39.8],[-121.39,39.81],[-121.4,39.81],[-121.4,39.8]]
    return {"type":"FeatureCollection","features":[{
        "type":"Feature","properties":{
            "fire_id":EVENT,"fire_name":"CAMP","year":2018,"startmonth":11,
            "startday":8,"fire_type":"Wildfire","acres":99,"asmnt_type":"Extended","map_prog":"MTBS"},
        "geometry":{"type":"MultiPolygon","coordinates":[[ring]]}}]}


class CampBoundaryTests(unittest.TestCase):
    def test_exact_identity_and_no_truncated_collection(self):
        for alteration in ({"year":2018.0},{"fire_type":"Prescribed Fire"},
                           {"acres":True},{"fire_id":"different"}):
            obj = synthetic()
            obj["features"][0]["properties"].update(alteration)
            with self.assertRaises(ValueError):
                one_event(obj)
        obj = synthetic()
        for change in ({"exceededTransferLimit":True},{"features":[]},
                       {"features":obj["features"] * 2},{"crs":{"name":"wrong"}}):
            with self.assertRaises(ValueError):
                one_event({**obj, **change})

    @unittest.skipUnless(importlib.util.find_spec("shapely") and importlib.util.find_spec("pyproj"),
                         "optional geospatial libraries")
    def test_scale_and_axes_are_checked_without_forcing_attribute_area(self):
        obj = synthetic()
        result = summarize(obj)
        self.assertEqual(result["parts"], 1)
        self.assertFalse(result["model_admission"])
        self.assertNotEqual(result["mapped_geometry_albers_3310_acres"], 99)
        self.assertAlmostEqual(result["mapped_geometry_albers_3310_acres"],
                               result["mapped_geometry_geodesic_acres"], places=3)
        wrong = deepcopy(obj)
        for point in wrong["features"][0]["geometry"]["coordinates"][0][0]:
            point.reverse()
        with self.assertRaisesRegex(ValueError, "axis order"):
            summarize(wrong)
