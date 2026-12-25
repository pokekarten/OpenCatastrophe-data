# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import tempfile,unittest
from pathlib import Path
from research_runners.ciara2020_dwd_10min_peak_crosscheck_v0 import measure,source,SLOTS,crosscheck
def row(t,v='1.0',station='00603',qn='3'):
    return [station,t,qn,v,'0','0','0','eor']
class Test(unittest.TestCase):
    def test_complete_and_tie(self):
        ts=sorted(SLOTS);r=measure([row(t,'2.0'if t in (ts[0],ts[-1])else '0')for t in ts],'00603')
        self.assertEqual(r['complete_window_peak_mps'],'2.0');self.assertEqual(len(r['peak_interval_end_utc']),2)
    def test_missing_sentinel_and_missing_label_not_zero(self):
        ts=sorted(SLOTS);r=measure([row(t,'-999'if t==ts[1]else '0')for t in ts[1:]],'00603')
        self.assertIsNone(r['complete_window_peak_mps']);self.assertEqual(r['observed_peak_mps'],'0');self.assertEqual(r['missing_intervals'],1);self.assertEqual(r['missing_sentinel_count'],1)
    def test_duplicate_foreign_and_invalid(self):
        t=min(SLOTS)
        for rows in ([row(t),row(t)],[row(t,station='02667')],[row(t,'NaN')],[row('202002080011')]):
            with self.assertRaises(ValueError):measure(rows,'00603')
    def test_archive_and_prior_pin(self):
        with tempfile.TemporaryDirectory()as td:
            p=Path(td)/'00603.zip';p.write_bytes(b'foreign')
            with self.assertRaisesRegex(ValueError,'source hash'):source(p,'00603')
        with self.assertRaisesRegex(ValueError,'hourly receipt pin'):crosscheck({},b'foreign')
    def test_left_boundary_excluded_right_included(self):
        r=measure([row('202002080000','99'),row('202002120000','2')],'00603')
        self.assertEqual(r['observed_peak_mps'],'2');self.assertEqual(r['observed_intervals'],1)
if __name__=='__main__':unittest.main()
