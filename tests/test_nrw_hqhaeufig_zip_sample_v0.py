# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

import json
import unittest
from unittest.mock import patch

from research_runners import nrw_hqhaeufig_zip_sample_v0 as sample


class BoundedSampleTests(unittest.TestCase):
    def test_partial_and_impostor_ranges_rejected(self):
        for suffix, window in ((b'', b''), (bytes(sample.SUFFIX_SIZE), bytes(sample.WINDOW_SIZE)),
                               (bytes(sample.SUFFIX_SIZE + 1), bytes(sample.WINDOW_SIZE))):
            with self.subTest(lengths=(len(suffix), len(window))), self.assertRaises(ValueError):
                sample.inspect(suffix, window)

    def test_schema_keeps_unknown_unit_separate_from_pixel_size(self):
        profile = {"driverShortName": "GTiff", "size": [390, 278],
                   "geoTransform": [1, 1, 0, 1, 0, -1],
                   "coordinateSystem": {"wkt": 'PROJCRS["x",ID["EPSG",25832]]'},
                   "bands": [{"type": "Float32", "noDataValue": 0.0,
                              "computedMin": 0.002, "computedMax": 0.486}]}
        with patch.object(sample.subprocess, "check_output", return_value=json.dumps(profile)):
            result = sample.gdal_profile(b'synthetic')
        self.assertIsNone(result["unit"])
        self.assertEqual(result["resolution_m"], [1, 1])
        profile["bands"][0]["noDataValue"] = -9999
        with patch.object(sample.subprocess, "check_output", return_value=json.dumps(profile)):
            with self.assertRaises(ValueError):
                sample.gdal_profile(b'synthetic')
