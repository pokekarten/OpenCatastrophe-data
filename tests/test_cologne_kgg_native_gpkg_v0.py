# SPDX-FileCopyrightText: 2027 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import struct,tempfile,unittest
from pathlib import Path
from shapely.geometry import Polygon,MultiPolygon
from shapely import to_wkb
from research_runners.cologne_kgg_native_gpkg_v0 import gpkg_geometry,analyse

class CologneNativeGateTests(unittest.TestCase):
 def fixture(self,srid=25832,flags=1,geometry=None):
  geometry=geometry or MultiPolygon([Polygon([(0,0),(0,2),(2,2),(2,0)])]);return b'GP'+bytes([0,flags])+struct.pack('<i',srid)+to_wkb(geometry)
 def test_projected_multipolygon_header(self):
  self.assertEqual(gpkg_geometry(self.fixture()).area,4)
 def test_wrong_crs_not_reinterpreted(self):
  with self.assertRaisesRegex(ValueError,'CRS'):gpkg_geometry(self.fixture(srid=4326))
 def test_empty_extended_and_wrong_magic_held(self):
  for b in [self.fixture(flags=17),self.fixture(flags=33),b'ZZ'+self.fixture()[2:]]:
   with self.assertRaises(ValueError):gpkg_geometry(b)
 def test_non_multi_geometry_held(self):
  with self.assertRaisesRegex(ValueError,'geometry type'):gpkg_geometry(self.fixture(geometry=Polygon([(0,0),(0,1),(1,1),(1,0)])))
 def test_original_capabilities_hash_gate(self):
  with tempfile.TemporaryDirectory() as d:
   Path(d,'capabilities.xml').write_text('<not-source/>')
   with self.assertRaisesRegex(ValueError,'capabilities hash'):analyse(d,{'capabilities':{'sha256':'0'*64},'layers':[]},'/bin/false')
if __name__=='__main__':unittest.main()
