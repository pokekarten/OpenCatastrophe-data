# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import json
import random
import tempfile
import unittest
from unittest.mock import patch
from decimal import Decimal as D, localcontext
from pathlib import Path
from research_runners.ciara2020_nrw10k_schwierz_aggregate_bounds_v0 import (
    bounds, damage_ratio, LO, HI, MEAN, TIV, EPS, write_result, main,
)


class ModelTests(unittest.TestCase):

    def test_cli_export_rounds_bounds_outward(self):
        # Stub only the independently tested archive intake. The CLI uses
        # pinned original aggregate inputs and produces the real receipt.
        with tempfile.TemporaryDirectory() as td:
            output = Path(td) / "bounds.json"
            with patch("sys.argv", ["runner", "synthetic.zip", str(output)]), patch(
                "research_runners.ciara2020_nrw10k_schwierz_aggregate_bounds_v0.read_exposure",
                return_value=(b"synthetic", {"cell": 10000}, {"cell": TIV}),
            ), patch("builtins.print"):
                main()
            observed = json.loads(output.read_bytes())["conditional_expected_physical_loss_bounds_eur"]
        with localcontext() as ctx:
            ctx.prec = 45
            lower, upper = bounds(TIV, LO - EPS, HI + EPS, MEAN - EPS, MEAN + EPS)
            for multiplier, row in observed.items():
                k = D(multiplier)
                self.assertLessEqual(D(row["lower"]), lower * k)
                self.assertGreaterEqual(D(row["upper"]), upper * k)

    def test_jensen_secant_random_mixtures(self):
        rng = random.Random(94249765)
        with localcontext() as c:
            c.prec = 45
            for _ in range(1000):
                v = [LO + (HI - LO) * D(rng.randrange(10001)) / 10000 for i in range(12)]
                w = [D(rng.randrange(1, 100000)) for i in v]
                total = sum(w)
                mean = sum(a * b for a, b in zip(v, w)) / total
                actual = sum(damage_ratio(a) * b for a, b in zip(v, w))
                low, high = bounds(total, LO, HI, mean, mean)
                self.assertLessEqual(low, actual)
                self.assertLessEqual(actual, high)

    def test_endpoints(self):
        self.assertEqual(damage_ratio(D(30)), D('.00676') * D('.00177515'))
        self.assertEqual(damage_ratio(D(35)), D('.03921') * D('.00367253'))

    def test_bound_malformed_support(self):
        with self.assertRaises(ValueError):
            bounds(TIV, LO, HI, HI + EPS, HI + EPS)
        with self.assertRaises(ValueError):
            bounds(TIV, LO, LO, LO, LO)
        with self.assertRaises(ValueError):
            bounds(0, LO, HI, MEAN, MEAN)

    def test_unsupported_vulnerability_interval(self):
        with self.assertRaises(ValueError):
            damage_ratio(D(36))

    def test_rounding(self):
        lo, hi = bounds(TIV, LO - EPS, HI + EPS, MEAN - EPS, MEAN + EPS)
        self.assertAlmostEqual(float(lo), 204908.184, places=2)
        self.assertAlmostEqual(float(hi), 250651.548, places=2)

    def test_output_never_follows_symlink_or_replaces_existing_file(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            existing = root / 'existing.json'
            existing.write_text('keep', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'fresh path'):
                write_result(existing, {'status': 'test'})
            self.assertEqual(existing.read_text(encoding='utf-8'), 'keep')

            link = root / 'linked.json'
            link.symlink_to(existing)
            with self.assertRaisesRegex(ValueError, 'fresh path'):
                write_result(link, {'status': 'test'})
            self.assertEqual(existing.read_text(encoding='utf-8'), 'keep')

            fresh = root / 'fresh.json'
            write_result(fresh, {'status': 'test'})
            self.assertEqual(fresh.read_text(encoding='utf-8'), '{\n  "status": "test"\n}\n')


if __name__ == '__main__':
    unittest.main()
