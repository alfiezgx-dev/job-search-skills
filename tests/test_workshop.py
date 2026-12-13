"""Check the facilitator's paper decision rule using fictional group totals."""

from pathlib import Path
import subprocess
import sys
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "benchmarks" / "workshop.py"


class WorkshopTests(unittest.TestCase):
    def tally(self, sentence, workflow, *flags, status=0):
        result = subprocess.run(
            [sys.executable, SCRIPT, "--sentence", *sentence.split(),
             "--workflow", *workflow.split(), *flags],
            capture_output=True, encoding="utf-8",
        )
        self.assertEqual(result.returncode, status, result.stderr)
        return result.stdout

    def test_deadline_and_threshold_include_every_start(self):
        # Both sets of returned cards are perfect. One more pair finished on time.
        output = self.tally("5 4 4 0", "5 3 3 0")
        self.assertIn("4/5", output)
        self.assertIn("3/5", output)
        self.assertIn("Continue", output)
        self.assertIn("继续", self.tally("5 4 4 0", "5 3 3 0", "--zh"))

    def test_stop_for_any_serious_error_even_with_clear_lead(self):
        for sentence, workflow in [("5 5 4 1", "5 4 3 0"), ("5 5 5 0", "5 4 3 1")]:
            self.assertIn("Stop", self.tally(sentence, workflow))

    def test_small_uneven_or_inconclusive_pilots(self):
        for sentence, workflow in [
            ("4 4 4 0", "4 2 2 0"), ("6 6 6 0", "5 2 2 0"),
            ("5 5 4 0", "5 5 4 0"), ("5 5 3 0", "5 3 1 0"),
            ("6 6 5 0", "6 6 4 0"), ("5 4 4 0", "5 5 5 0"),
        ]:
            with self.subTest(sentence=sentence, workflow=workflow):
                self.assertIn("Stop", self.tally(sentence, workflow))

    def test_impossible_or_non_numeric_totals(self):
        for totals in ["0 0 0 0", "5 6 5 0", "5 4 4 1", "5 4 0 -1", "5 name 1 0"]:
            with self.subTest(totals=totals):
                self.assertEqual(self.tally("5 5 4 0", totals, status=2), "")
