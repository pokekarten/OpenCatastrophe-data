# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Synthetic regressions; no NOAA bytes or network calls in tests."""
import tempfile
import unittest
from pathlib import Path

from research_runners.noaa_ndbc_42019_beryl_stdmet_v0 import END, START, inspect, summarize


class BuoyWindowTests(unittest.TestCase):
    def records(self):
        return [
            (t, dict(wind_spd=2, gust=3, air_pressure=1010, wave_height=99))
            for t in range(START, END + 1, 600)
        ]

    def test_fill_distinct_from_zero_and_time_ties_preserved(self):
        rows = self.records()
        rows[0][1].update(wind_spd=99, air_pressure=992, wave_height=0)
        rows[1][1].update(wind_spd=6, air_pressure=992, wave_height=2)
        out = summarize(rows)
        self.assertEqual(out["wind_spd"]["valid"], 180)
        self.assertEqual(out["wind_spd"]["extreme"], 6)
        self.assertEqual(out["wave_height"]["valid"], 2)
        self.assertEqual(out["wave_height"]["archive_fill"], 179)
        self.assertEqual(out["air_pressure"]["extreme_timestamps_utc"],
                         ["2024-07-07T18:00:00Z", "2024-07-07T18:10:00Z"])

    def test_rejects_missing_or_duplicate_timestamps(self):
        rows = self.records()
        for bad in (rows[1:], [rows[1], *rows[1:]], rows[::-1]):
            with self.assertRaisesRegex(ValueError, "UTC time coverage"):
                summarize(bad)

    def test_rejects_nonfinite_measurement_and_wrong_original(self):
        rows = self.records()
        rows[0][1].update(gust=float("inf"), wave_height=1)
        with self.assertRaisesRegex(ValueError, "invalid or empty gust"):
            summarize(rows)
        with tempfile.TemporaryDirectory() as work:
            bad = Path(work) / "42019h2024.nc"
            bad.write_bytes(b"not a source product")
            with self.assertRaisesRegex(ValueError, "not the pinned"):
                inspect(bad)
