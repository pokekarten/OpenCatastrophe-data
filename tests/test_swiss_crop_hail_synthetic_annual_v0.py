# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic annual simulation regression; no source observations."""
from fractions import Fraction
import unittest
from research_runners import swiss_crop_hail_synthetic_annual_v0 as subject
from research_runners.swiss_crop_hail_synthetic_occurrence_xl_v0 import demo


class SyntheticAnnualTests(unittest.TestCase):
    def layer(self):
        return {'attachment_ct': 1000000, 'limit_ct': 1500000, 'reinstatements': 1,
                'base_premium_ct': 300000, 'rate_bps': 10000}

    def test_seed_reproducibility_and_conservation(self):
        args = (demo(), [self.layer()])
        report = subject.simulate(*args, years=100, seed=17)
        self.assertEqual(report, subject.simulate(*args, years=100, seed=17))
        means = {k: Fraction(**v['mean_ct']) for k, v in report['metrics'].items()}
        self.assertEqual(means['gross_aep'], means['net_aep'] + means['ceded'])
        self.assertGreaterEqual(means['gross_aep'], means['gross_oep'])
        self.assertGreaterEqual(means['net_aep'], means['net_oep'])
        self.assertFalse(report['annual_ep_authorized'])

    def test_empty_years_and_treaty_validation(self):
        report = subject.simulate(demo(), [self.layer()], years=10, event_probability_bps=0)
        self.assertEqual(report['zero_event_years'], 10)
        self.assertEqual(report['simulated_event_count'], 0)
        self.assertTrue(all(Fraction(**v['mean_ct']) == 0 for v in report['metrics'].values()))
        self.assertEqual(report['base_premium_per_year_ct'], 300000)
        with self.assertRaises(ValueError):
            subject.simulate(demo(), [], years=10, event_probability_bps=0)

    def test_certainty_resets_capacity_each_year(self):
        report = demo()
        report['outcomes'] = [dict(report['outcomes'][-1], probability={'numerator': 1, 'denominator': 1})]
        annual = subject.simulate(report, [self.layer()], years=3, slots=3, event_probability_bps=10000)
        means = {k: Fraction(**v['mean_ct']) for k, v in annual['metrics'].items()}
        self.assertEqual(annual['simulated_event_count'], 9)
        self.assertEqual(means, {'gross_aep': 13500000, 'gross_oep': 4500000,
                                'net_aep': 10500000, 'net_oep': 4500000,
                                'ceded': 3000000, 'ri_premium': 300000})

    def test_empirical_quantile_ties_and_exceedance(self):
        points = subject.summarize(list(map(Fraction, [0, 0, 10, 10])))['points']
        self.assertEqual(points[0]['empirical_rank'], 2)
        self.assertEqual(Fraction(**points[0]['loss_ct']), 0)
        self.assertEqual(Fraction(**points[0]['strict_exceedance_probability']), Fraction(1, 2))
        self.assertEqual(Fraction(**points[-1]['strict_exceedance_probability']), 0)

    def test_invalid_frequency_and_probability_mass(self):
        for kwargs in ({'years': 0}, {'slots': 13}, {'event_probability_bps': 10001}, {'seed': True}):
            with self.assertRaises(ValueError):
                subject.simulate(demo(), [self.layer()], **kwargs)
        report = demo()
        report['outcomes'] = report['outcomes'][:-1]
        with self.assertRaisesRegex(ValueError, 'mass'):
            subject.simulate(report, [self.layer()], years=1)


if __name__ == '__main__':
    unittest.main()
