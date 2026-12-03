# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic schema and semantic regressions; no NOAA bytes in Git."""

from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from urllib.parse import parse_qs, urlsplit

from research_runners import noaa_ian_fort_myers_datum_v0 as runner


def series(role):
    values = []
    for i in range(240):
        t = datetime(2022, 9, 28) + timedelta(minutes=6*i)
        value = {"t": t.strftime("%Y-%m-%d %H:%M"),
                 "v": {"MHHW": "0.5", "NAVD": "0.772", "pred": "-0.1"}[role]}
        if role != "pred":
            value.update(q="v", f="0,0,0,0", s="0.03")
        values.append(value)
    return ({"predictions": values} if role == "pred"
            else {"metadata": dict(runner.STATION), "data": values})


class TestFortMyers(unittest.TestCase):
    def test_exact_grid_quality_and_foot_to_metre(self):
        day = "20220928"
        result = runner.compare(*(runner.parse_day(series(r), day, r) for r in runner.ROLES))
        self.assertEqual(result["matched_rows"], 240)
        self.assertEqual(result["navd88_minus_mhhw_ft_counts"], {"0.272": 240})
        self.assertEqual(Decimal(result["observed_minus_mhhw_tide_max"]["m"]), Decimal("0.18288"))
        self.assertFalse(result["model_input_approved"])

    def test_reject_missing_duplicate_preliminary_and_nonfinite(self):
        for mutation in ({"t": "2022-09-28 00:00"}, {"q": "p"}, {"f": "0,0,1,0"},
                         {"v": "NaN"}, {"s": "-0.1"}, {"v": 0.1}):
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                data = series("MHHW")
                data["data"][1].update(mutation)
                runner.parse_day(data, "20220928", "MHHW")
        data = series("MHHW")
        data["data"].pop()
        with self.assertRaises(ValueError):
            runner.parse_day(data, "20220928", "MHHW")

    def test_reject_wrong_datum_and_misaligned_tide(self):
        base = {"a": Decimal("1.0")}
        with self.assertRaisesRegex(ValueError, "offset"):
            runner.compare(base, base, base)
        with self.assertRaisesRegex(ValueError, "timestamp"):
            runner.compare(base, {"a": Decimal("1.272")}, {"b": Decimal("0")})

    def test_urls_explicit_datum_and_replay_rejects_revised_bytes(self):
        url = urlsplit(runner.original_url("20220929", "pred"))
        query = parse_qs(url.query)
        self.assertEqual(url.hostname, "api.tidesandcurrents.noaa.gov")
        self.assertEqual((query["datum"], query["time_zone"], query["interval"]),
                         (["MHHW"], ["gmt"], ["6"]))
        self.assertEqual(parse_qs(urlsplit(runner.original_url("20220928", "NAVD")).query)["datum"],
                         ["NAVD"])
        with self.assertRaises(ValueError):
            runner.original_url("20220930", "MHHW")
        with TemporaryDirectory() as loc:
            path = Path(loc)
            (path / "20220928-MHHW.json").write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "identity changed"):
                runner.replay(path)
