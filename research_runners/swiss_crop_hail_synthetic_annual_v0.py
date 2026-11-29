# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic annual Monte Carlo; assumed frequency, not Swiss calibration."""
from bisect import bisect_right
from fractions import Fraction
from math import lcm
import json
import random

from research_runners.swiss_crop_hail_synthetic_loss_bridge_v0 import integer, rational
from research_runners.swiss_crop_hail_synthetic_tower_path_v0 import choose_outcome, tower_path

LEVELS_BPS = (5000, 9000, 9500, 9900, 9950)


def distribution(report):
    rows = report['outcomes']
    if not 1 <= len(rows) <= 4096:
        raise ValueError('bounded synthetic occurrence distribution required')
    losses, masses = [], []
    for i, row in enumerate(rows):
        losses.append(choose_outcome(report, i))
        mass = Fraction(**row['probability'])
        if not 0 < mass <= 1:
            raise ValueError('invalid occurrence probability')
        masses.append(mass)
    if sum(masses) != 1:
        raise ValueError('occurrence probability mass must sum to one')
    denom = lcm(*(m.denominator for m in masses))
    cumulative, total = [], 0
    for mass in masses:
        total += int(mass * denom)
        cumulative.append(total)
    return losses, cumulative, denom


def summarize(values):
    ordered = sorted(values)
    n = len(ordered)
    points = []
    for bps in LEVELS_BPS:
        rank = (bps * n + 9999) // 10000
        loss = ordered[rank - 1]
        points.append({'cdf_level_bps': bps, 'empirical_rank': rank,
                       'loss_ct': rational(loss),
                       'strict_exceedance_probability': rational(Fraction(n - bisect_right(ordered, loss), n))})
    return {'mean_ct': rational(sum(ordered) / n), 'points': points}


def simulate(report, layers, *, years=10000, seed=94249765, slots=12, event_probability_bps=2500):
    """Independent Bernoulli event slots and iid fictional occurrence outcomes.

    Annual capacity resets each year; empty years count as zero loss. Net EP
    excludes all premiums, which are reported separately. No annual CAT admission.
    """
    integer(years, 'years', 10000)
    integer(seed, 'seed', 2**64 - 1)
    integer(slots, 'event slots', 12)
    integer(event_probability_bps, 'event probability', 10000)
    if not years or not slots:
        raise ValueError('positive years and slots required')
    losses, cumulative, denom = distribution(report)
    # Validate treaty even when no events occur; zero loss consumes no capacity.
    empty = tower_path([{'day': 1, 'realised_insured_ct': 0}], layers)
    base = empty['base_premium_ct']
    rng = random.Random(seed)
    samples = {key: [] for key in ('gross_aep', 'gross_oep', 'net_aep', 'net_oep', 'ceded', 'ri_premium')}
    event_count = zero_event_years = 0
    for _ in range(years):
        events = []
        for day in range(1, slots + 1):
            if rng.randrange(10000) < event_probability_bps:
                loss = losses[bisect_right(cumulative, rng.randrange(denom))]
                events.append({'day': day, 'realised_insured_ct': loss})
        event_count += len(events)
        zero_event_years += not events
        path = tower_path(events, layers) if events else empty
        gross, net, ceded, premium = (Fraction(**path[k]) for k in ('insured_ct', 'net_ct', 'ceded_ct', 'ri_premium_ct'))
        gross_max = max((Fraction(**e['insured_ct']) for e in path['events']), default=Fraction(0))
        net_max = max((Fraction(**e['net_ct']) for e in path['events']), default=Fraction(0))
        if gross != net + ceded or not 0 <= net_max <= min(net, gross_max) or gross_max > gross:
            raise AssertionError('annual loss conservation')
        for key, value in zip(samples, (gross, gross_max, net, net_max, ceded, premium)):
            samples[key].append(value)
    return {'schema_version': 'swiss-hail-synthetic-annual-v0', 'currency': 'CHF', 'unit': 'centime',
            'years': years, 'seed': seed, 'slots_per_year': slots, 'event_probability_bps': event_probability_bps,
            'expected_event_count_assumed': rational(Fraction(slots * event_probability_bps, 10000)),
            'simulated_event_count': event_count, 'zero_event_years': zero_event_years,
            'base_premium_per_year_ct': base, 'metrics': {k: summarize(v) for k, v in samples.items()},
            'synthetic_only': True, 'frequency_and_independence_assumed': True,
            'net_ep_excludes_premiums': True, 'annual_frequency_validated': False,
            'annual_ep_authorized': False, 'cat_model_admitted': False}


def demo():
    from research_runners.swiss_crop_hail_synthetic_occurrence_xl_v0 import demo as occurrence_demo
    return simulate(occurrence_demo(), [
        {'attachment_ct': 1000000, 'limit_ct': 1500000, 'reinstatements': 1,
         'base_premium_ct': 300000, 'rate_bps': 10000},
        {'attachment_ct': 2500000, 'limit_ct': 2000000, 'reinstatements': 0,
         'base_premium_ct': 400000, 'rate_bps': 0},
    ])


if __name__ == '__main__':
    print(json.dumps(demo(), sort_keys=True))
