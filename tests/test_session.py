"""Cross-check the private planner with the same fictional inputs as the public exercise."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "benchmarks"))
from hour import TODAY, decide, fixture


def frozen(job, claim):
    employer = {k: job[k] for k in ("key", "company", "role", "url")}
    employer["requirements"] = [dict(id="r", kind="core", need=job["requirements"][0]["need"],
                                     basis="Fictional employer brief")]
    return dict(employer=employer, sha256=decide.assessment.freeze(employer),
                goal="Improve service", relevance="target", history="new", gates={"listing": "pass"},
                evidence=[deepcopy(claim)], matches=[dict(id="r", match="direct",
                evidence=[claim["id"]], why="Resolved this issue in the pilot.")])


class SessionTests(unittest.TestCase):
    def setUp(self):
        self.data = fixture()

    def plan(self, **kw):
        return decide.decide(self.data, TODAY, **kw)

    def test_end_to_end_and_stability(self):
        before = deepcopy(self.data)
        result = self.plan()
        self.assertEqual(self.data, before)
        self.assertEqual(result["chosen"]["keys"], ["b", "c"])
        self.assertEqual(result["alternative"]["keys"], ["a"])
        self.assertEqual(result["feedback"]["comparisons"][0]["status"], "reversed")
        self.assertEqual(result["feedback"]["experiments"][0]["reason"], "ownership")
        self.assertTrue(result["horizon"]["service"]["terms"])
        self.assertTrue(result["review_only"])
        for items in (self.data["actions"], self.data["search"]["jobs"], self.data["pay"]["observations"]):
            items.reverse()
        self.assertEqual(self.plan(), result)

    def test_research_and_guesswork_cannot_promote_a_held_role(self):
        self.data["search"]["jobs"][1]["gates"]["location"] = "unknown"
        self.data["actions"][1]["points"] = 100
        self.data["notes"][0].update(source="guess", reason="compensation")
        report = self.plan()
        self.assertIn("verify", report["tasks"]["b"]["holds"])
        self.assertEqual(report["feedback"]["experiments"], [])
        self.assertEqual(report["chosen"]["keys"], ["a"])
        self.data.update(hypotheses=[], notes=[])
        self.assertEqual(self.plan()["chosen"], report["chosen"])

    def test_prior_activity_and_tracker_block_even_when_spelling_differs(self):
        self.data["search"]["tracked"] = ["C"]
        for stage in ("sent", "confirmed", "uncertain", "rejected"):
            self.data["history"]["applications"].append(dict(
                key="B", geography="gb", level="mid", family="operations",
                events=[dict(stage=stage, at="2026-04-19")]))
            result = self.plan()
            self.assertIn("history", result["tasks"]["b"]["holds"])
            self.assertIn("tracked", result["tasks"]["c"]["holds"])
            self.assertEqual(result["chosen"]["keys"], ["a"])
            self.data["history"]["applications"].pop()

    def test_deadline_and_unpriced_work(self):
        self.data["actions"].pop(0)
        self.data["actions"][0]["deadline"] = "2026-04-19"
        self.data["actions"][1]["deadline"] = TODAY.isoformat()
        result = self.plan()
        self.assertEqual(result["uncosted"], ["a"])
        self.assertIn("closed", result["tasks"]["b"]["holds"])
        self.assertEqual(result["chosen"]["keys"], ["c"])
        self.assertEqual(self.plan(minutes=24)["next_step"], "revisit-budget")
        self.data["search"]["jobs"][2]["open"] = False
        self.assertEqual(self.plan()["next_step"], "resolve-holds")

    def test_pay_floor_and_retracted_proof_change_the_best_use_of_time(self):
        self.data = fixture(floor=38, owns=False)
        held = self.plan()
        self.assertIn("proof", held["tasks"]["a"]["holds"])
        self.assertIn("pay-fail", held["tasks"]["b"]["holds"])
        self.assertEqual(held["chosen"]["keys"], ["c"])
        self.data["search"]["evidence"][0]["status"] = "verified"
        self.assertEqual(self.plan()["chosen"]["keys"], ["a"])
        self.data["search"]["evidence"][0]["status"] = "unverified"
        self.assertEqual(self.plan(), held)

    def test_pay_identity_and_incomplete_records(self):
        self.data["pay"]["roles"].pop(2)
        self.data["pay"]["observations"][0]["source"] += "-other"
        self.data["pay"]["roles"][1]["floor"] = 35500
        result = self.plan()
        for key, hold in zip("abc", ["pay-identity", "pay-unknown", "missing-pay-record"]):
            self.assertIn(hold, result["tasks"][key]["holds"])
        self.assertEqual(result["chosen"]["keys"], [])
        self.assertNotIn("35500", json.dumps(result))

    def test_assessment_is_frozen_and_rechecked_against_current_evidence(self):
        search = self.data["search"]
        rows = [frozen(*pair) for pair in zip(search["jobs"], search["evidence"])]
        self.data["assessments"] = rows
        self.assertEqual(self.plan()["chosen"]["keys"], ["b", "c"])
        search["evidence"][1]["claim"] = "A revised account of the same role."
        rows[2]["gates"]["access"] = "unknown"
        result = self.plan()
        self.assertIn("refresh-assessment", result["tasks"]["b"]["holds"])
        self.assertIn("assessment-verify", result["tasks"]["c"]["holds"])
        self.assertEqual(result["chosen"]["keys"], ["a"])
        rows[0]["employer"]["url"] += "-other"
        with self.assertRaises(ValueError):
            self.plan()
        rows[0]["sha256"] = decide.assessment.freeze(rows[0]["employer"])
        self.assertIn("identity", self.plan()["tasks"]["a"]["holds"])
        rows.pop()
        self.assertIn("missing-assessment", self.plan()["tasks"]["c"]["holds"])

    def test_reposted_listings_and_duplicate_actions(self):
        jobs = self.data["search"]["jobs"]
        jobs.append(dict(jobs[1], url=jobs[1]["url"] + "?utm_source=mirror"))
        self.assertIn("reconcile-copies", self.plan()["tasks"]["b"]["holds"])
        self.assertEqual(self.plan()["chosen"]["keys"], ["a"])
        self.data["actions"].append(dict(self.data["actions"][0], key="A"))
        with self.assertRaises(ValueError):
            self.plan()

    def test_cli_matches_private_run_and_rejects_duplicate_fields(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "scenario.json"
            cmd = [sys.executable, "-B", decide.__file__, path, "--as-of", TODAY.isoformat(),
                   "--minutes", "90", "--slots", "1"]
            path.write_text(json.dumps(self.data), encoding="utf-8")
            output = subprocess.check_output(cmd)
            self.assertEqual(json.loads(output), self.plan(minutes=90, slots=1))
            self.assertEqual(output, subprocess.check_output(cmd))
            path.write_text('{"actions":[],"actions":[]}', encoding="utf-8")
            bad = subprocess.run(cmd, capture_output=True)
            self.assertNotEqual(bad.returncode, 0)
            self.assertFalse(bad.stdout)
            self.assertNotIn(b"Traceback", bad.stderr)
