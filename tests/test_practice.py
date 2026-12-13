"""Public exercises use only invented inputs. These tests do not grade model answers."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
PRACTICE = ROOT / "benchmarks" / "practice.py"
CASES = json.loads(PRACTICE.with_name("cases.json").read_text(encoding="utf-8"))
sys.path.insert(0, str(PRACTICE.parent))
from practice import prompts


class PracticeTests(unittest.TestCase):
    def test_questions_stay_blind(self):
        self.assertEqual(len({case["id"] for case in CASES}), len(CASES))
        self.assertGreaterEqual(len(CASES), 12)
        for case in CASES:
            outputs = prompts(case)
            self.assertTrue(case["resume"] and case["request"] and case["reply"])
            self.assertGreaterEqual(len(case["traps"]), 3)
            self.assertNotIn(case["reply"], outputs["start"])
            for trap in case["traps"]:
                self.assertNotIn(trap, outputs["start"] + outputs["reply"])
                self.assertIn(trap, outputs["review"])

    def test_cli_chinese_and_english(self):
        for case in (CASES[0], CASES[-1]):
            for stage, expected in prompts(case).items():
                output = subprocess.check_output([sys.executable, PRACTICE, case["id"], stage])
                self.assertEqual(output.decode("utf-8").strip(), expected)

    def test_demo_has_two_independent_questions(self):
        page = (ROOT / "docs" / "discovery.html").read_text(encoding="utf-8")
        for group in ("answer", "market"):
            self.assertEqual(page.count(f'<input type="radio" name="{group}"'), 3)
        for unsafe in ("fetch(", "localStorage", "innerHTML", "<form", "<script src", "mailto:"):
            self.assertNotIn(unsafe, page)
        self.assertIn("不接收简历", page)
