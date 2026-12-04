# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0

from contextlib import redirect_stdout, redirect_stderr
import hashlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from xml.sax.saxutils import escape
import zipfile

from research_runners import jrc_huizinga_europe_residential_v0 as curve


def fixture(region="EUROPE", unit="m", formula="", duplicate="", final="1", target=None, interior_depth=2):
    labels = ["Damage\nclass", f"Flood depth,\n[{unit}]", "Damage function", region,
              "Residential buildings", "Commercial buildings"]

    def cell(ref, literal, kind="", extra=""):
        return f'<c r="{ref}"{kind}>{extra}<v>{literal}</v></c>'

    tab = '<row r="2">' + "".join(cell(f"{col}2", i, ' t="s"') for i, col in enumerate("ABC")) + "</row>"
    tab += '<row r="3">' + cell("C3", 3, ' t="s"') + "</row>"
    for i, depth in enumerate([0, .5, 1, 1.5, interior_depth, 3, 4, 5, 6], 4):
        tab += f'<row r="{i}">'
        if i == 4:
            tab += cell("A4", 4, ' t="s"')
        tab += cell(f"B{i}", depth)
        tab += cell(f"C{i}", final if i == 12 else (i-4)/8, extra=formula if i == 5 else "")
        if i == 5:
            tab += duplicate
        tab += "</row>"
    tab += '<row r="13">' + cell("A13", 5, ' t="s"') + "</row>"
    main = curve.BOOK[1:-1]
    rel, pkg = curve.REL[1:-1], curve.PKG[1:-1]
    if target is None:
        target = 'Target="worksheets/sheet3.xml"'
    members = {
        "xl/workbook.xml": f'<workbook xmlns="{main}" xmlns:r="{rel}"><sheets>'
        '<sheet name="Damage functions" r:id="rId3"/></sheets></workbook>',
        "xl/_rels/workbook.xml.rels": f'<Relationships xmlns="{pkg}">'
        f'<Relationship Id="rId3" Type="{rel}/worksheet" {target}/></Relationships>',
        "xl/sharedStrings.xml": f'<sst xmlns="{main}">'
        + "".join(f"<si><t>{escape(t)}</t></si>" for t in labels) + "</sst>",
        "xl/worksheets/sheet3.xml": f'<worksheet xmlns="{main}"><sheetData>{tab}</sheetData></worksheet>',
    }
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name, value in members.items():
            z.writestr(name, value)
    return out.getvalue()


class ReferenceCurveTests(unittest.TestCase):
    def parse(self, **kw):
        raw = fixture(**kw)
        with patch.object(curve, "XLSX_SIZE", len(raw)), patch.object(
                curve, "XLSX_SHA", hashlib.sha256(raw).hexdigest()):
            return curve.read_original(raw)

    def test_numeric_literal_curve_and_interpolation(self):
        points = self.parse()
        self.assertEqual(len(points), 9)
        self.assertEqual(curve.interpolate(points, 0), 0)
        self.assertEqual(curve.interpolate(points, .75), .1875)
        self.assertEqual(curve.interpolate(points, 6), 1)
        for outside in (-.001, 6.001, float("nan"), float("inf")):
            with self.subTest(outside=outside), self.assertRaises(ValueError):
                curve.interpolate(points, outside)

    def test_invalid_workbook_identity_rejected_before_parse(self):
        for raw in (b"<html>", b"0"*curve.XLSX_SIZE):
            with self.assertRaisesRegex(ValueError, "byte identity"):
                curve.read_original(raw)

    def test_other_region_unit_formula_or_external_url_rejected(self):
        for kw in ({"region": "GLOBAL"}, {"unit": "ft"}, {"formula": "<f>0.125</f>"},
                   {"duplicate": '<c r="C5"><v>0.2</v></c>'}, {"final": "NaN"},
                   {"target": 'Target="worksheets/sheet3.xml" TargetMode="External"'}):
            with self.subTest(**kw), self.assertRaises(ValueError):
                self.parse(**kw)

    def test_nonmonotonic_output_not_a_valid_prior(self):
        points = list(self.parse())
        points[4] = (points[4][0], points[3][1] / 2)
        with self.assertRaisesRegex(ValueError, "nondecreasing"):
            curve.checked_knots(points)

    def test_synthetic_model_depth_batch(self):
        points = self.parse()
        result = curve.evaluate_model_depths(points, [
            {"asset_id": "synthetic-a", "depth": .75, "unit": "m"},
            {"asset_id": "synthetic-b", "depth": 0, "unit": "m"},
        ])
        self.assertEqual([x["asset_id"] for x in result["records"]],
                         ["synthetic-a", "synthetic-b"])
        self.assertEqual([x["fraction_of_reference_max_damage"] for x in result["records"]],
                         [.1875, 0])
        self.assertFalse(result["model_input_admitted"])
        self.assertFalse(result["maximum_damage_value_loaded"])

    def test_model_depth_batch_fails_closed(self):
        points = self.parse()
        base = {"asset_id": "synthetic-a", "depth": .75, "unit": "m"}
        for change in ({"unit": "ft"}, {"depth": None}, {"depth": True},
                       {"depth": float("nan")}, {"depth": 7}, {"asset_id": ""}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                curve.evaluate_model_depths(points, [dict(base, **change)])
        for records in ([], [base, base], [{"asset_id": "x", "depth": 0}]):
            with self.subTest(records=records), self.assertRaises(ValueError):
                curve.evaluate_model_depths(points, records)

    def test_extreme_numeric_depth_rejected_as_value_error(self):
        points = self.parse()
        for depth in (10**1000, -10**1000, True, None, "1",
                      float("nan"), float("inf"), -float("inf")):
            with self.subTest(depth=depth):
                with self.assertRaises(ValueError):
                    curve.interpolate(points, depth)
                with self.assertRaises(ValueError):
                    curve.evaluate_model_depths(points, [
                        {"asset_id": "synthetic-a", "depth": depth, "unit": "m"}])

    def test_whitespace_padded_asset_identity_rejected(self):
        points = self.parse()
        base = {"asset_id": "synthetic-a", "depth": .75, "unit": "m"}
        for identifier in (" synthetic-a", "synthetic-a ", "\tsynthetic-a", "synthetic-a\n"):
            with self.subTest(identifier=identifier), self.assertRaises(ValueError):
                curve.evaluate_model_depths(points, [base, dict(base, asset_id=identifier)])

    def test_batch_replay_checks_all_three_reference_values(self):
        points = list(self.parse())
        # Synthetic positive control, not the original workbook.
        points[1] = (.5, .25)
        points[2] = (1, .4)
        points[3] = (1.5, .45)
        result = curve.replay_reference_batch(points)
        self.assertEqual(len(result["records"]), 3)
        self.assertAlmostEqual(result["records"][1]["fraction_of_reference_max_damage"], .325)
        self.assertFalse(result["model_input_admitted"])
        self.assertFalse(result["maximum_damage_value_loaded"])

    def test_batch_replay_rejects_mismatched_reference_fraction(self):
        with self.assertRaisesRegex(ValueError, "batch replay differs"):
            curve.replay_reference_batch(self.parse())


    def test_increasing_but_shifted_workbook_depth_grid_rejected(self):
        with self.assertRaisesRegex(ValueError, "reviewed metre grid"):
            self.parse(interior_depth=2.5)

    def test_batch_refuses_shifted_grid_before_producing_fractions(self):
        points = list(self.parse())
        points[4] = (2.5, points[4][1])
        with self.assertRaisesRegex(ValueError, "reviewed metre grid"):
            curve.evaluate_model_depths(points, [
                {"asset_id": "synthetic-at-reviewed-knot", "depth": 2, "unit": "m"}])

    def test_boolean_knots_are_not_numeric_curve_values(self):
        for index, replacement in ((0, (False, 0.0)), (0, (0.0, False)), (-1, (6.0, True))):
            points = list(self.parse())
            points[index] = replacement
            with self.subTest(replacement=replacement), self.assertRaises(ValueError):
                curve.checked_knots(points)

    @staticmethod
    def batch(**changes):
        return json.dumps(dict({
            "schema": curve.BATCH_SCHEMA,
            "asset_class": "residential_buildings",
            "depth_reference": curve.DEPTH_REFERENCE,
            "records": [
                {"asset_id": "fictional-dry", "depth": 0, "unit": "m"},
                {"asset_id": "fictional-wet", "depth": .75, "unit": "m"},
            ],
        }, **changes)).encode()

    def test_batch_json_binds_datum_as_research_and_source_bytes(self):
        raw = self.batch()
        out = curve.evaluate_json_depth_batch(self.parse(), raw)
        self.assertEqual(out["input_sha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual(out["depth_reference"], curve.DEPTH_REFERENCE)
        self.assertTrue(out["research_only"])
        self.assertFalse(out["model_input_admitted"])
        self.assertEqual([x["fraction_of_reference_max_damage"] for x in out["records"]], [0, .1875])

    def test_batch_json_rejects_unreviewed_datum_occupancy_and_schema(self):
        for changes in ({"depth_reference": "navd88_water_surface_elevation"},
                        {"depth_reference": None}, {"asset_class": "commercial_buildings"},
                        {"schema": "unreviewed"}, {"maximum_damage": 1000}, {"records": []}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                curve.evaluate_json_depth_batch(self.parse(), self.batch(**changes))

    def test_batch_json_rejects_invalid_utf8_as_value_error(self):
        with self.assertRaisesRegex(ValueError, "UTF-8 JSON"):
            curve.evaluate_json_depth_batch(self.parse(), bytes([0xff]))

    def test_batch_json_rejects_ambiguous_values_and_over_budget(self):
        raw = self.batch()
        for bad in (raw.replace(b'"depth": 0', b'"depth": 0, "depth": 1'),
                    raw.replace(b'"depth": 0', b'"depth": NaN'),
                    raw.replace(b'"depth": 0', b'"depth": 1e999'),
                    raw.replace(b'"depth": 0', b'"depth": null'),
                    raw.replace(b'"unit": "m"', b'"unit": "ft"'),
                    b'['*2000+b']'*2000, b' '* (curve.BATCH_BYTE_LIMIT+1)):
            with self.assertRaises(ValueError):
                curve.evaluate_json_depth_batch(self.parse(), bad)
        with patch.object(curve, "BATCH_RECORD_LIMIT", 1), self.assertRaisesRegex(ValueError, "records"):
            curve.evaluate_json_depth_batch(self.parse(), raw)

    def test_depth_batch_entrypoint_output_and_no_partial_result(self):
        with TemporaryDirectory() as tmp:
            workbook, batch = (Path(tmp)/name for name in ("fixture.xlsx", "depths.json"))
            raw = fixture()
            workbook.write_bytes(raw)
            batch.write_bytes(self.batch())
            with patch.object(curve, "XLSX_SIZE", len(raw)), patch.object(
                    curve, "XLSX_SHA", hashlib.sha256(raw).hexdigest()), patch(
                    "sys.argv", ["test", "--workbook", str(workbook), "--depth-batch", str(batch)]):
                with redirect_stdout(io.StringIO()) as out:
                    curve.main()
                self.assertEqual(len(json.loads(out.getvalue())["depth_batch"]["records"]), 2)
                batch.write_bytes(self.batch(depth_reference="water_surface_elevation"))
                with redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                    curve.main()
                self.assertEqual(out.getvalue(), "")
