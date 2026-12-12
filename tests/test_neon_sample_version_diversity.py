# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline regression of the committed version-diversity query.

SQLite substitutes only PostgreSQL btrim() with trim(); fixture rows are
synthetic and do not establish original-byte or model-input coverage.
"""
import sqlite3
import unittest
from pathlib import Path

SQL = (Path(__file__).resolve().parents[1] / 'research_runners/sql'
       / 'neon_sample_version_diversity_readonly_20261212.sql')


def run_query(inventory, samples):
    sql = SQL.read_text(encoding='utf-8')
    assert sql.count('BEGIN READ ONLY;') == 1
    assert sql.count('ROLLBACK;') == 1
    sql = sql.split('BEGIN READ ONLY;', 1)[1].split('ROLLBACK;', 1)[0]
    sql = sql.replace('btrim(', 'trim(')
    with sqlite3.connect(':memory:') as db:
        db.row_factory = sqlite3.Row
        db.execute("ATTACH DATABASE ':memory:' AS research")
        db.execute('CREATE TABLE research.all_source_inventory_v0 (source_id TEXT)')
        db.execute('''CREATE TABLE research.source_sample_v0 (
            source_id TEXT, product_version TEXT, sample_kind TEXT,
            model_input_approved INTEGER, retrieved_at TEXT)''')
        db.executemany('INSERT INTO research.all_source_inventory_v0 VALUES (?)',
                       [(x,) for x in inventory])
        db.executemany('INSERT INTO research.source_sample_v0 VALUES (?,?,?,?,?)', samples)
        return {r['source_id']: dict(r) for r in db.execute(sql)}


def sample(source, version, kind='observed_values', approved=0, date='2026-12-11'):
    return source, version, kind, approved, date


class VersionDiversityTests(unittest.TestCase):
    def test_multiple_versions_are_review_not_stale_verdict(self):
        rows = run_query(['a'], [sample('a', 'v1'), sample('a', 'v2')])
        self.assertEqual(rows['a']['version_qc_state'], 'MULTIPLE_VERSION_LABELS_REVIEW')
        self.assertEqual(rows['a']['distinct_nonempty_version_labels'], 2)
        self.assertEqual(rows['a']['sample_rows'], 2)

    def test_missing_and_blank_labels_precede_multiple_version_labels(self):
        rows = run_query(['a'], [sample('a', 'v1'), sample('a', 'v2'),
                                 sample('a', '  '), sample('a', None)])
        self.assertEqual(rows['a']['version_qc_state'], 'MISSING_VERSION_LABEL_REVIEW')
        self.assertEqual(rows['a']['missing_version_rows'], 2)

    def test_orphan_precedes_other_review_states(self):
        rows = run_query([], [sample('orphan', 'v1'), sample('orphan', 'v2'),
                              sample('orphan', None)])
        self.assertEqual(rows['orphan']['version_qc_state'], 'ORPHAN_SOURCE_ID')
        self.assertEqual(rows['orphan']['inventory_matched'], 0)

    def test_duplicate_inventory_and_whitespace_version_are_not_conflict(self):
        rows = run_query(['a', 'a'], [sample('a', 'v1'), sample('a', ' v1 ')])
        self.assertEqual(rows, {})

    def test_sample_kinds_and_approval_do_not_override_version_review(self):
        rows = run_query(['a'], [sample('a', 'v1', 'public_metadata', 1),
                                 sample('a', 'v2', 'geospatial_preview')])
        self.assertEqual(rows['a']['metadata_rows'], 1)
        self.assertEqual(rows['a']['nonmetadata_rows'], 1)
        self.assertEqual(rows['a']['model_approved_rows'], 1)
        self.assertEqual(rows['a']['version_qc_state'], 'MULTIPLE_VERSION_LABELS_REVIEW')

    def test_empty_tables(self):
        self.assertEqual(run_query([], []), {})


if __name__ == '__main__':
    unittest.main()
