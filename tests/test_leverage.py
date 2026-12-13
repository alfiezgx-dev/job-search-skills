"""Offline regression tests for evidence scenarios."""

from copy import deepcopy
from datetime import date
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/job-search/scripts"))
import leverage
import shortlist

TODAY = date(2026, 4, 20)


def claim(name, status="unverified", source="Pilot log"):
    return dict(id=name, claim=f"Documented {name}", status=status, source=source)


def plan(*names):
    return {"questions": [dict(id="Q" + name, claim=name, ask=f"What supports {name}?")
                          for name in names]}


def job(key, *needs, **changes):
    requirements = [dict(need=f"Skill {i}", must=True, evidence=list(ids))
                    for i, ids in enumerate(needs)]
    return dict({"key": key, "company": "Atlas", "role": "Analyst",
                 "url": f"https://jobs.example.org/{key}", "open": True,
                 "checked": "2026-04-13", "gates": {"location": "pass"},
                 "requirements": requirements}, **changes)


def data(*jobs):
    return {"jobs": list(jobs), "evidence": [claim("A"), claim("B"), claim("C"),
                                             claim("D", "verified"), claim("E", "verified")]}


class LeverageTests(unittest.TestCase):
    def test_overlap_joint_effect_and_unchanged_inputs(self):
        search = data(job("either", "AB"), job("both", "A", "B"), job("already", "AD"),
                      job("three", "A", "B", "C"), job("only-a", "AA"), job("only-c", "C"))
        questions = plan("C", "B", "A")
        original = deepcopy((search, questions))
        report = leverage.analyse(search, questions, TODAY)
        self.assertEqual((search, questions), original)
        self.assertEqual(json.loads(json.dumps(report)), report)
        self.assertEqual(report["baseline"], ["already"])
        values = report["hypothetical"]
        self.assertEqual([q["gain"] for q in values["questions"]], [2, 1, 1])
        self.assertEqual(len(values["pairs"]), 3)
        self.assertEqual(values["best"], dict(ids=["QA", "QB"], gain=3,
                                              new_jobs=["both", "either", "only-a"],
                                              joint_only=["both"]))
        self.assertEqual(values["pairs"][1]["joint_only"], [])
        self.assertEqual(values["withdrawals"], [dict(claim="D", loss=1, lost_jobs=["already"])])

    def test_two_zero_gain_questions_can_win_together(self):
        report = leverage.analyse(data(job("pair", "A", "B")), plan("B", "A"), TODAY)
        self.assertEqual([q["gain"] for q in report["hypothetical"]["questions"]], [0, 0])
        self.assertEqual(report["hypothetical"]["best"]["joint_only"], ["pair"])

    def test_tied_questions_prefer_one_then_id(self):
        report = leverage.analyse(data(job("either", "AB")), plan("B", "A"), TODAY)
        self.assertEqual(report["hypothetical"]["best"]["ids"], ["QA"])

    def test_hard_conflicts_stale_checks_and_missing_sources_stay_out(self):
        changes = [{"open": False}, {"excluded": True}, {"open": None},
                   {"checked": "2026-04-12"}, {"checked": "2026-04-21"}, {"checked": None},
                   {"gates": {}}, {"gates": {"visa": "unknown"}}, {"gates": {"visa": "fail"}}]
        search = data(*(job(f"held-{i}", "A") | change for i, change in enumerate(changes)),
                      job("tracked", "A"), job("blank-source", "B"), job("no-source", "C"))
        search["tracked"] = ["TRACKED"]
        search["evidence"][1]["source"] = " "
        del search["evidence"][2]["source"]
        h = leverage.analyse(search, plan("A", "B", "C"), TODAY)["hypothetical"]
        self.assertIsNone(h["best"])
        self.assertFalse(any(x["gain"] for x in h["questions"] + h["pairs"]))

    def test_transitive_duplicates_need_all_copies_and_keep_original_key(self):
        left = job("a", "A")
        right = job("b", "B", "D")
        bridge = job("b", "D", url=left["url"] + "/?utm_source=board")
        search = data(left, right, bridge)
        h = leverage.analyse(search, plan("A", "B"), TODAY)["hypothetical"]
        self.assertEqual(h["best"]["joint_only"], ["a"])
        self.assertEqual(h["best"]["gain"], 1)
        for extra in [{"excluded": True}, {"gates": {"visa": "unknown"}}, {"open": False}]:
            blocked = data(left, right, bridge | extra)
            self.assertIsNone(leverage.analyse(blocked, plan("A", "B"), TODAY)["hypothetical"]["best"])
        search["tracked"] = ["b"]
        self.assertIsNone(leverage.analyse(search, plan("A", "B"), TODAY)["hypothetical"]["best"])

    def test_withdrawal_checks_hidden_copy_and_alternative_proof(self):
        first = job("a", "D")
        second = job("b", "E", url=first["url"])
        search = data(first, second, job("other", "DE"), job("third", "E"))
        report = leverage.analyse(search, plan(), TODAY)
        self.assertEqual(report["hypothetical"]["withdrawals"],
                         [dict(claim="E", loss=2, lost_jobs=["a", "third"]),
                          dict(claim="D", loss=1, lost_jobs=["a"])])
        self.assertIsNone(report["hypothetical"]["best"])

    def test_optional_coverage_cannot_rename_a_shortlisted_duplicate_into_a_gain(self):
        a = job("a", "D", "A")
        a["requirements"][1]["must"] = False
        b = job("b", "D", "D", "B", url=a["url"])
        b["requirements"][2]["must"] = False
        report = leverage.analyse(data(a, b), plan("A", "B"), TODAY)
        self.assertEqual(report["baseline"], ["a"])
        self.assertIsNone(report["hypothetical"]["best"])

    def test_strict_input_validation(self):
        search = data()
        search["evidence"].append(claim("F", "inferred"))
        item = plan("A")["questions"][0]
        for bad in [{}, {"questions": {}}, plan("A") | {"status": "verified"},
                    plan("D"), plan("F"), plan("missing"), plan("A", "A"),
                    {"questions": [item, item | {"claim": "B"}]},
                    {"questions": [item, item | {"id": "different"}]},
                    {"questions": [item | {"ask": " "}]}, {"questions": [item | {"open": True}]}]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                leverage.analyse(search, bad, TODAY)
        with self.assertRaisesRegex(ValueError, "at most"):
            leverage.analyse(search, plan(*map(str, range(33))), TODAY)
        with self.assertRaisesRegex(ValueError, "unknown ID"):
            leverage.analyse(data(job("bad", "X")), plan(), TODAY)

    def test_cli_json_privacy_and_failures(self):
        with TemporaryDirectory() as tmp:
            search, questions = Path(tmp) / "search.json", Path(tmp) / "plan.json"
            search.write_text(json.dumps(data(job("a", "A"))), encoding="utf-8")
            questions.write_text(json.dumps(plan("A")), encoding="utf-8")
            cmd = [sys.executable, "-B", leverage.__file__, str(search), str(questions),
                   "--as-of", str(TODAY)]
            env = dict(os.environ, PYTHONPATH=str(Path(shortlist.__file__).parent))
            out = subprocess.run(cmd + ["--json"], env=env, text=True, capture_output=True, check=True)
            self.assertEqual(json.loads(out.stdout)["hypothetical"]["best"]["new_jobs"], ["a"])
            self.assertNotIn("Pilot log", out.stdout)
            self.assertNotIn("Documented", out.stdout)
            out = subprocess.run(cmd, env=env, text=True, capture_output=True, check=True)
            self.assertIn("Hypothetical", out.stdout)
            questions.write_text('{"questions": [], "questions": []}', encoding="utf-8")
            out = subprocess.run(cmd, env=env, text=True, capture_output=True)
            self.assertEqual((out.returncode, out.stdout), (2, ""))
            self.assertIn("Duplicate JSON", out.stderr)
            self.assertNotIn("Traceback", out.stderr)


if __name__ == "__main__":
    unittest.main()
