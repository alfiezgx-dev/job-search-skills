"""Regression cases for matched follow-up and private, explicit evidence."""

from contextlib import closing, redirect_stderr, redirect_stdout
from datetime import date
from io import StringIO
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/job-search/scripts"))
import outcomes  # noqa: E402


CUTOFF = date(2024, 4, 1)
EXAMPLE = ROOT / "examples/outcomes.json"


def job(key, *events, family="delivery", geography="gb", level="mid"):
    row = dict(key=key, family=family, geography=geography, level=level)
    if events:
        row["events"] = [{"stage": stage, "at": at} for stage, at in events]
    return row


def review(*rows, **kwargs):
    return outcomes.report({"applications": list(rows)}, CUTOFF, **kwargs)


class OutcomeTests(unittest.TestCase):
    def test_example_as_of_and_day_21_are_distinct(self):
        out = StringIO()
        with redirect_stdout(out):
            outcomes.main([str(EXAMPLE), "--as-of", CUTOFF.isoformat(), "--json"])
        result = json.loads(out.getvalue())
        stats = result["stats"]
        self.assertEqual([stats[k] for k in ("submitted", "mature", "immature", "confirmed",
                                              "drafts", "uncertain", "interview", "rejected", "pending")],
                         [5, 4, 1, 3, 1, 1, 2, 2, 2])
        group, = result["groups"]
        self.assertTrue(group["matched"])
        delivery, operations = group["families"]
        self.assertEqual(delivery["interview_rate"], 0.5)
        self.assertEqual(delivery["rejected"], 0)
        self.assertEqual(operations["interview_rate"], 0)
        self.assertEqual(operations["later_interview"], 1)
        self.assertEqual(operations["rejected"], 1)
        self.assertEqual(operations["pending"], 1)
        self.assertTrue(operations["small_sample"])
        self.assertAlmostEqual(operations["interval_95"][1], 0.658, places=3)
        self.assertNotIn("demo:", out.getvalue())

    def test_use_first_send_even_when_confirmation_is_later(self):
        result = review(job("one", ("confirmed", "2024-03-16"), ("sent", "2024-03-10"),
                            ("interview", "2024-04-01"), ("rejected", "2024-04-02")))
        family = result["groups"][0]["families"][0]
        self.assertEqual((family["mature"], family["interview"], family["later_interview"]), (1, 0, 1))
        self.assertEqual(result["stats"]["rejected"], 0)

    def test_empty_and_immature_denominators(self):
        self.assertEqual(review()["groups"], [])
        result = review(job("new", ("sent", "2024-03-12"), ("interview", "2024-03-14")),
                        job("future", ("confirmed", "2024-04-02")))
        self.assertEqual(result["stats"]["applications"], 1)
        self.assertEqual(result["stats"]["interview"], 1)
        row = result["groups"][0]["families"][0]
        self.assertEqual(row["interview"], 0)
        self.assertIsNone(row["interview_rate"])
        self.assertIsNone(row["interval_95"])

    def test_same_day_and_cutoff_milestones_overlap_without_double_count(self):
        result = review(job("one", ("confirmed", "2024-03-30"), ("interview", "2024-03-30"),
                            ("interview", "2024-03-31"), ("rejected", "2024-04-01")),
                        job("two", ("confirmed", "2024-03-30"), ("withdrawn", "2024-03-31")),
                        window_days=2)
        row = result["groups"][0]["families"][0]
        self.assertEqual([row[k] for k in ("mature", "interview", "rejected", "pending", "withdrawn")],
                         [2, 1, 1, 0, 1])

    def test_unanchored_and_pending_are_never_inferred_rejections(self):
        result = review(job("one", ("prepared", "2024-01-01"), ("uncertain", "2024-02-01")),
                        job("two", ("interview", "2024-02-03")),
                        job("three", ("sent", "2024-01-01")))
        self.assertEqual([result["stats"][k] for k in
                          ("uncertain", "missing_start", "pending", "rejected", "mature")],
                         [1, 1, 1, 0, 1])
        self.assertEqual(result["groups"][0]["families"][0]["interview"], 0)

    def test_no_pooling_or_comparison_across_unmatched_groups(self):
        send = ("sent", "2024-01-01")
        result = review(job("one", send), job("two", send, family="ops", level="senior"),
                        job("three", send, family="ops", geography="ie"),
                        job("four", ("sent", "2024-04-01"), family="ops"))
        self.assertEqual(len(result["groups"]), 3)
        self.assertFalse(any(g["matched"] for g in result["groups"]))

    def test_invalid_or_duplicate_records(self):
        sent = ("sent", "2024-02-01")
        for rows in ([job("A", sent), job("a", sent)],
                     [job("a", sent, ("interview", "2024-01-02"))],
                     [job("a", ("ghosted", "2024-02-01"))],
                     [job("a", ("sent", "2024-02-30"))],
                     [job("a", sent, family="private@example.org")]):
            with self.assertRaises(ValueError):
                review(*rows)
        with self.assertRaises(ValueError):
            review(window_days=0)

    def test_json_errors_do_not_echo_inputs(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "data.json"
            for payload in ('{"applications":[],"applications":[]}', '{"private@example.org":true}'):
                path.write_text(payload, encoding="utf-8")
                err = StringIO()
                with redirect_stderr(err), self.assertRaises(SystemExit):
                    outcomes.main([str(path), "--as-of", CUTOFF.isoformat()])
                self.assertNotIn("private@example.org", err.getvalue())

    def test_read_only_ledger_uses_history_without_exposing_private_text(self):
        with tempfile.TemporaryDirectory() as work:
            db = Path(work) / "local #1.db"
            with self.assertRaises(sqlite3.Error):
                review(job("one"), db=db)
            self.assertFalse(db.exists())
            with closing(sqlite3.connect(db)) as conn:
                conn.executescript("""
                    CREATE TABLE events (id INTEGER PRIMARY KEY, key TEXT, stage TEXT, at TEXT, proof TEXT);
                    INSERT INTO events VALUES (1,'one','sent','2024-03-01','private note'),
                                              (2,'one','interview','2024-03-20','private note'),
                                              (3,'other','rejected','2024-03-01','private note');
                """)
            before = db.read_bytes()
            result = review(job("ONE"), db=db)
            self.assertEqual(result["stats"]["untagged"], 1)
            self.assertEqual(result["stats"]["rejected"], 0)
            self.assertEqual(result["stats"]["interview"], 1)
            self.assertNotIn("private note", json.dumps(result))
            with self.assertRaises(ValueError):
                review(job("absent"), db=db)
            with self.assertRaises(ValueError):
                review(job("one", ("sent", "2024-01-01")), db=db)
            self.assertEqual(db.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
