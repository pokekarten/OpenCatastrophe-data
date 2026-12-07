# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import tempfile
import unittest
from pathlib import Path
import numpy as np
import rasterio
from rasterio.transform import from_origin, Affine
from glo30_raster_qc import qc

class RasterTest(unittest.TestCase):
    def run_fixture(self, value=500, crs='EPSG:4326', west=11, size=3600, masked=False, flip_y=False):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'synthetic.tif'
            a=np.full((size,size),value,dtype='float32')
            if masked: a[0,0]=-9999
            with rasterio.open(p,'w',driver='GTiff',width=size,height=size,count=1,dtype='float32',crs=crs,transform=(Affine(1/3600,0,west,0,1/3600,48) if flip_y else from_origin(west,49,1/3600,1/3600)),nodata=-9999,compress='deflate') as ds:
                ds.write(a,1)
            return qc(p)
    def test_mask_and_mean(self):
        r=self.run_fixture(masked=True)
        self.assertEqual(r['valid_count'],12959999)
        self.assertEqual(r['masked_count'],1)
        self.assertEqual(r['mean'],500)
    def test_integer_raster_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'integer.tif'
            a=np.full((3600,3600),500,dtype='int16')
            with rasterio.open(p,'w',driver='GTiff',width=3600,height=3600,count=1,dtype='int16',crs='EPSG:4326',transform=from_origin(11,49,1/3600,1/3600),nodata=-9999,compress='deflate') as ds:
                ds.write(a,1)
            with self.assertRaisesRegex(ValueError,'dtype'): qc(p)
    def test_south_up_rejected(self):
        with self.assertRaisesRegex(ValueError,'orientation'): self.run_fixture(flip_y=True)
    def test_wrong_tile(self):
        with self.assertRaisesRegex(ValueError,'bounds'): self.run_fixture(west=12)
    def test_wrong_shape(self):
        with self.assertRaisesRegex(ValueError,'shape'): self.run_fixture(size=1200)
    def test_invalid_height(self):
        with self.assertRaisesRegex(ValueError,'height'): self.run_fixture(value=99999)
    def test_other_geographic_crs_rejected(self):
        with self.assertRaisesRegex(ValueError,'CRS'): self.run_fixture(crs='EPSG:4269')
    def test_wrong_crs(self):
        with self.assertRaisesRegex(ValueError,'CRS'): self.run_fixture(crs='EPSG:3857')

if __name__=='__main__': unittest.main()
