# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

import hashlib
import unittest
from unittest.mock import patch

from research_runners import nrw_strunde_cologne_overlay_v0 as probe

try:
    import numpy as np
    from osgeo import gdal, ogr, osr
except ImportError:
    gdal = None

XML = ('''<w:FeatureCollection xmlns:w="http://www.opengis.net/wfs/2.0"
 xmlns:d="http://www.geobasis.nrw.de" xmlns:g="http://www.opengis.net/gml/3.2"
 numberMatched="1" numberReturned="1" timeStamp="2026-12-02T00:00:00"><w:member>
 <d:nw_dvg1_gem><d:GN>Köln</d:GN><d:KN>05315000</d:KN><d:ART>G</d:ART><d:STAND>20251112</d:STAND>
 <d:msGeometry><g:Polygon srsName="urn:ogc:def:crs:EPSG::25832"><g:exterior><g:LinearRing>
 <g:posList>0 0 2 0 2 1 0 1 0 0</g:posList></g:LinearRing></g:exterior></g:Polygon></d:msGeometry>
 </d:nw_dvg1_gem></w:member></w:FeatureCollection>''').encode()


class BoundarySyntaxTests(unittest.TestCase):
    def test_conflicting_quantity_identity_and_declarations_rejected(self):
        for wrong in (
            XML.replace(b"05315000", b"05315001"),
            XML.replace(b"25832", b"4326"),
            XML.replace(b'numberMatched="1"', b'numberMatched="2"'),
            b"<!DOCTYPE unexpected>" + XML,
            XML.decode().encode("utf-16"),
        ):
            with self.subTest(wrong=wrong), self.assertRaises(ValueError):
                probe.boundary(wrong)


@unittest.skipIf(gdal is None, "optional GDAL/NumPy not installed")
class OverlayTests(unittest.TestCase):
    def make(self, rows):
        ref = osr.SpatialReference()
        ref.ImportFromEPSG(25832)
        h, w = len(rows), len(rows[0])
        ds = gdal.GetDriverByName("MEM").Create("", w, h, 1, gdal.GDT_Float32)
        ds.SetGeoTransform((0, 1, 0, h, 0, -1))
        ds.SetProjection(ref.ExportToWkt())
        b = ds.GetRasterBand(1)
        b.SetNoDataValue(0)
        b.WriteArray(np.array(rows, dtype=np.float32))
        return ds

    def test_cell_centres_not_bbox_or_all_touched(self):
        ds = self.make([[9, 8, 7], [2, 0, 999]])
        city = ogr.CreateGeometryFromWkt("POLYGON ((0 0, 2.49 0, 2.49 1, 0 1, 0 0))")
        out = probe.summarize(ds, city)
        self.assertEqual(out["city_raster_cell_centres"], 2)
        self.assertEqual(out["city_positive_finite_not_nodata"], 1)
        self.assertEqual(out["outside_city_positive_finite_not_nodata"], 4)
        self.assertEqual(out["city_nodata_zero"], 1)
        self.assertEqual((out["positive_raw_min"], out["positive_raw_max"]), (2, 2))
        self.assertIsNone(out["depth_unit"])
        self.assertFalse(out["zero_or_nodata_establishes_dry"])
        self.assertFalse(out["model_admitted"])

    def test_nonfinite_negative_are_not_positive(self):
        ds = self.make([[float("inf"), -2, 0, 3]])
        city = ogr.CreateGeometryFromWkt("POLYGON ((0 0, 4 0, 4 1, 0 1, 0 0))")
        out = probe.summarize(ds, city)
        self.assertEqual(out["city_nonfinite"], 1)
        self.assertEqual(out["city_negative_finite"], 1)
        self.assertEqual(out["city_nodata_zero"], 1)
        self.assertEqual(out["city_positive_finite_not_nodata"], 1)

    def test_pin_ignores_response_timestamp_not_geometry(self):
        city = ogr.CreateGeometryFromWkt("POLYGON ((0 0, 2 0, 2 1, 0 1, 0 0))")
        pin = hashlib.sha256(city.ExportToWkb(ogr.wkbNDR)).hexdigest()
        with patch.object(probe, "CITY_WKB_SHA", pin):
            self.assertEqual(probe.boundary(XML).GetArea(), 2)
            self.assertEqual(probe.boundary(XML.replace(b"00:00:00", b"01:00:00")).GetArea(), 2)
            with self.assertRaisesRegex(ValueError, "geometry does not match pin"):
                probe.boundary(XML.replace(b"2 1", b"3 1"))
