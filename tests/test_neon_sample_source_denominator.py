# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Exercise the actual coverage SELECT offline, not a second implementation.

SQLite substitutes only the PostgreSQL array-cardinality expression. Fixtures are
synthetic audit rows, not original data or a PostgreSQL integration test.
"""
import sqlite3
import unittest
from pathlib import Path

SQL = (Path(__file__).resolve().parents[1] / "research_runners/sql"
       / "neon_sample_source_denominator_readonly_20261211.sql")
PG_ARRAY = "q.review_flags IS NOT NULL\n  AND cardinality(q.review_flags) = 0"
SQLITE_ARRAY = "q.review_flags IS NOT NULL\n  AND json_array_length(q.review_flags) = 0"


def query(inventory, samples):
    text = SQL.read_text(encoding="utf-8")
    assert text.count(PG_ARRAY) == 1
    statement = text.split("BEGIN READ ONLY;", 1)[1].split("ROLLBACK;", 1)[0]
    statement = statement.replace(PG_ARRAY, SQLITE_ARRAY)
    with sqlite3.connect(":memory:") as db:
        db.row_factory = sqlite3.Row
        db.execute("ATTACH DATABASE ':memory:' AS research")
        db.execute("CREATE TABLE research.all_source_inventory_v0 (source_id TEXT)")
        db.execute("""CREATE TABLE research.source_sample_quality_audit_v1 (
          source_id TEXT, sample_kind TEXT, structural_checks_pass INTEGER,
          inventory_records INTEGER, rights_records INTEGER,
          source_byte_persistence_authorized INTEGER, allowed_scopes INTEGER,
          conditional_scopes INTEGER, prohibited_scopes INTEGER, unknown_scopes INTEGER,
          review_flags TEXT, model_input_approved INTEGER)""")
        db.executemany("INSERT INTO research.all_source_inventory_v0 VALUES (?)",
                       [(item,) for item in inventory])
        db.executemany("INSERT INTO research.source_sample_quality_audit_v1 VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                       samples)
        return dict(db.execute(statement).fetchone())


def row(source, kind="observed_values", rights=1, flags="[]"):
    return (source, kind, 1, 1, rights, 1, 1, 0, 0, 0, flags, 0)


class CoverageTests(unittest.TestCase):
    def test_orphan_excluded_even_with_positive_audit_flags(self):
        r = query(["a", "b"], [row("a"), row("orphan"), row("orphan")])
        self.assertEqual((r["inventory_with_sample"], r["inventory_missing_sample"]), (1, 1))
        self.assertEqual((r["orphan_distinct_sources"], r["samples_not_in_inventory"]), (1, 2))
        self.assertEqual(r["candidate_rows"], 1)

    def test_duplicate_inventory_and_sample_ids(self):
        r = query(["a", "a", "b"], [row("a"), row("a")])
        self.assertEqual((r["inventory_distinct_sources"], r["inventory_with_sample"]), (2, 1))
        self.assertEqual((r["candidate_rows"], r["candidate_sources"]), (2, 1))

    def test_metadata_preview_observations_and_rights(self):
        r = query(["a", "b", "c", "d", "e"], [row("a", "public_metadata"),
                  row("b", "geospatial_preview"), row("c"), row("d", rights=0),
                  row("e", flags='["RIGHTS_CONDITIONS_REVIEW_REQUIRED"]')])
        self.assertEqual(r["inventory_with_sample"], 5)
        self.assertEqual(r["inventory_with_nonmetadata"], 4)
        self.assertEqual((r["candidate_rows"], r["preview_candidates"], r["observation_candidates"]), (2, 1, 1))
        self.assertEqual(r["candidate_model_approved"], 0)

    def test_candidate_gate_rejects_each_missing_rights_or_integrity_condition(self):
        # Column indices match the synthetic audit row contract above.
        for index, bad in [(2, 0), (3, 0), (4, 0), (5, 0),
                           (6, 0), (7, 1), (8, 1), (9, 1)]:
            with self.subTest(column=index):
                sample = list(row("a"))
                sample[index] = bad
                r = query(["a"], [tuple(sample)])
                self.assertEqual(r["inventory_with_sample"], 1)
                self.assertEqual(r["candidate_rows"], 0)
                self.assertEqual(r["candidate_sources"], 0)

    def test_any_review_flag_or_null_flags_reject_candidate(self):
        for flags in ('["OTHER_UNRESOLVED_REVIEW"]', None):
            with self.subTest(flags=flags):
                result = query(["a"], [row("a", flags=flags)])
                self.assertEqual(result["candidate_rows"], 0)

    def test_metadata_never_passes_even_with_positive_rights(self):
        r = query(["a"], [row("a", kind="public_metadata")])
        self.assertEqual(r["inventory_with_sample"], 1)
        self.assertEqual(r["inventory_with_nonmetadata"], 0)
        self.assertEqual(r["candidate_rows"], 0)

    def test_empty_inventory(self):
        r = query([], [row("a")])
        self.assertEqual((r["inventory_distinct_sources"], r["inventory_with_sample"],
                          r["inventory_missing_sample"], r["candidate_rows"]), (0, 0, 0, 0))
        self.assertEqual(r["samples_not_in_inventory"], 1)

    def test_empty_samples_and_invalid_inventory_id(self):
        r = query(["a", None, ""], [])
        self.assertEqual((r["inventory_distinct_sources"], r["inventory_missing_sample"],
                          r["all_samples"], r["candidate_rows"]), (1, 1, 0, 0))



RECONCILIATION_SQL = (Path(__file__).resolve().parents[1] / "research_runners/sql"
                      / "neon_sample_source_reconciliation_readonly_20261211.sql")


def reconcile(inventory, samples):
    """Run the committed reconciliation SELECT against synthetic SQLite tables."""
    sql = RECONCILIATION_SQL.read_text(encoding="utf-8")
    statement = sql.split("BEGIN READ ONLY;", 1)[1].split("ROLLBACK;", 1)[0].strip()
    with sqlite3.connect(":memory:") as db:
        db.row_factory = sqlite3.Row
        db.execute("ATTACH DATABASE ':memory:' AS research")
        db.execute("CREATE TABLE research.all_source_inventory_v0 (source_id TEXT)")
        db.execute("CREATE TABLE research.source_sample_v0 (source_id TEXT, sample_kind TEXT)")
        db.executemany("INSERT INTO research.all_source_inventory_v0 VALUES (?)",
                       [(x,) for x in inventory])
        db.executemany("INSERT INTO research.source_sample_v0 VALUES (?, ?)", samples)
        return [dict(row) for row in db.execute(statement)]


class ReconciliationTests(unittest.TestCase):
    def test_duplicate_inventory_with_missing_sample_is_reported_twice(self):
        rows = reconcile(["a", "a", "b"], [("a", "public_metadata")])
        self.assertEqual([(r["qc_state"], r["source_id"]) for r in rows],
                         [("DUPLICATE_INVENTORY_SOURCE", "a"),
                          ("INVENTORY_WITHOUT_SAMPLE", "b"),
                          ("METADATA_ONLY", "a")])
        self.assertEqual(rows[0]["inventory_rows"], 2)

    def test_duplicate_inventory_without_sample_reports_both_defects(self):
        rows = reconcile(["a", "a"], [])
        self.assertEqual([(r["qc_state"], r["source_id"]) for r in rows],
                         [("DUPLICATE_INVENTORY_SOURCE", "a"),
                          ("INVENTORY_WITHOUT_SAMPLE", "a")])
        self.assertEqual(rows[0]["inventory_rows"], 2)
        self.assertEqual(rows[1]["sample_rows"], 0)

    def test_metadata_plus_preview_is_not_metadata_only(self):
        rows = reconcile(["a"], [("a", "public_metadata"),
                                 ("a", "geospatial_preview")])
        self.assertEqual(rows, [])

    def test_orphan_and_metadata_only_are_not_nonmetadata(self):
        rows = reconcile(["a", "b"], [("a", "public_metadata"),
                   ("orphan", "observed_values"), ("orphan", "geospatial_preview")])
        self.assertEqual([(r["qc_state"], r["source_id"]) for r in rows],
                         [("INVENTORY_WITHOUT_SAMPLE", "b"),
                          ("METADATA_ONLY", "a"),
                          ("ORPHAN_SAMPLE_SOURCE", "orphan")])
        self.assertEqual(rows[-1]["sample_rows"], 2)

    def test_valid_nonmetadata_sample_does_not_create_exception(self):
        self.assertEqual(reconcile(["a"], [("a", "observed_values")]), [])

    def test_empty_inventory_and_samples(self):
        self.assertEqual(reconcile([], []), [])

if __name__ == "__main__":
    unittest.main()
