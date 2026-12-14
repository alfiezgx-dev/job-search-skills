"""Test the whole offline chain. Reference judgments must never determine a recommendation."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "benchmarks"))
from field import sample, review


class FieldChecks(unittest.TestCase):
    def test_find_review_history(self):
        trace, rows, labels = sample()
        actual = review(trace, rows, labels)
        self.assertEqual(actual["trace"]["unique"], 4)
        self.assertEqual(actual["trace"]["raw"], 5)
        self.assertEqual(actual["held_out"]["positive"],
                         dict(reference=3, found=2, assessed=2, supported=2, passed_screen=2, review_now=1))
        self.assertEqual(actual["held_out"]["control"]["found"], 1)
        self.assertEqual(actual["held_out"]["control"]["passed_screen"], 0)
        self.assertEqual([r["action"] for r in actual["rows"]], ["tracked", "review", "tracked", "verify"])
        for role in labels["roles"]:
            role["label"] = "submitted"
        changed = review(trace, rows, labels)
        self.assertEqual(actual["rows"], changed["rows"])
        self.assertEqual(changed["held_out"]["unknown"]["reference"], 5)
        self.assertEqual(review(trace, rows[:-1])["unassessed_groups"], 1)

    def test_ledger_independence(self):
        trace, rows, labels = sample()
        for row in rows:
            row["history"] = "unknown"
        actual = review(trace, rows, labels)
        self.assertEqual(actual["held_out"]["positive"]["passed_screen"], 2)
        self.assertEqual(actual["actions"], {"verify": 4})
        rows[1]["gates"]["schedule"] = "fail"
        self.assertEqual(review(trace, rows, labels)["held_out"]["positive"]["passed_screen"], 1)

    def test_bad_joins(self):
        trace, rows, _ = sample()
        with self.assertRaises(ValueError):
            review(trace, rows + rows[:1])
        trace["queries"][0]["hits"][0].pop("employer_url")
        with self.assertRaises(ValueError):
            review(trace, rows)
        trace["queries"][0]["hits"].pop(0)
        with self.assertRaises(ValueError):
            review(trace, rows)

    def test_command(self):
        with tempfile.TemporaryDirectory() as folder:
            inputs = []
            for i, value in enumerate(sample()):
                dest = Path(folder) / f"case{i}.json"
                dest.write_text(json.dumps(value), encoding="utf-8")
                inputs.append(str(dest))
            for skill in ("job-search", "shortlist-jobs"):
                script = ROOT / "skills" / skill / "scripts/review_pool.py"
                out = subprocess.check_output([sys.executable, str(script), *inputs[:2], "--labels", inputs[2]])
                self.assertEqual(json.loads(out), review(*sample()))
