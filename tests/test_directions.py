"""Revisions, market sensitivity and role screening, using only synthetic inputs."""
from copy import deepcopy
from datetime import date
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "job-search" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import directions


class DirectionTests(unittest.TestCase):
    def setUp(self):
        self.as_of = date(2026, 4, 20)
        self.files = [ROOT / "examples" / f"{stem}.json" for stem in ("search", "directions")]
        self.search, self.plan = [json.loads(p.read_text(encoding="utf-8")) for p in self.files]
        self.path, self.other = self.plan["routes"]
        self.first = self.search["evidence"][0]

    def current(self):
        return directions.compare(self.search, self.plan, self.as_of)

    def service(self):
        return self.current()["routes"]["service"]

    def test_one_incident_is_one_example_and_one_origin(self):
        original = deepcopy((self.search, self.plan))
        row = self.service()
        self.assertEqual(row["ability"]["status"], "single-example")
        self.assertEqual(row["ability"]["usable"], ["E1", "E2"])
        self.assertEqual(row["market"]["status"], "one-origin")
        self.assertTrue(row["recheck_outlook"])
        self.assertEqual(row["review"], ["kite:17"])
        self.assertEqual(original, (self.search, self.plan))

    def test_online_interest_cannot_replace_ability(self):
        self.other["signals"][0]["kind"] = "hiring"
        row = self.current()["routes"]["workshops"]
        self.assertEqual(row["jobs"]["lumen:8"]["screen"], "shortlist")
        self.assertEqual(row["market"]["status"], "indirect-only")
        self.assertEqual(row["next_step"], "test-skill")
        self.assertFalse(row["review"])

    def test_independent_episode(self):
        self.search["evidence"].append(dict(id="X", status="verified", source="Class project",
                                             claim="Designed a second reminder exercise at school."))
        self.path["episodes"].append(dict(id="class", evidence=["X"]))
        self.assertEqual(self.service()["ability"]["status"], "repeated")

    def test_no_double_counted_claims(self):
        for episode in [dict(id="PILOT", evidence=["E3"]), dict(id="other", evidence=["E1"]),
                        dict(id="other", evidence=["not-known"]), dict(id="empty", evidence=[])]:
            self.path["episodes"].append(episode)
            with self.assertRaises(ValueError):
                self.current()
            self.path["episodes"].pop()

    def test_partial_or_disputed_bundles_are_withheld(self):
        for delta in [dict(status="inferred"), dict(status="unverified"), dict(source="  ")]:
            self.first.update(dict(status="verified", source="Confirmed"))
            self.first.update(delta)
            row = self.service()
            self.assertEqual(row["ability"]["status"], "unproven")
            self.assertEqual(row["ability"]["check"][0]["check"], ["E1"])
            self.assertFalse(row["review"])

    def test_no_preference_from_competence(self):
        before = self.current()
        self.path["preference"] = "unknown"
        del self.path["preference_source"]
        self.assertEqual(self.service()["next_step"], "check-preference")
        self.path["preference"] = "avoid"
        with self.assertRaises(ValueError):
            self.current()
        self.path["preference_source"] = "Candidate declined this work"
        delta = directions.changes(before, self.current())["service"]
        self.assertEqual(delta["changed"], ["preference"])
        self.assertEqual(delta["removed_from_review"], ["kite:17"])
        self.assertEqual(delta["next_step"], "exclude")

    def test_refused_work_cannot_reappear_under_another_name(self):
        self.other.update(preference="avoid", preference_source="Candidate correction",
                          jobs=["KITE:17"])
        row = self.service()
        self.assertEqual(row["next_step"], "resolve-conflict")
        self.assertEqual(row["conflicts"], ["kite:17"])
        self.assertEqual(row["review"], [])

    def test_unrelated_matches_do_not_supply_a_bridge(self):
        self.path["episodes"][0]["evidence"] = ["E4"]
        row = self.service()
        self.assertEqual(row["jobs"]["kite:17"]["screen"], "shortlist")
        self.assertEqual(row["review"], [])

    def test_blockers_survive_demand(self):
        self.path["signals"][1]["origin"] = "east"
        self.path["jobs"].remove("kite:17")
        row = self.service()
        self.assertEqual(row["market"]["status"], "multiple-origins")
        self.assertFalse(row["recheck_outlook"])
        self.assertEqual(row["next_step"], "check-requirements")
        self.assertFalse(row["review"])
        self.assertEqual({j["screen"] for j in row["jobs"].values()}, {"tracked", "skip", "verify"})

    def test_reversal_changes_outlook_only(self):
        before = self.current()
        self.path["signals"].append(dict(kind="reversal", at="2026-04-18", origin="west",
                                           source="Updated budget", detail="The buyer cancelled."))
        row = self.service()
        self.assertEqual(row["market"]["status"], "challenged")
        self.assertEqual(row["review"], ["kite:17"])
        self.assertEqual(directions.changes(before, self.current())["service"]["changed"], ["market"])

    def test_review_intervals_are_separate(self):
        self.path["signals"][0]["at"] = "2024-01-01"
        self.path["signals"][1]["at"] = "2026-04-21"
        row = self.service()
        self.assertEqual(row["market"]["status"], "unknown")
        self.assertEqual([x["reason"] for x in row["market"]["excluded"]], ["old", "future"])
        self.assertEqual(row["review"], ["kite:17"])
        self.as_of = date(2026, 4, 30)
        self.assertEqual(self.service()["market"]["status"], "one-origin")
        self.assertFalse(self.service()["review"])

    def test_syndication_and_invalid_signals(self):
        first, second = self.path["signals"]
        first["source"] = "https://example.org/case"
        second.update(origin="east", source="https://example.org/case?utm_source=reprint")
        with self.assertRaises(ValueError):
            self.current()
        for delta in [dict(source=""), dict(at="2026-02-31"), dict(kind="certain"),
                      dict(origin=""), dict(detail=" "), dict(source="https://example.org/a?token=x")]:
            self.path["signals"] = [dict(first, **delta)]
            with self.assertRaises(ValueError):
                self.current()

    def test_no_openings_is_valid(self):
        self.search["jobs"] = []
        for route in self.plan["routes"]:
            route["jobs"] = []
        self.assertEqual(self.service()["next_step"], "explore")
        self.assertEqual(self.service()["review"], [])

    def test_reject_stale_links_and_duplicate_jobs(self):
        for key in ["no:such", "Kite:17"]:
            self.path["jobs"].append(key)
            with self.assertRaises(ValueError):
                self.current()
            self.path["jobs"].pop()

    def test_correction_retires_only_affected_work(self):
        before = self.current()
        self.first["status"] = "unverified"
        result = directions.changes(before, self.current())
        self.assertEqual(list(result), ["service"])
        self.assertEqual(result["service"]["removed_from_review"], ["kite:17"])
        self.assertEqual(result["service"]["next_step"], "test-skill")
        self.assertEqual(directions.changes(self.current(), before)["service"]["added_to_review"], ["kite:17"])

    def test_new_and_retired_paths(self):
        before = self.current()
        self.other["id"] = "writing"
        self.assertEqual(directions.changes(before, self.current()),
                         {"workshops": {"route": "retired"}, "writing": {"route": "added"}})

    def test_prose_fields_and_schema(self):
        for key in ("question", "alternative", "problem", "experiment", "reconsider", "change"):
            old = self.path.pop(key)
            with self.assertRaises(ValueError):
                self.current()
            self.path[key] = old
        self.other["id"] = "SERVICE"
        with self.assertRaises(ValueError):
            self.current()

    def test_cli_matches_private_comparison(self):
        out = subprocess.check_output([sys.executable, SCRIPTS / "directions.py", *self.files,
                                       "--as-of", str(self.as_of), "--before", *self.files])
        self.assertEqual(json.loads(out), dict(self.current(), changes={}))
        self.assertNotIn(self.first["claim"], out.decode())
