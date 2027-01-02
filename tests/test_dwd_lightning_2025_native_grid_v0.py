# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import unittest
import numpy as np
try:
    from research_runners.dwd_lightning_2025_native_grid_v0 import annual_sum
except ImportError:
    from dwd_lightning_2025_native_grid_v0 import annual_sum

class AnnualSourceFieldTests(unittest.TestCase):
    def test_full_and_missing_not_zero(self):
        x=np.ones((12,2,2));x[:,0,0]=0;valid=np.ones_like(x,dtype=bool);valid[4,1,1]=False
        a,c=annual_sum(x,valid)
        self.assertEqual(float(a[0,0]),0);self.assertEqual(float(a[0,1]),12)
        self.assertTrue(np.isnan(a[1,1]));self.assertEqual(c.sum(),3)
    def test_missing_month_rejected(self):
        with self.assertRaisesRegex(ValueError,"12 matching"):
            annual_sum(np.zeros((11,2)),np.ones((11,2),dtype=bool))
    def test_mismatched_mask_rejected(self):
        with self.assertRaisesRegex(ValueError,"12 matching"):
            annual_sum(np.zeros((12,2)),np.ones((12,3),dtype=bool))
