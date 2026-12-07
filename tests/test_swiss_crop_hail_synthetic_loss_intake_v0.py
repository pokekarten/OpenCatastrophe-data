# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Independent read-only reconciliation of synthetic loss exports."""
import csv
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from research_runners import swiss_crop_hail_synthetic_loss_intake_v0 as subject
from research_runners.swiss_crop_hail_synthetic_annual_v0 import export_demo


class SyntheticIntakeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'tables'
        self.receipt = export_demo(self.root, years=20, event_probability_bps=10000)

    def edit(self, filename, mutate, *, rehash=True):
        path = self.root / filename
        with path.open(newline='') as stream:
            reader = csv.DictReader(stream)
            fields, rows = reader.fieldnames, list(reader)
        mutate(rows)
        with path.open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
        if rehash:
            self.receipt['output_sha256'][filename] = hashlib.sha256(path.read_bytes()).hexdigest()
            (self.root / 'receipt.json').write_text(json.dumps(self.receipt))

    def test_roundtrip_and_read_only(self):
        before = {p.name: p.read_bytes() for p in self.root.iterdir()}
        result = subject.load_tables(self.root)
        self.assertEqual(result['events'], 240)
        self.assertEqual(result['years'], 20)
        self.assertEqual(result['annual_probability_exact'], '1')
        self.assertEqual(result['metrics'], self.receipt['simulation']['metrics'])
        self.assertFalse(result['native_nextgen_import_verified'])
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.root.iterdir()})

    def test_all_empty_years(self):
        empty = self.root.parent / 'empty'
        export_demo(empty, years=4, event_probability_bps=0)
        result = subject.load_tables(empty)
        self.assertEqual((result['events'], result['zero_event_years'], result['zero_insured_years']), (0, 4, 4))

    def test_hash_mismatch(self):
        self.edit('ELT.csv', lambda rows: rows.pop(), rehash=False)
        with self.assertRaisesRegex(ValueError, 'SHA256'):
            subject.load_tables(self.root)

    def test_rehashed_loss_mutation(self):
        self.edit('YLT.csv', lambda rows: rows[0].update(net_ct_exact='1'))
        with self.assertRaisesRegex(ValueError, 'loss reconciliation'):
            subject.load_tables(self.root)

    def test_rehashed_weight_mutation(self):
        self.edit('YLT.csv', lambda rows: rows[0].update(world_probability_exact='1/19'))
        with self.assertRaisesRegex(ValueError, 'world weight'):
            subject.load_tables(self.root)

    def test_duplicate_event(self):
        self.edit('ELT.csv', lambda rows: rows.insert(1, dict(rows[0])))
        with self.assertRaisesRegex(ValueError, 'duplicate or unordered'):
            subject.load_tables(self.root)

    def test_receipt_summary_tampering(self):
        self.receipt['simulation']['metrics']['net_oep']['mean_ct']['numerator'] += 1
        (self.root / 'receipt.json').write_text(json.dumps(self.receipt))
        with self.assertRaisesRegex(ValueError, 'summary metric'):
            subject.load_tables(self.root)


if __name__ == '__main__':
    unittest.main()
