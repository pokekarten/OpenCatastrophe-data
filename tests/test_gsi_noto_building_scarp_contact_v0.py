# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
from pathlib import Path
import tempfile
import unittest

from research_runners import gsi_noto_building_scarp_contact_v0 as bridge

try:
    from osgeo import ogr, osr
except ImportError:
    ogr = osr = None


class SourceGate(unittest.TestCase):
    def test_alternative_source_is_not_the_original(self):
        with tempfile.TemporaryDirectory() as directory:
            substitute = Path(directory) / "Noto_Peninsula_Damage_2_5.gpkg"
            substitute.write_bytes(b"not original")
            with self.assertRaisesRegex(ValueError, "publisher MD5"):
                bridge.checked_buildings(substitute)


@unittest.skipUnless(ogr is not None, "OSGeo GDAL not installed")
class Contact(unittest.TestCase):
    def test_crossing_touch_and_unknown_are_separate(self):
        box = ogr.CreateGeometryFromWkt("POLYGON((0 0,2 0,2 2,0 2,0 0))")
        g = ogr.CreateGeometryFromWkt
        self.assertEqual(bridge.contact_state(box, [g("LINESTRING(-1 1,3 1)")]),
                         "positive_length_contact")
        self.assertEqual(bridge.contact_state(box, [g("LINESTRING(-1 -1,0 0)")]),
                         "point_only_contact")
        self.assertEqual(bridge.contact_state(box, [g("LINESTRING(-5 -5,-2 -2)")]),
                         "no_line_contact_unknown")
        self.assertEqual(bridge.contact_state(box, []), "no_line_contact_unknown")

    def test_duplicate_lines_do_not_double_count_and_class_99_is_excluded(self):
        ds = ogr.GetDriverByName("Memory").CreateDataSource("")
        srs = osr.SpatialReference()
        srs.ImportFromEPSG(6675)
        b = ds.CreateLayer("b", srs, ogr.wkbPolygon)
        lines = ds.CreateLayer("s", srs, ogr.wkbLineString)
        b.CreateField(ogr.FieldDefn("damage_val", ogr.OFTInteger))
        def add(lyr, wkt, value=None):
            f = ogr.Feature(lyr.GetLayerDefn())
            if value is not None:
                f["damage_val"] = value
            f.SetGeometry(ogr.CreateGeometryFromWkt(wkt))
            self.assertEqual(lyr.CreateFeature(f), 0)
        add(lines, "LINESTRING(-1 1,3 1)")
        add(lines, "LINESTRING(-1 1,3 1)")
        add(b, "POLYGON((0 0,2 0,2 2,0 2,0 0))", 1)
        add(b, "POLYGON((0 0,2 0,2 2,0 2,0 0))", 99)
        add(b, "POLYGON((4 4,5 4,5 5,4 5,4 4))")
        add(b, "POLYGON((8 8,9 8,9 9,8 9,8 8))", 0)
        self.assertEqual(bridge.summarize(b, lines), {
            "positive_length_contact": 1, "point_only_contact": 0,
            "no_line_contact_unknown": 1, "source_unknown_or_inconsistent": 2,
        })
