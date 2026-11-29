# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Read and reconcile fictional CHF loss tables; not a native NextGen adapter."""
import argparse
import csv
from fractions import Fraction
import hashlib
import io
import json
from pathlib import Path

from research_runners.swiss_crop_hail_synthetic_annual_v0 import ELT_FIELDS, YLT_FIELDS, LEVELS_BPS

AMOUNTS = ('insured_ct_exact', 'ceded_ct_exact', 'net_ct_exact', 'ri_premium_ct_exact')
METRICS = ('gross_aep', 'net_aep', 'ceded', 'ri_premium', 'gross_oep', 'net_oep')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique_object(items):
    result = {}
    for key, value in items:
        require(key not in result, 'duplicate receipt key')
        result[key] = value
    return result


def read_bounded(path, limit):
    require(path.is_file() and not path.is_symlink(), 'regular input file required')
    with path.open('rb') as stream:
        raw = stream.read(limit + 1)
    require(len(raw) <= limit, 'input byte budget exceeded')
    return raw


def exact(text):
    require(type(text) is str and 0 < len(text) <= 64, 'invalid exact fraction')
    value = Fraction(text)
    require(str(value) == text and 0 <= value <= 12 * 10**12, 'noncanonical or out-of-range fraction')
    return value


def number(text, maximum):
    value = exact(text)
    require(value.denominator == 1 and value <= maximum, 'invalid integer field')
    return int(value)


def table(root, name, fields, receipt, maximum):
    raw = read_bounded(root / name, 32_000_000)
    require(hashlib.sha256(raw).hexdigest() == receipt['output_sha256'][name], 'table SHA256 mismatch')
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8'), newline=''), strict=True)
    require(reader.fieldnames == list(fields), 'unexpected CSV header')
    for i, row in enumerate(reader, 1):
        require(i <= maximum and set(row) == set(fields) and all(v is not None for v in row.values()),
                'invalid or excessive table rows')
        yield row


def check_metrics(values, declared):
    """Independent order-statistic and strict-tail calculation, without RNG."""
    ordered = sorted(values)
    n = len(ordered)
    def rat(x):
        return {'numerator': x.numerator, 'denominator': x.denominator}
    points = []
    for level in LEVELS_BPS:
        rank = (level * n + 9999) // 10000
        loss = ordered[rank - 1]
        points.append({'cdf_level_bps': level, 'empirical_rank': rank, 'loss_ct': rat(loss),
                       'strict_exceedance_probability': rat(Fraction(sum(v > loss for v in ordered), n))})
    require(declared == {'mean_ct': rat(sum(ordered, Fraction()) / n), 'points': points},
            'annual summary metric mismatch')


def load_tables(root):
    root = Path(root)
    receipt = json.loads(read_bounded(root / 'receipt.json', 100_000), object_pairs_hook=unique_object)
    require(receipt.get('schema_version') == 'swiss-hail-synthetic-loss-tables-v0'
            and receipt.get('loss_stage') == 'CEDANT_INSURED_PRE_REINSURANCE'
            and receipt.get('occurrence_time_profile') == 'synthetic_ordered_slot_not_calendar'
            and receipt.get('ceded_and_net_are_separate_columns') is True
            and all(receipt.get(k) is False for k in ('cat_model_admitted', 'native_nextgen_import_verified',
                                                      'oasis_or_openquake_provider_output')),
            'unsupported synthetic receipt')
    sim = receipt['simulation']
    require(sim.get('schema_version') == 'swiss-hail-synthetic-annual-v0' and sim.get('currency') == 'CHF'
            and sim.get('unit') == 'centime' and sim.get('synthetic_only') is True
            and sim.get('net_ep_excludes_premiums') is True
            and all(sim.get(k) is False for k in ('annual_frequency_validated', 'annual_ep_authorized',
                                                  'cat_model_admitted')), 'unsupported simulation scope')
    n, slots = sim['years'], sim['slots_per_year']
    require(type(n) is int and 1 <= n <= 10000 and type(slots) is int and 1 <= slots <= 12,
            'unsupported year or slot count')
    require(set(receipt['output_sha256']) == {'ELT.csv', 'YLT.csv'}, 'unexpected receipt files')
    events = [[] for _ in range(n)]
    previous = (0, 0)
    count = 0
    for row in table(root, 'ELT.csv', ELT_FIELDS, receipt, n * slots):
        y, slot = number(row['year_id'], n), number(row['synthetic_slot'], slots)
        require(y > 0 and slot > 0 and (y, slot) > previous, 'duplicate or unordered occurrence')
        previous = (y, slot)
        require(row['occurrence_id'] == f'SYNTH-{y}-{slot}' and row['currency'] == 'CHF'
                and row['peril'] == 'hail', 'invalid occurrence identity or currency')
        il, ceded, net, premium = map(lambda k: exact(row[k]), AMOUNTS)
        require(il == ceded + net and il <= 10**12, 'event loss conservation failed')
        events[y - 1].append((il, ceded, net, premium))
        count += 1
    samples = {key: [] for key in METRICS}
    empty = zero = positive = 0
    weights = Fraction()
    year_count = 0
    for year_count, row in enumerate(table(root, 'YLT.csv', YLT_FIELDS, receipt, n), 1):
        require(number(row['year_id'], n) == year_count and row['currency'] == 'CHF', 'missing or unordered year')
        weight = exact(row['world_probability_exact'])
        require(weight == Fraction(1, n), 'incorrect annual world weight')
        weights += weight
        losses = events[year_count - 1]
        pos = sum(e[0] > 0 for e in losses)
        require(number(row['physical_event_count'], slots) == len(losses)
                and number(row['positive_insured_event_count'], slots) == pos, 'event count mismatch')
        totals = tuple(sum((e[i] for e in losses), Fraction()) for i in range(4))
        maxima = tuple(max((e[i] for e in losses), default=Fraction()) for i in (0, 2))
        require(totals == tuple(exact(row[k]) for k in AMOUNTS)
                and maxima == tuple(exact(row[k]) for k in ('largest_insured_ct_exact', 'largest_net_ct_exact')),
                'ELT/YLT loss reconciliation failed')
        empty += not losses
        zero += totals[0] == 0
        positive += pos
        il, ceded, net, premium = totals
        for key, value in zip(METRICS, (il, net, ceded, premium, *maxima)):
            samples[key].append(value)
    require(year_count == n and weights == 1 and receipt['row_counts'] == {'ELT': count, 'YLT': n}
            and sim['simulated_event_count'] == count and sim['zero_event_years'] == empty,
            'incomplete annual measure or receipt counts')
    require(set(sim['metrics']) == set(METRICS), 'missing summary metric')
    for key in METRICS:
        check_metrics(samples[key], sim['metrics'][key])
    return {'status': 'PASS_EXACT_SYNTHETIC_CHF_RECONCILIATION', 'years': n, 'events': count,
            'zero_event_years': empty, 'zero_insured_years': zero, 'positive_insured_events': positive,
            'currency': 'CHF', 'unit': 'centime', 'annual_probability_exact': str(weights),
            'metrics': sim['metrics'], 'source_authenticity_proven': False,
            'native_nextgen_import_verified': False, 'cat_model_admitted': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    args = parser.parse_args()
    print(json.dumps(load_tables(args.directory), sort_keys=True))
