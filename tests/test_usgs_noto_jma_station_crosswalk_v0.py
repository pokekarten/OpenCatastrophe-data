# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic roster identity and holdout controls."""
from copy import deepcopy
import unittest

from research_runners.usgs_noto_jma_station_crosswalk_v0 import analyze

FEATURE = {"id": "TEST.42325", "type": "Feature",
           "geometry": {"type": "Point", "coordinates": [137.1473, 37.3109]},
           "properties": {"station_type": "seismic", "code": "alias", "network": "TEST"}}
ROSTER = {"type": "FeatureCollection", "metadata": {"eventid": "us6000m0xl"},
          "features": [FEATURE]}
INFO = {"input": {"event_information": {"event_id": "us6000m0xl",
                                         "seismic_stations": "1", "intensity_observations": "0"}},
        "processing": {"shakemap_versions": {"map_version": 10}}}


class StationCrosswalkTests(unittest.TestCase):
    def test_exact_id_and_nearby_are_separate_from_independence(self):
        r = analyze(ROSTER, INFO)["jma_stations"]["42325"]
        self.assertEqual(r["published_exact_station_id_match_count"], 1)
        self.assertEqual(r["published_instrument_rows_within_1km"], 1)
        self.assertEqual(r["nearest_published_instrument_km_spherical"], 0.0)
        self.assertFalse(r["model_holdout_verified"])
        no_id = deepcopy(ROSTER)
        no_id["features"][0]["id"] = "TEST.other"
        r = analyze(no_id, INFO)["jma_stations"]["42325"]
        self.assertEqual(r["published_exact_station_id_match_count"], 0)
        self.assertFalse(r["model_holdout_verified"])

    def test_mismatch_and_duplicate_rejected(self):
        for roster, info in (({**ROSTER, "features": [FEATURE, FEATURE]}, INFO),
                             ({**ROSTER, "features": []}, INFO),
                             ({**ROSTER, "metadata": {"eventid": "other"}}, INFO)):
            with self.subTest(roster=roster), self.assertRaises(ValueError):
                analyze(roster, info)
