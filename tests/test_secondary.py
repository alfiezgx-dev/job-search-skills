"""One fictional candidate from the employer assessment to the time plan."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "benchmarks"))
from field import sample, review
from hour import TODAY, decide, fixture

assessment = decide.assessment


def role(job, evidence):
    employer = {k: job[k] for k in ("key", "company", "role", "url")}
    employer["requirements"] = [
        dict(id="test", kind="core", need=job["requirements"][0]["need"], basis="Duty 1"),
        dict(id="setup", kind="core", need="Install the system for clients", basis="Duty 2")]
    return dict(employer=employer, sha256=assessment.freeze(employer),
                goal="Design a better booking service", relevance="adjacent",
                history="new", gates={"listing": "pass"}, evidence=[deepcopy(evidence)],
                matches=[dict(id="test", match="direct", evidence=[evidence["id"]],
                              why="Did this work in a pilot."),
                         dict(id="setup", match="missing", evidence=[], why="No client installation.")],
                secondary=dict(anchor="test", gaps=["setup"],
                               reason="Open to client work. Employer trains new hires.",
                               revisit="Revisit if most of the week involves testing."))


class SecondaryTests(unittest.TestCase):
    def setUp(self):
        self.data = fixture()
        search = self.data["search"]
        self.items = [role(j, e) for j, e in zip(search["jobs"], search["evidence"])]
        self.data["assessments"] = self.items
        self.row = self.items[0]

    def test_accepted_gap_does_not_change_facts_or_leak_notes(self):
        source = deepcopy(self.row)
        before = dict(self.row)
        before.pop("secondary")
        old, new = assessment.assess(before), assessment.assess(self.row)
        self.assertEqual(self.row, source)
        self.assertEqual((old["action"], old["priority"]), ("verify", None))
        self.assertEqual((new["fit"], new["action"], new["priority"]),
                         ("incomplete", "review", "secondary"))
        for k in ("work", "fit", "sha256", "gaps", "hard", "eligibility"):
            self.assertEqual(old[k], new[k])
        self.assertNotIn("Employer trains", json.dumps(new))
        self.assertEqual(new["work"]["core"]["missing"], ["setup"])

    def test_anchor_must_remain_direct_and_gaps_must_be_current(self):
        for edit in (dict(anchor="setup"), dict(gaps=[])):
            result = assessment.assess(dict(self.row, secondary=dict(self.row["secondary"], **edit)))
            self.assertEqual(result["action"], "verify")
        self.row["matches"][0]["match"] = "transfer"
        self.assertEqual(assessment.assess(self.row)["action"], "verify")
        self.row["matches"][0]["match"] = "direct"
        self.row["matches"][1].update(match="transfer", evidence=["ea"])
        self.assertEqual(assessment.assess(self.row)["action"], "verify")
        self.row.pop("secondary")
        self.assertEqual(assessment.assess(self.row)["priority"], "secondary")
        self.row["relevance"] = "target"
        self.assertEqual(assessment.assess(self.row)["priority"], "primary")
        self.row["matches"][0]["match"] = "transfer"
        self.assertEqual(assessment.assess(self.row)["priority_basis"], "transfer-only")

    def test_never_waive_mandatory_checks_or_silently_change_criteria(self):
        for change in (dict(reason=""), dict(revisit=False), dict(gaps=["setup", "setup"]),
                       dict(gaps=["other"]), dict(anchor="other"), dict(override=True)):
            with self.assertRaises(ValueError):
                assessment.assess(dict(self.row, secondary=dict(self.row["secondary"], **change)))
        for change, expected in ((dict(history="tracked"), "tracked"),
                                 (dict(history="unknown"), "verify"), (dict(gates={}), "verify"),
                                 (dict(gates={"listing":"pass", "salary":"unknown"}), "verify"),
                                 (dict(relevance="unknown"), "verify"), (dict(relevance="outside"), "skip"),
                                 (dict(gates={"listing":"fail"}), "skip")):
            row = assessment.assess(dict(self.row, **change))
            self.assertEqual((row["action"], row["priority"]), (expected, None))
        self.row["employer"]["requirements"].append(dict(
            id="licence", kind="hard", need="Current licence", basis="Essential condition"))
        self.row["sha256"] = assessment.freeze(self.row["employer"])
        self.row["matches"].append(dict(id="licence", match="missing", evidence=[], why="Unknown"))
        self.assertEqual(assessment.assess(self.row)["action"], "verify")
        self.row["secondary"]["gaps"].append("licence")
        with self.assertRaises(ValueError):
            assessment.assess(self.row)

    def test_discovery_separates_historical_interest_from_live_priority(self):
        trace, rows, labels = sample()
        for row in rows[:2]:
            row["matches"][1].update(match="missing", evidence=[], why="No example.")
            row["secondary"] = dict(self.row["secondary"], anchor="C1", gaps=["C2"])
        out = review(trace, rows, labels)
        self.assertEqual(out["priorities"], {"secondary": 1})
        previous, current = out["rows"][:2]
        self.assertEqual((previous["action"], previous["screen_priority"], previous["priority"]),
                         ("tracked", "secondary", None))
        self.assertEqual((current["fit"], current["priority"]), ("incomplete", "secondary"))
        self.assertEqual(out["held_out"]["positive"]["supported"], 0)

    def test_a_secondary_assessment_cannot_be_promoted_by_action_points(self):
        self.data["actions"][0].update(priority="primary", points=10000)
        self.items[2].pop("secondary")
        self.items[2]["matches"][1].update(match="transfer", evidence=["ec"])
        self.items[2]["relevance"] = "target"
        out = decide.decide(self.data, TODAY)
        self.assertEqual(out["queues"], dict(primary=["c"], secondary=["a","b"]))
        self.assertEqual(out["preparation_order"], ["c","b"])
        self.assertEqual(out["chosen"]["points_by_priority"], dict(primary=3, secondary=3))
        self.assertEqual(out["tasks"]["a"]["core_gaps"], ["setup"])
        self.assertNotIn("Employer trains", json.dumps(out))
        self.assertEqual(decide.decide(self.data, TODAY, minutes=75)["preparation_order"], ["c","a"])
        self.data["search"]["evidence"][0]["claim"] += " Revised."
        self.data["search"]["tracked"].append("b")
        self.data["pay"]["roles"][2]["floor"] = 100000
        held = decide.decide(self.data, TODAY)
        self.assertEqual(held["queues"], {"primary": [], "secondary": []})
        self.assertEqual(held["preparation_order"], [])
        self.assertIn("refresh-assessment", held["tasks"]["a"]["holds"])
        self.assertTrue(all(t["priority"] is None for t in held["tasks"].values()))

    def test_open_route_with_no_matching_seek_evidence_stays_secondary(self):
        self.data.pop("assessments")
        route = self.data["plan"]["routes"][0]
        self.data["plan"]["routes"].append(dict(route, id="other", preference="open"))
        route["episodes"] = route["episodes"][:1]
        plan = decide.decide(self.data, TODAY)
        self.assertEqual(plan["queues"], dict(primary=["a"], secondary=["b", "c"]))
        self.assertEqual(plan["tasks"]["b"]["priority_basis"], "open-route")
        self.assertEqual(plan["preparation_order"], ["a"])
        route["preference"] = "avoid"
        self.assertEqual(decide.decide(self.data, TODAY)["preparation_order"], [])

    def test_explicit_downgrade_and_supported_fallback(self):
        self.data.pop("assessments")
        for task in self.data["actions"][1:]:
            task.update(priority="secondary")
        for minutes, keys in [(60, ["a"]), (75, ["a","c"]), (25, ["c"])]:
            plan = decide.decide(self.data, TODAY, minutes=minutes)
            self.assertEqual(plan["preparation_order"], keys)
        self.data["actions"][1]["priority"] = "auto-apply"
        with self.assertRaises(ValueError):
            decide.decide(self.data, TODAY)

    def test_the_two_standalone_skills_share_the_same_contract(self):
        for path in ("scripts/assessment.py", "scripts/review_pool.py",
                     "references/assessment-format.md"):
            self.assertEqual((ROOT/"skills/job-search"/path).read_bytes(),
                             (ROOT/"skills/shortlist-jobs"/path).read_bytes())
