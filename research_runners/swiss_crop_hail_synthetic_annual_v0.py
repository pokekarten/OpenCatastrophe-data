# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic annual Monte Carlo; assumed frequency, not Swiss calibration."""
from bisect import bisect_right
from fractions import Fraction
from math import lcm
import argparse
import csv
import hashlib
import json
from pathlib import Path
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


def simulate(report, layers, *, years=10000, seed=94249765, slots=12, event_probability_bps=2500, include_tables=False):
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
    elt, ylt = [], []
    for year_id in range(1, years + 1):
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
        if include_tables:
            # Never export the internal zero-event validation dummy as an occurrence.
            for e in path['events'] if events else ():
                elt.append({'year_id': year_id, 'occurrence_id': f'SYNTH-{year_id}-{e["day"]}',
                            'synthetic_slot': e['day'], 'peril': 'hail', 'currency': 'CHF',
                            'insured_ct_exact': str(Fraction(**e['insured_ct'])),
                            'ceded_ct_exact': str(Fraction(**e['ceded_ct'])),
                            'net_ct_exact': str(Fraction(**e['net_ct'])),
                            'ri_premium_ct_exact': str(sum((Fraction(**l['incremental_ri_premium_ct'])
                                                            for l in e['layers']), Fraction()))})
            ylt.append({'year_id': year_id, 'world_probability_exact': str(Fraction(1, years)),
                        'physical_event_count': len(events),
                        'positive_insured_event_count': sum(e['realised_insured_ct'] > 0 for e in events),
                        'currency': 'CHF', 'insured_ct_exact': str(gross),
                        'ceded_ct_exact': str(ceded), 'net_ct_exact': str(net),
                        'largest_insured_ct_exact': str(gross_max), 'largest_net_ct_exact': str(net_max),
                        'ri_premium_ct_exact': str(premium)})
    result = {'schema_version': 'swiss-hail-synthetic-annual-v0', 'currency': 'CHF', 'unit': 'centime',
            'years': years, 'seed': seed, 'slots_per_year': slots, 'event_probability_bps': event_probability_bps,
            'expected_event_count_assumed': rational(Fraction(slots * event_probability_bps, 10000)),
            'simulated_event_count': event_count, 'zero_event_years': zero_event_years,
            'base_premium_per_year_ct': base, 'metrics': {k: summarize(v) for k, v in samples.items()},
            'synthetic_only': True, 'frequency_and_independence_assumed': True,
            'net_ep_excludes_premiums': True, 'annual_frequency_validated': False,
            'annual_ep_authorized': False, 'cat_model_admitted': False}
    if include_tables:
        result['ELT'] = elt
        result['YLT'] = ylt
    return result


ELT_FIELDS = ('year_id', 'occurrence_id', 'synthetic_slot', 'peril', 'currency',
              'insured_ct_exact', 'ceded_ct_exact', 'net_ct_exact', 'ri_premium_ct_exact')
YLT_FIELDS = ('year_id', 'world_probability_exact', 'physical_event_count',
              'positive_insured_event_count', 'currency', 'insured_ct_exact', 'ceded_ct_exact',
              'net_ct_exact', 'largest_insured_ct_exact', 'largest_net_ct_exact', 'ri_premium_ct_exact')


def export_demo(output, **kwargs):
    """Write new synthetic research tables with exact fractions and content hashes."""
    result = demo(include_tables=True, **kwargs)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    hashes, counts = {}, {}
    for key, fields in (('ELT', ELT_FIELDS), ('YLT', YLT_FIELDS)):
        rows = result.pop(key)
        path = output / (key + '.csv')
        with path.open('w', encoding='utf-8', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
        hashes[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
        counts[key] = len(rows)
    receipt = {'schema_version': 'swiss-hail-synthetic-loss-tables-v0',
               'simulation': result, 'output_sha256': hashes, 'row_counts': counts,
               'loss_stage': 'CEDANT_INSURED_PRE_REINSURANCE',
               'ceded_and_net_are_separate_columns': True,
               'occurrence_time_profile': 'synthetic_ordered_slot_not_calendar',
               'native_nextgen_import_verified': False,
               'oasis_or_openquake_provider_output': False,
               'cat_model_admitted': False}
    (output / 'receipt.json').write_text(json.dumps(receipt, sort_keys=True, indent=2) + '\n', encoding='utf-8')
    return receipt


def demo(**kwargs):
    from research_runners.swiss_crop_hail_synthetic_occurrence_xl_v0 import demo as occurrence_demo
    return simulate(occurrence_demo(), [
        {'attachment_ct': 1000000, 'limit_ct': 1500000, 'reinstatements': 1,
         'base_premium_ct': 300000, 'rate_bps': 10000},
        {'attachment_ct': 2500000, 'limit_ct': 2000000, 'reinstatements': 0,
         'base_premium_ct': 400000, 'rate_bps': 0},
    ], **kwargs)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, help='new directory for fictional ELT/YLT and receipt')
    args = parser.parse_args()
    print(json.dumps(export_demo(args.output_dir) if args.output_dir else demo(), sort_keys=True))
