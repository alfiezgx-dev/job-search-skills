"""Public scenario integrity and an independent comparison with full rescans."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "examples"), str(ROOT / "benchmarks")]
import render_decisions
import replay


class DecisionDemoTests(unittest.TestCase):
    def test_published_demo_is_reproducible(self):
        html = (ROOT / 'docs/decisions.html').read_text(encoding="utf-8")
        self.assertEqual(html, render_decisions.render())
        self.assertNotIn('__DATA__', html)
        self.assertNotIn('innerHTML', html)
        self.assertNotIn('fetch(', html)
        self.assertNotIn('localStorage', html)

    def test_singles_pair_and_retraction(self):
        example = render_decisions.model()
        candidates = {r["id"] for r in example["roles"] if r["status"] == "shortlist"}
        self.assertEqual(candidates, {"kite:17", "lumen:8"})
        scenarios = {s["id"]: set(s["jobs"]) for s in example["scenarios"]}
        self.assertEqual(set(map(len, scenarios.values())), {0, 1, 2, 3, 5})
        self.assertEqual(scenarios["Q1 + Q2"] - scenarios["Q1"] - scenarios["Q2"], {"tally:8"})
        self.assertEqual(scenarios["E1"], candidates)
        self.assertEqual(len(example["roles"]), 12)
        for obj in example["roles"] + example["scenarios"]:
            self.assertTrue(obj.get("title_zh") or obj.get("role_zh"))

    def test_randomized_equivalence(self):
        for seed in range(12):
            with self.subTest(seed=seed):
                data = replay.fixture(24, 4, seed)
                self.assertEqual(replay.full_rescan(*data), replay.incremental(*data))

    def test_standalone_copy_uses_the_same_scorer(self):
        def contents(skill):
            return (ROOT / "skills" / skill / "scripts" / "shortlist.py").read_bytes()
        self.assertEqual(contents("shortlist-jobs"), contents("job-search"))
