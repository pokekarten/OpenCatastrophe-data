# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline contract tests for the two historical NRW wind hazard contexts."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research_runners"))
import nrw_hu22_kyrill_ciara_10k_hazard_candidates_v0 as runner


class TwoEventHazardCandidateTests(unittest.TestCase):
    def test_exact_two_rows_per_site_and_distinct_source_measures(self):
        sites = [{"LocNumber": f"SYN-NRW-{i:05d}"} for i in range(10_000)]
        kyrill = [{
            "FictionalLocNumber": site["LocNumber"], "KreisAGS2022": "05111",
            "KyrillRecalMeanGustMS": "30.0", "KyrillLower95GustMS": "25.0",
            "KyrillUpper95GustMS": "35.0", "KyrillRawUncontaminatedGustMS": "31.0",
            "SourceXWSRotatedCellRow": "1", "SourceXWSRotatedCellColumn": "2",
        } for site in sites]
        ciara = [{
            "FictionalLocNumber": site["LocNumber"], "KreisAGS2022": "05111",
            "EventContext": "CIARA_2020-02-08_11", "EventDateOrWindow": "2020-02-08/2020-02-11",
            "TemporalSupport": "96 hourly fields", "HazardSource": "ARCO ERA5",
            "HazardMetric": "96h maximum hourly 10fg", "WindGustMS": "28.0",
            "WindGustLower95MS": "", "WindGustUpper95MS": "", "RawGustMS": "",
            "SourceGridRow": "1", "SourceGridColumn": "2", "SpatialJoin": "nearest grid",
            "ExposureIsCounterfactual2022Candidate": "true", "ObservedInsuredSite": "false",
            "LossComputed": "false",
        } for site in sites]
        rows = runner.build_two_event_rows(kyrill, ciara, sites)
        self.assertEqual(len(rows), 20_000)
        self.assertEqual(len({row["FictionalLocNumber"] for row in rows}), 10_000)
        self.assertEqual({row["EventContext"] for row in rows}, set(runner.EVENTS))
        self.assertEqual(rows[0]["HazardMetric"], "recalibrated mean 3-second 10m gust; lower/upper fields are source recalibration 95% bounds")
        self.assertEqual(rows[1]["HazardMetric"], "96h maximum hourly 10fg")
        self.assertTrue(all(row["LossComputed"] == "false" for row in rows))

    def test_roster_mismatch_blocks(self):
        sites = [{"LocNumber": f"SYN-NRW-{i:05d}"} for i in range(10_000)]
        kyrill = [{"FictionalLocNumber": site["LocNumber"], "KreisAGS2022": "05111"}
                  for site in sites]
        ciara = [{"FictionalLocNumber": site["LocNumber"], "KreisAGS2022": "05111"}
                 for site in sites]
        ciara[-1]["FictionalLocNumber"] = "OTHER"
        with self.assertRaises(runner.HazardCandidateBlocked):
            runner.build_two_event_rows(kyrill, ciara, sites)


if __name__ == "__main__":
    unittest.main()
