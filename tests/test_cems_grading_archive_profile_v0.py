# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import copy,hashlib,json,tempfile,unittest
from pathlib import Path
from zipfile import ZipFile
from research_runners.cems_grading_archive_profile_v0 import profile
from research_runners.cems_public_activation_availability_v0 import review
from tests.test_cems_public_activation_availability_v0 import BASE,CODE

class TestArchive(unittest.TestCase):
    def test_archive(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);m=root/'metadata.json';z=root/'original.zip'
            b=copy.deepcopy(BASE)
            p=b['results'][0]['aois'][0]['products'][0]
            h='EMSR999_AOI01_GRA_PRODUCT';m.write_text(json.dumps(b))
            def write(bad=False,missing=False):
                with ZipFile(z,'w') as f:
                    for s in ['shp','shx','dbf','prj']:
                        if not(missing and s=='shx'):f.writestr(h+'_builtUpP_v1.'+s,b'technical')
                    f.writestr(h+'_source_v1.dbf',b'table')
                    f.writestr(h+'_v2.gpkg',b'technical')
                    f.writestr(h+'_summaryTable_v2.xlsx',b'technical')
                    if bad:f.writestr('../escape',b'no')
            def call():return profile(m,CODE,hashlib.sha256(m.read_bytes()).hexdigest(),1,z,hashlib.sha256(z.read_bytes()).hexdigest())
            write();r=call();self.assertEqual(r['shapefile_bundle_versions'],{'1':1});self.assertFalse(r['model_admission'])
            write(missing=True)
            with self.assertRaisesRegex(ValueError,'complete shapefile'):call()
            write(bad=True)
            with self.assertRaisesRegex(ValueError,'safe unique'):call()
    def test_zero_aoi_held_only(self):
        b=copy.deepcopy(BASE);a=b['results'][0]['aois'][0];p=a['products'][1]
        a['products']=[p];a['number']=0;p['aoiNumber']=0
        with tempfile.TemporaryDirectory() as d:
            m=Path(d)/'m.json';m.write_text(json.dumps(b))
            self.assertEqual(review(m,CODE,hashlib.sha256(m.read_bytes()).hexdigest())['availability_counts'],{'not_final_held_metadata':1})
            p['version']['statusCode']='F';m.write_text(json.dumps(b))
            with self.assertRaisesRegex(ValueError,'AOI zero'):review(m,CODE,hashlib.sha256(m.read_bytes()).hexdigest())
