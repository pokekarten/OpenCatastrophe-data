# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Synthetic ELT/YLT checks; exact arithmetic and no provider data."""
from collections import defaultdict
import csv
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from research_runners import swiss_crop_hail_synthetic_annual_v0 as subject


class SyntheticLossTablesTests(unittest.TestCase):
    def reconcile(self, elt, ylt, report):
        rows = defaultdict(list)
        seen = set()
        for event in elt:
            year = int(event['year_id'])
            slot = int(event['synthetic_slot'])
            self.assertEqual(event['occurrence_id'], f'SYNTH-{year}-{slot}')
            self.assertNotIn((year, slot), seen)
            seen.add((year, slot))
            self.assertEqual(event['currency'], 'CHF')
            self.assertEqual(event['peril'], 'hail')
            self.assertEqual(Fraction(event['insured_ct_exact']),
                             Fraction(event['ceded_ct_exact']) + Fraction(event['net_ct_exact']))
            rows[year].append(event)
        self.assertEqual([int(y['year_id']) for y in ylt], list(range(1, report['years'] + 1)))
        self.assertEqual(sum(Fraction(y['world_probability_exact']) for y in ylt), 1)
        self.assertEqual(len(elt), report['simulated_event_count'])
        self.assertEqual(sum(not int(y['physical_event_count']) for y in ylt), report['zero_event_years'])
        samples = defaultdict(list)
        for year in ylt:
            self.assertEqual(year['currency'], 'CHF')
            events = rows.pop(int(year['year_id']), [])
            self.assertEqual(int(year['physical_event_count']), len(events))
            self.assertEqual(int(year['positive_insured_event_count']),
                             sum(Fraction(e['insured_ct_exact']) > 0 for e in events))
            self.assertEqual([int(e['synthetic_slot']) for e in events],
                             sorted(int(e['synthetic_slot']) for e in events))
            for k, metric in (('insured_ct_exact', 'gross_aep'), ('net_ct_exact', 'net_aep'),
                              ('ceded_ct_exact', 'ceded'), ('ri_premium_ct_exact', 'ri_premium')):
                value = Fraction(year[k])
                self.assertEqual(value, sum(Fraction(e[k]) for e in events))
                samples[metric].append(value)
            for k, metric, yk in (('insured_ct_exact', 'gross_oep', 'largest_insured_ct_exact'),
                                  ('net_ct_exact', 'net_oep', 'largest_net_ct_exact')):
                value = Fraction(year[yk])
                self.assertEqual(value, max((Fraction(e[k]) for e in events), default=0))
                samples[metric].append(value)
        self.assertFalse(rows)
        self.assertEqual({k: subject.summarize(v) for k, v in samples.items()}, report['metrics'])

    def test_tables_preserve_seeded_simulation_and_zero_loss_events(self):
        kwargs = dict(years=100, seed=94249765)
        report = subject.demo(include_tables=True, **kwargs)
        self.assertTrue(any(Fraction(e['insured_ct_exact']) == 0 for e in report['ELT']))
        self.assertGreater(report['zero_event_years'], 0)
        self.reconcile(report.pop('ELT'), report.pop('YLT'), report)
        self.assertEqual(report, subject.demo(**kwargs))

    def test_zero_event_export_keeps_all_worlds_and_empty_elt_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'tables'
            receipt = subject.export_demo(output, years=3, event_probability_bps=0)
            self.assertEqual(receipt['row_counts'], {'ELT': 0, 'YLT': 3})
            with (output / 'ELT.csv').open() as f:
                self.assertEqual(list(csv.reader(f)), [list(subject.ELT_FIELDS)])
            self.assertFalse(receipt['native_nextgen_import_verified'])
            with self.assertRaises(FileExistsError):
                subject.export_demo(output, years=3)

    def test_csv_hashes_and_roundtrip_reconcile(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'tables'
            receipt = subject.export_demo(output, years=40)
            self.assertEqual(json.loads((output / 'receipt.json').read_text()), receipt)
            tables = {}
            for name in ('ELT', 'YLT'):
                path = output / (name + '.csv')
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), receipt['output_sha256'][path.name])
                with path.open() as f:
                    tables[name] = list(csv.DictReader(f))
            self.reconcile(tables['ELT'], tables['YLT'], receipt['simulation'])
            self.assertEqual(receipt['loss_stage'], 'CEDANT_INSURED_PRE_REINSURANCE')
            self.assertEqual(receipt['occurrence_time_profile'], 'synthetic_ordered_slot_not_calendar')


if __name__ == '__main__':
    unittest.main()
