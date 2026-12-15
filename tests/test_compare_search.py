"""Compare retrieval without importing decisions, new pages or skipped requests."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/job-search/scripts"))
import compare_search

BASE = "https://jobs.example.org/role/"


def trace(*batches):
    return {"queries": [dict(id=f"q{i}", lens="wide", query=f"bakery work {i}", hits=[
        {"url": BASE + j} for j in batch]) for i, batch in enumerate(batches)]}


class CompareTests(unittest.TestCase):
    def setUp(self):
        self.labels = dict(roles=[dict(id=i, label=kind, url=BASE+i)
                                  for i, kind in zip("abcd", ["positive", "positive", "control", "submitted"])])

    def test_effect_and_misses_and_no_credit_from_later_enrichment(self):
        old = trace("ad", "c")
        new = trace("bc", "a")
        old["queries"][0]["hits"][0].update(aliases=[BASE+"b"], employer_url=BASE+"b")
        before = deepcopy(old)
        data = compare_search.compare(old, new, self.labels, 2)
        self.assertEqual(data["positive"], dict(reference=2, before=1, after=2, gained=["b"],
                                                lost=[], both=["a"], neither=[]))
        self.assertEqual(data["control"]["both"], ["c"])
        self.assertEqual(data["unknown"]["lost"], ["d"])
        self.assertEqual(old, before)
        self.assertEqual(compare_search.compare(old, new, self.labels, 1)["control"]["lost"], ["c"])

    def test_zero_baseline_gains_and_losses_separate(self):
        result = compare_search.compare(trace("d"), trace("b"), self.labels, 3)
        self.assertEqual(result["positive"]["before"], 0)
        self.assertEqual(result["positive"]["gained"], ["b"])
        self.assertEqual(result["positive"]["neither"], ["a"])
        self.assertEqual(compare_search.compare(trace("a"), trace("b"), self.labels, 3)
                         ["positive"]["lost"], ["a"])

    def test_mismatch_incomplete_privacy_and_alias_collision(self):
        base = trace("ab")
        for data in (trace(), trace("a", "b"), {"queries":[dict(id="a", lens="test", query="work")]},
                     dict(queries=[dict(base["queries"][0], status="partial")])):
            with self.assertRaises(ValueError):
                compare_search.compare(base, data, self.labels, 2)
        with self.assertRaises(ValueError):
            compare_search.compare(base, base, self.labels, True)
        self.labels["roles"][0]["aliases"] = [BASE + "b"]
        with self.assertRaises(ValueError):
            compare_search.compare(base, base, self.labels, 1)
        with self.assertRaises(ValueError):
            compare_search.compare(trace(["a?token=private"]), base, dict(roles=[]), 1)
