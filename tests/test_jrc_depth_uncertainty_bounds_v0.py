# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import unittest
from research_runners.jrc_depth_uncertainty_bounds_v0 import bounded_fraction

# Deliberately synthetic monotone knots, NOT the original JRC workbook.
KNOTS = tuple(zip((0.,.5,1.,1.5,2.,3.,4.,5.,6.),
                  (0.,.2,.4,.5,.6,.7,.8,.9,1.)))


class DepthUncertaintyBoundsTests(unittest.TestCase):
    def test_symmetric_interval_and_zero_uncertainty(self):
        self.assertEqual(bounded_fraction(KNOTS, .75, .25), (.2, .4))
        self.assertEqual(bounded_fraction(KNOTS, 0, 0), (0., 0.))

    def test_refuse_extrapolation_and_invalid_values(self):
        for depth, error in ((0,.1),(6,.1),(.5,-.1),
                             (.5,float("nan")),(float("inf"),0),
                             (.5,True),(.5,float("inf"))):
            with self.subTest(depth=depth,error=error), self.assertRaises(ValueError):
                bounded_fraction(KNOTS,depth,error)

    def test_zero_width_on_601_in_domain_depths(self):
        for i in range(601):
            low,high=bounded_fraction(KNOTS,i/100,0)
            self.assertAlmostEqual(low,high,places=13)
            self.assertGreaterEqual(low,0)
            self.assertLessEqual(high,1)


if __name__=="__main__":
    unittest.main()
