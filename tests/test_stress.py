"""Offline synthetic checks for frozen assessment diagnostics."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/job-search/scripts"))
import assessment
import stress


def job(key="visits"):
    requirements = [
        dict(id="a", kind="core", need="Schedule visits", basis="Duties A"),
        dict(id="b", kind="core", need="Run workshops", basis="Duties B"),
        dict(id="c", kind="hard", need="Valid certificate", basis="Qualifications")]
    role = dict(key=key, company="Fictional Gallery", role="Visits assistant",
                url="https://jobs.example.org/" + key, requirements=requirements)
    return dict(employer=role, sha256=assessment.freeze(role), goal="Plan school trips",
                gates={"listing": "pass"}, history="new", relevance="target",
                evidence=[dict(id="x", source="Private log", claim="Booked visits", status="verified"),
                          dict(id="y", source="Private log", claim="Hosted sessions", status="verified"),
                          dict(id="z", source="Private log", claim="Current certificate", status="verified")],
                matches=[dict(id=i, match=m, evidence=[e], why="Checked the log")
                         for i, m, e in [("a", "direct", "x"), ("b", "transfer", "y"), ("c", "direct", "z")]],
                development=dict(practice="Plan sessions", importance="preference", responsibility="decide",
                                 question="Who chooses the format?", tradeoff="Less teaching",
                                 duties=[dict(id="b", responsibility="decide", frequency="regular",
                                              basis="Leads weekly sessions")]))


def note(j):
    return dict(key=j["employer"]["key"], sha256=j["sha256"],
                defining=[dict(id="b", scope="wider", basis="A local session vs several teams")])


class StressTests(unittest.TestCase):
    def test_distinct_reversals(self):
        j = job()
        snapshot = deepcopy(j)
        row = stress.analyse([j], [note(j)])["rows"]["visits"]
        self.assertEqual(j, snapshot)
        self.assertEqual(row["priority"], "primary")
        self.assertEqual(set(row["flags"]), {"defining-duty-indirect", "scope-needs-review",
                                             "practice-without-direct-proof", "single-claim-dependent",
                                             "one-authority-reading"})
        outcomes = {m["scenario"]: m["priority"] or m["action"] for m in row["hypothetical_changes"]}
        self.assertEqual(outcomes, {"core-analogy": "secondary", "qualification-unconfirmed": "verify",
                                    "authority-unclear": "secondary"})
        self.assertNotIn("Private log", json.dumps(row))

    def test_concentration_and_independent_support(self):
        j = job()
        j["matches"][1]["match"] = "direct"
        self.assertNotIn("single-claim-dependent", stress.analyse([j])["rows"]["visits"]["flags"])
        j["evidence"][1]["claim"] = "BOOKED  visits"
        row = stress.analyse([j])["rows"]["visits"]
        self.assertIn("single-claim-dependent", row["flags"])
        self.assertIsNone(row["defining"]["scope"])

    def test_required_practice_and_secondary(self):
        j = job()
        j["development"]["importance"] = "required"
        j["secondary"] = dict(anchor="a", gaps=[], reason="Optional", revisit="Check title")
        row = stress.analyse([j])["rows"]["visits"]
        self.assertEqual(row["priority"], "secondary")
        self.assertTrue(all(m["action"] == "verify" for m in row["hypothetical_changes"]))

    def test_no_overrides(self):
        for action, patch in [("skip", dict(gates={"listing": "fail"})),
                              ("skip", dict(relevance="outside")),
                              ("verify", dict(gates={})),
                              ("tracked", dict(history="tracked"))]:
            j = dict(job(), **patch)
            row = stress.analyse([j])["rows"]["visits"]
            self.assertEqual(row["action"], action)
            self.assertEqual(row["hypothetical_changes"], [])
            self.assertIsNone(row["priority"])

    def test_shared_fact(self):
        jobs = [job(k) for k in ["x", "y", "z"]]
        for j in jobs:
            j["matches"][2]["match"] = "transfer"
        jobs[1]["history"] = "unknown"
        jobs[2]["gates"]["schedule"] = "unknown"
        notes = [dict(note(j), checks=[dict(check="hard:c", fact="cert", ask="Certificate current?")])
                 for j in jobs]
        result = stress.analyse(jobs, notes)
        self.assertEqual(result["questions"][0]["sole_check"], ["x"])
        self.assertEqual(result["questions"][0]["other_checks"], ["y", "z"])
        self.assertTrue(all(row["action"] == "verify" for row in result["rows"].values()))
        notes[1]["checks"][0]["ask"] = "Different fact?"
        with self.assertRaises(ValueError):
            stress.analyse(jobs, notes)

    def test_no_stale_review_or_laundering(self):
        j = job()
        for n in [dict(note(j), sha256="old"), dict(note(j), key="elsewhere"),
                  dict(note(j), defining=[dict(id="c", scope="unknown", basis="Not a duty")]),
                  dict(note(j), checks=[dict(check="gate:listing", fact="open", ask="Still open?")])]:
            with self.assertRaises(ValueError):
                stress.analyse([j], [n])
        duplicate = job("other")
        duplicate["employer"]["url"] = j["employer"]["url"] + "?utm_source=board"
        duplicate["sha256"] = assessment.freeze(duplicate["employer"])
        with self.assertRaises(ValueError):
            stress.analyse([j, duplicate])
        j["employer"]["role"] = "Rewritten"
        with self.assertRaises(ValueError):
            stress.analyse([j])


if __name__ == "__main__":
    unittest.main()
