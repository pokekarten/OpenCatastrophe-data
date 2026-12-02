# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

import struct
import unittest
import zlib

from research_runners.sturm_flood_csv_members_v0 import member_bytes, profile, header_diagnostics


def fixture():
    name = b"a.csv"
    raw = b"id,value\n1,2\n2,\n"
    compressor = zlib.compressobj(wbits=-15)
    packed = compressor.compress(raw) + compressor.flush()
    crc = zlib.crc32(raw)
    archive = struct.pack("<4s5H3I2H", b"PK\x03\x04", 20, 0, 8, 0, 0,
                          crc, len(packed), len(raw), len(name), 0) + name + packed
    record = (name, 0, 8, crc, len(packed), len(raw), 0)
    return raw, archive, record


class CSVMemberTest(unittest.TestCase):
    def test_extract_and_profile(self):
        raw, archive, record = fixture()
        actual = member_bytes(record, lambda s,n: archive[s:s+n])
        self.assertEqual(raw, actual)
        self.assertEqual(profile(actual)["rows"], 2)
        self.assertEqual(profile(actual)["blank_cells_by_column"], [0,1])

    def test_bad_name(self):
        _, archive, record = fixture()
        with self.assertRaises(ValueError):
            member_bytes((b"b.csv", *record[1:]), lambda s,n: archive[s:s+n])

    def test_bad_payload(self):
        _, archive, record = fixture()
        archive = archive[:35] + b"\x00"*(len(archive)-35)
        with self.assertRaises((ValueError, zlib.error)):
            member_bytes(record, lambda s,n: archive[s:s+n])

    def test_header_diagnostics_keeps_gate_closed(self):
        raw = b",a,a\n0,1,2\n1,2,3\n"
        result = header_diagnostics(raw)
        self.assertEqual(result["blank_header_positions"], [0])
        self.assertEqual(result["duplicate_header_positions"], [2])
        self.assertEqual(result["row_width_counts"], {"3": 2})
        with self.assertRaises(ValueError):
            profile(raw)

    def test_unnamed_first_column_sequence_diagnostic(self):
        cases = (
            (b",x\n0,2\n1,3\n", "zero_based"),
            (b",x\n1,2\n2,3\n", "one_based"),
            (b",x\n0,2\n2,3\n", "not_verified"),
            (b",x\n0,2\n1\n", "not_verified"),
            (b"id,x\n0,2\n1,3\n", "not_verified"),
            (b",x\n0,2\n", "not_verified"),
            (b",x\n00,2\n01,3\n", "not_verified"),
            (b",x\n0,2\n\n", "not_verified"),
        )
        for raw, expected in cases:
            with self.subTest(raw=raw):
                result = header_diagnostics(raw)
                self.assertEqual(result["unnamed_first_column_sequence"], expected)
                if raw.startswith(b","):
                    with self.assertRaises(ValueError):
                        profile(raw)

    def test_invalid_csv(self):
        for raw in (b"a,a\n1,2\n", b"a,b\n1\n", b"a,b\n", b",b\n1,2\n"):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                profile(raw)


if __name__ == "__main__":
    unittest.main()
