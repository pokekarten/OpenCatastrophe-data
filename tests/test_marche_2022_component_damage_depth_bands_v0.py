# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

"""Synthetic-only tests for sample-conditional component damage summaries."""

from __future__ import annotations

import contextlib
import copy
import io
import json
import unittest
import zipfile
from unittest.mock import patch
from decimal import Decimal

from research_runners.marche_2022_survey_original_preflight_v0 import SourceStructureError
from research_runners.marche_2022_component_damage_depth_bands_v0 import (
    DEPTH_BINS, _bin, _binary, _depth, _dictionary_outcome_contract,
    _aggregate_report, _check_public_file, _summarize, _wilson,
    main, validate_aggregate_report,
)

NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"


def make_dict(sector: str = "industrial", *, valid: bool = True) -> bytes:
    if sector == "industrial":
        aspect, field, values = "Observed damage", "Building structure and plants", '"0" false; "1" true'
    else:
        aspect, field, values = "Damage to external coating/perimeter", "Damage", '"yes"; "no"'
    if not valid:
        values = "not binary"
    def col(name: str, text: str) -> str:
        return f'<c r="{name}61" t="inlineStr"><is><t>{text}</t></is></c>'
    xml = f'<worksheet xmlns="{NS}"><sheetData><row r="61">'
    xml += col("B", aspect) + col("C", field) + col("D", "boolean") + col("E", values)
    xml += '</row></sheetData></worksheet>'
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("xl/worksheets/sheet1.xml", xml)
    return output.getvalue()


class ComponentFrequencyTests(unittest.TestCase):
    def test_depth_metres_is_not_water_surface_elevation(self) -> None:
        self.assertEqual(_depth("0"), Decimal(0))
        self.assertEqual(_depth("1.25"), Decimal("1.25"))
        self.assertIsNone(_depth("-"))
        self.assertIsNone(_depth(""))

    def test_bad_depth_is_fail_closed(self) -> None:
        for s in ("-1", "NaN", "Infinity", "200", "1,4", "1_0", "bad"):
            with self.subTest(value=s), self.assertRaises(SourceStructureError):
                _depth(s)

    def test_source_specific_binary_codes(self) -> None:
        self.assertEqual(_binary("1", "industrial"), 1)
        self.assertEqual(_binary("0", "industrial"), 0)
        self.assertEqual(_binary("yes", "residential"), 1)
        self.assertEqual(_binary("no", "residential"), 0)
        self.assertIsNone(_binary("-", "industrial"))
        self.assertIsNone(_binary("", "residential"))

    def test_cross_sector_binary_coding_rejected(self) -> None:
        with self.assertRaises(SourceStructureError):
            _binary("yes", "industrial")
        with self.assertRaises(SourceStructureError):
            _binary("1", "residential")

    def test_depth_bin_half_open_edges(self) -> None:
        cases = [("0", 0), ("0.499", 0), ("0.5", 1), ("0.999", 1),
                 ("1", 2), ("1.999", 2), ("2", 3)]
        for value, index in cases:
            with self.subTest(value=value):
                self.assertEqual(_bin(Decimal(value)), DEPTH_BINS[index])

    def test_wilson_is_bounded_and_includes_estimate(self) -> None:
        for pos, count in [(0, 20), (10, 20), (20, 20), (3, 11)]:
            with self.subTest(pos=pos):
                lower, upper = _wilson(pos, count)
                self.assertTrue(0 <= lower <= pos / count <= upper <= 1)

    def test_aggregate_no_original_rows_leaked(self) -> None:
        sample = [(Decimal("0.2"), int(i < 10)) for i in range(20)]
        result = _summarize(sample, sector="residential")
        item = result["published_depth_bins"][0]
        self.assertEqual(item["surveyed_properties_with_both_values"], 20)
        self.assertEqual(item["reported_damage_yes"], 10)
        self.assertEqual(item["observed_sample_fraction"], 0.5)
        self.assertFalse(item["suppressed"])
        self.assertFalse(result["raw_rows_or_coordinates_exported"])
        self.assertNotIn("identifier", json.dumps(result))

    def test_small_n_is_suppressed_without_counts(self) -> None:
        result = _summarize([(Decimal("2.5"), 1)] * 4, sector="industrial")
        entry = result["published_depth_bins"][-1]
        self.assertTrue(entry["suppressed"])
        self.assertNotIn("reported_damage_yes", entry)
        self.assertNotIn("surveyed_properties_with_both_values", entry)

    def test_single_hidden_bin_gets_complementary_suppression(self) -> None:
        pairs = [(Decimal(depth), damage) for depth in ("0.1", "0.8", "1.5")
                 for damage in [1] * 10 + [0] * 10]
        pairs += [(Decimal("2.5"), 1)] * 4
        bins = _summarize(pairs, sector="industrial")["published_depth_bins"]
        self.assertEqual([x["suppressed"] for x in bins], [False, False, True, True])
        for item in bins[2:]:
            self.assertEqual(set(item), {"outside_depth_m", "suppressed"})

    def test_rare_positive_suppressed(self) -> None:
        sample = [(Decimal("0.2"), int(i == 0)) for i in range(20)]
        entry = _summarize(sample, sector="residential")["published_depth_bins"][0]
        self.assertTrue(entry["suppressed"])

    def test_rare_negative_suppressed(self) -> None:
        sample = [(Decimal("0.2"), int(i != 0)) for i in range(20)]
        entry = _summarize(sample, sector="industrial")["published_depth_bins"][0]
        self.assertTrue(entry["suppressed"])

    def test_correct_publisher_dictionary_outcome_contracts(self) -> None:
        _dictionary_outcome_contract(make_dict("industrial"), "industrial")
        _dictionary_outcome_contract(make_dict("residential"), "residential")

    def test_wrong_outcome_dictionary_cannot_pass(self) -> None:
        with self.assertRaisesRegex(SourceStructureError, "coding"):
            _dictionary_outcome_contract(make_dict("industrial", valid=False), "industrial")

    def test_summary_rejects_malformed_direct_research_inputs(self) -> None:
        # Do not rely on an upstream source parser when this aggregator is
        # imported directly; otherwise invalid binary values could make a
        # published sample fraction exceed one or throw a math domain error.
        invalid = [
            ([(Decimal("NaN"), 1)], "outside-depth"),
            ([(Decimal("-0.1"), 0)], "outside-depth"),
            ([(Decimal("10.1"), 0)], "outside-depth"),
            ([("0.3", 1)], "outside-depth"),
            ([(Decimal("0.3"), True)], "binary"),
            ([(Decimal("0.3"), 2)], "binary"),
            ([(Decimal("0.3"), -1)], "binary"),
            ([(Decimal("0.3"), 1, 0)], "structure"),
            ([["0.3", 1]], "structure"),
        ]
        for sample, expected in invalid:
            with self.subTest(sample=sample), self.assertRaisesRegex(
                    SourceStructureError, expected):
                _summarize(sample, sector="residential")
        with self.assertRaisesRegex(SourceStructureError, "sector"):
            _summarize([(Decimal("0.5"), 1)], sector="unverified")
        valid = [(Decimal("0.2"), 1)] * 10 + [(Decimal("0.2"), 0)] * 10
        self.assertEqual(_summarize(valid, sector="industrial")[
                         "published_depth_bins"][0]["observed_sample_fraction"], 0.5)

    def test_bin_values_not_monotonicity_forced(self) -> None:
        pairs = ([(Decimal("0.3"), 1)] * 15 + [(Decimal("0.3"), 0)] * 5
               + [(Decimal("0.8"), 1)] * 5 + [(Decimal("0.8"), 0)] * 15)
        a, b = _summarize(pairs, sector="industrial")["published_depth_bins"][:2]
        self.assertGreater(a["observed_sample_fraction"], b["observed_sample_fraction"])


class PublicAggregateGateTests(unittest.TestCase):
    def setUp(self) -> None:
        industrial = _summarize(
            [(Decimal("0.3"), 1)] * 15 + [(Decimal("0.3"), 0)] * 5,
            sector="industrial",
        )
        self.report = _aggregate_report(industrial, _summarize([], sector="residential"))

    def test_existing_public_counts_can_be_recomputed_without_original_rows(self) -> None:
        # Only the already disclosed public n/yes pairs, not source microdata.
        public = {
            "industrial": (("0.2", 31, 26), ("0.8", 56, 45), ("1.5", 30, 25)),
            "residential": (("0.8", 49, 11), ("1.5", 48, 16)),
        }
        summaries = {}
        for sector, strata in public.items():
            synthetic_pairs = [(Decimal(depth), damage) for depth, n, yes in strata
                               for damage in [1] * yes + [0] * (n - yes)]
            summaries[sector] = _summarize(synthetic_pairs, sector=sector)
        report = _aggregate_report(summaries["industrial"], summaries["residential"])
        validate_aggregate_report(report)
        self.assertEqual(report["industrial"]["published_depth_bins"][0][
            "observed_sample_fraction"], 0.8387)
        self.assertEqual(report["residential"]["published_depth_bins"][2][
            "observed_sample_fraction"], 0.3333)

    def test_rejects_bad_rates_small_cells_extra_raw_fields_and_model_promotion(self) -> None:
        mutations = (
            (("not_admitted",), 1),
            (("not_admitted",), False),
            (("industrial", "raw_rows_or_coordinates_exported"), True),
            (("industrial", "published_depth_bins", 0, "observed_sample_fraction"), 0.9),
            (("industrial", "published_depth_bins", 0, "descriptive_wilson95_upper"), 0.1),
            (("industrial", "published_depth_bins", 0, "reported_damage_yes"), 2),
            (("industrial", "published_depth_bins", 0, "reported_damage_yes"), True),
            (("industrial", "published_depth_bins", 1, "reported_damage_yes"), 1),
            (("industrial", "published_depth_bins", 1, "coordinates"), [0, 0]),
            (("industrial", "published_depth_bins", 1, "outside_depth_m"), "[1,2)"),
        )
        for path, replacement in mutations:
            report = copy.deepcopy(self.report)
            obj = report
            for key in path[:-1]:
                obj = obj[key]
            obj[path[-1]] = replacement
            with self.subTest(path=path, replacement=replacement), self.assertRaises(
                (ValueError, SourceStructureError)
            ):
                validate_aggregate_report(report)

    def test_rejects_receipt_with_only_one_hidden_bin(self) -> None:
        report = copy.deepcopy(self.report)
        bins = report["industrial"]["published_depth_bins"]
        for i in (1, 2):
            bins[i] = dict(bins[0], outside_depth_m=DEPTH_BINS[i])
        with self.assertRaisesRegex(SourceStructureError, "complementary disclosure"):
            validate_aggregate_report(report)

    def test_rejects_total_disclosure_above_frozen_paired_limit(self) -> None:
        pairs = [(Decimal(depth), damage) for depth in ("0.1", "0.8", "1.5", "2.5")
                 for damage in [1] * 25 + [0] * 25]
        report = _aggregate_report(_summarize(pairs, sector="industrial"),
                                   self.report["residential"])
        with self.assertRaisesRegex(SourceStructureError, "exceeds source bounds"):
            validate_aggregate_report(report)

    def test_file_check_rejects_duplicate_fields_and_oversize(self) -> None:
        def check(value: bytes) -> None:
            with patch("pathlib.Path.is_file", return_value=True), patch(
                "pathlib.Path.open", return_value=io.BytesIO(value)
            ):
                from pathlib import Path
                _check_public_file(Path("receipt.json"))

        check(json.dumps(self.report).encode())
        with self.assertRaisesRegex(SourceStructureError, "Duplicate"):
            check(b'{"not_admitted":true,"not_admitted":false}')
        with self.assertRaisesRegex(SourceStructureError, "byte limit"):
            check(b" " * (64 * 1024 + 1))


    def test_public_cli_does_not_read_originals_or_echo_receipt(self) -> None:
        output = io.StringIO()
        with patch("sys.argv", ["marche", "--verify-aggregate-json", "receipt.json"]), patch(
            "pathlib.Path.is_file", return_value=True
        ), patch("pathlib.Path.open", return_value=io.BytesIO(json.dumps(self.report).encode())), patch(
            "research_runners.marche_2022_component_damage_depth_bands_v0._read_original",
            side_effect=AssertionError("original read attempted"),
        ), contextlib.redirect_stdout(output):
            self.assertEqual(main(), 0)
        self.assertEqual(json.loads(output.getvalue()), {
            "public_aggregate_consistent": True, "origin_attested": False, "model_admitted": False,
        })


if __name__ == "__main__":
    unittest.main()
