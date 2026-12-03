# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic controls for the JMA combined-event evidence runner."""
import unittest

from research_runners.jma_noto_intensity_group_v0 import (
    ORIGINS,
    classify_origins,
    diagnose,
    station_ids,
)


def header(kind, origin, n=0):
    return kind + origin + b" " * 73 + f"{n:5}".encode() + b"K"


def station(code):
    return code + b" " * 11 + b"7" + b" " * 77


def bulletin(*rows, declared=2):
    group = [header(b"B", x, declared if i == 0 else 0)
             for i, x in enumerate(ORIGINS)]
    group += [*rows, header(b"A", b"2024010116129999")]
    return b"\r\n".join(group) + b"\r\n"


class NotoIntensityTests(unittest.TestCase):
    def test_group_disposition_and_end_boundary(self):
        keys = {"1000001", "1000002"}
        result = diagnose(bulletin(*(station(x.encode()) for x in sorted(keys))), keys)
        self.assertEqual(result["station_count"], 2)
        self.assertEqual(result["hypocenter_count"], 3)
        self.assertEqual(result["jma_intensity_code_counts"], {"7": 2})
        self.assertEqual(result["disposition"], "combined_unseparated_not_a_single_event_holdout")

    def test_count_duplicate_and_missing_metadata_rejected(self):
        a, b = station(b"1000001"), station(b"1000002")
        keys = {"1000001", "1000002"}
        for label, raw, roster in (
            ("header", bulletin(a, b, declared=1), keys),
            ("duplicate", bulletin(a, a), keys),
            ("missing", bulletin(a, b), {"1000001"}),
            ("short", bulletin(a, b[:-1]), keys),
        ):
            with self.subTest(label=label), self.assertRaises(ValueError):
                diagnose(raw, roster)

    def test_combined_types_are_not_holdouts(self):
        self.assertEqual(classify_origins((b"A",)), "single_origin_not_yet_a_holdout")
        for code in (b"B", b"D"):
            self.assertEqual(classify_origins((code, code)),
                             "combined_unseparated_not_a_single_event_holdout")
        with self.assertRaises(ValueError):
            classify_origins((b"B", b"A"))

    def test_station_roster_requires_unique_ids(self):
        line = "1000001\tStation\t4310\t14119\t202001011200\t\n".encode()
        self.assertEqual(station_ids(line), {"1000001"})
        with self.assertRaises(ValueError):
            station_ids(line + line)
