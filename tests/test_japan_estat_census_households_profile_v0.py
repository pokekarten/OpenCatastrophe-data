# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import os
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from research_runners.japan_estat_census_households_profile_v0 import cell_value, parse_row, profile, NS

class TestHouseholds(unittest.TestCase):
    def test_explicit_dash_and_zero(self):
        v=parse_row(['3','43_x','43468_x','0_total',0,'-']+[1]*16)[-1]
        self.assertEqual(v[:2],(0,None))
    def test_invalid_values(self):
        for bad in (None,True,-1,1.0,'0'):
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                parse_row(['3','43_x','43468_x','0_total',bad]+[1]*17)
    def test_formula_rejected(self):
        c=ET.Element(NS+'c');ET.SubElement(c,NS+'f').text='1+1'
        with self.assertRaises(ValueError):cell_value(c,[])
    def test_pin_rejected(self):
        with tempfile.TemporaryDirectory() as p:
            f=Path(p)/'x.xlsx';f.write_bytes(b'wrong bytes')
            with self.assertRaisesRegex(ValueError,'checksum'):profile(f)
    @unittest.skipUnless(os.environ.get('OPENCAT_JAPAN_ESTAT_CENSUS_ORIGINAL'),'public original not supplied')
    def test_original(self):
        p=profile(Path(os.environ['OPENCAT_JAPAN_ESTAT_CENSUS_ORIGINAL']))
        self.assertEqual((p['source_rows'],p['geographic_roles'],p['numeric_cells'],p['dash_cells']),(19650,1965,183188,170512))
        self.assertEqual(p['kumamoto_prefecture_household_type_counts'][:3],(716740,706446,448341))
        self.assertFalse(p['model_input_approved'])
    def test_unsupported_edition(self):
        with self.assertRaisesRegex(ValueError,'unsupported'):
            profile(Path('not-opened.xlsx'),year=2024)
    @unittest.skipUnless(os.environ.get('OPENCAT_JAPAN_ESTAT_CENSUS_2025_ORIGINAL'),'public 2025 original not supplied')
    def test_2025_original(self):
        path=Path(os.environ['OPENCAT_JAPAN_ESTAT_CENSUS_2025_ORIGINAL'])
        p=profile(path,year=2025)
        self.assertEqual((p['source_rows'],p['geographic_roles'],p['numeric_cells'],p['dash_cells']),(19610,1961,184864,168116))
        self.assertEqual(p['national_household_type_counts'][:3],(57181619,56373720,29713673))
        self.assertEqual(p['kumamoto_prefecture_household_type_counts'][:5],(734612,721859,451715,11195,258042))
        self.assertFalse(p['model_input_approved'])
        with self.assertRaisesRegex(ValueError,'checksum'):profile(path,year=2020)
