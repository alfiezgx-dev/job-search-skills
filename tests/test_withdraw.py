"""Dependent claims should be tested as a group without touching the actual search."""
import copy
from datetime import date
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/job-search/scripts"
sys.path.insert(0, str(SKILL))
import withdraw

DAY = date(2026, 4, 20)


def listing(key, claims, **changes):
    return dict({"key": key, "company": "Fictional", "role": "Analyst",
                 "url": "https://example.org/" + key, "checked": DAY.isoformat(),
                 "open": True, "gates": {"schedule": "pass"},
                 "requirements": [{"need": "evidence", "must": True, "evidence": claims}]}, **changes)


class WithdrawalTest(unittest.TestCase):
    def setUp(self):
        self.data = {
            "evidence": [dict(id=k, claim="private wording", source="private record", status="verified")
                         for k in ("wrote", "built", "tested")],
            "jobs": [listing("automation", ["wrote", "built"]), listing("qa", ["tested"]),
                     listing("already", ["tested"], gates={"place": "unknown"}),
                     listing("rejected", ["tested"], excluded=True), listing("closed", ["wrote"], open=False),
                     listing("sent", ["wrote"])], "tracked": ["sent"]}

    def test_group_disappears_only_when_both_mentions_are_removed(self):
        original = copy.deepcopy(self.data)
        for claim in ("wrote", "built"):
            self.assertEqual(withdraw.assess(self.data, [claim], DAY)["recheck"], [])
        report = withdraw.assess(self.data, ["wrote", "built"], DAY)
        self.assertEqual(report, {"hypothetical": True, "before": ["automation", "qa"],
                                  "still_supported": ["qa"], "lower_coverage": [], "recheck": ["automation"]})
        self.assertNotIn("private", json.dumps(report))
        self.assertEqual(original, self.data)

    def test_duplicate_winner_can_change_without_gaining_a_new_vacancy(self):
        other = listing("alias", ["tested"], url="https://example.org/qa?source=copy")
        other["requirements"].append(dict(need="optional", evidence=["wrote"]))
        self.data["jobs"].append(other)
        self.data["jobs"][1]["requirements"].extend(
            [dict(need="other", evidence=["tested"]), dict(need="nice", evidence=[])])
        report = withdraw.assess(self.data, ["wrote"], DAY)
        self.assertEqual(report["recheck"], [])
        self.assertEqual(report["lower_coverage"], ["qa"])
        self.assertEqual(report["still_supported"], ["automation", "qa"])

    def test_bad_ids_and_sourceless_claims_do_not_simulate(self):
        self.data["evidence"][0]["source"] = ""
        self.data["evidence"][1]["status"] = "inferred"
        for group in ([], ["wrote"], ["built"], ["unknown"], ["tested", " tested"], [None]):
            with self.subTest(group=group), self.assertRaises(ValueError):
                withdraw.assess(self.data, group, DAY)

    def test_example_cli_and_freshness(self):
        cmd = [sys.executable, SKILL / "withdraw.py", ROOT / "examples/search.json", "E1", "E2", "--as-of"]
        def run(day):
            return json.loads(subprocess.check_output([*cmd, day]))
        self.assertEqual(run("2026-04-20")["recheck"], ["kite:17", "lumen:8"])
        self.assertEqual(run("2026-06-20")["before"], [])
