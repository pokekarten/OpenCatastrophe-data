# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import random
import unittest
from decimal import Decimal as D, localcontext
from research_runners.ciara2020_nrw10k_schwierz_aggregate_bounds_v0 import bounds, damage_ratio, LO, HI, MEAN, TIV, EPS


class ModelTests(unittest.TestCase):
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

    def test_unsupported_vulnerability_interval(self):
        with self.assertRaises(ValueError):
            damage_ratio(D(36))

    def test_rounding(self):
        lo, hi = bounds(TIV, LO - EPS, HI + EPS, MEAN - EPS, MEAN + EPS)
        self.assertAlmostEqual(float(lo), 204908.184, places=2)
        self.assertAlmostEqual(float(hi), 250651.548, places=2)


if __name__ == '__main__':
    unittest.main()
