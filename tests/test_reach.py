"""Plan public searches from private interview decisions and inspect missed leads offline."""
from copy import deepcopy
from datetime import date, timedelta
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/job-search/scripts"))
import reach

AS_OF = date(2026, 4, 20)
SESSION = ROOT / "examples/interview.json"
BASE = "https://jobs.example.org/museum/"


def trace(*hits):
    return {"queries": [dict(id="r1", lens="board", query="museum work", hits=list(hits))]}


def hit(key, **fields):
    return dict(url=BASE + key, **fields)


class ReachTests(unittest.TestCase):
    def setUp(self):
        self.session = json.loads(SESSION.read_text(encoding="utf-8"))
        self.spec = dict(geographies=["Brookmere", "North Quay"],
                         hosts=["jobs.example.org", "boards.example.org"], paths=[
            dict(route="visits", families=["education officer", "group coordinator"],
                 work=["organise school trips"], adjacent=["tour coordinator"], context="museum",
                 signals=[["school", "classes"], ["visits", "bookings"]]),
            dict(route="records", families=["archive assistant", "collections officer"],
                 work=["check collection inventories"], adjacent=["cataloguer"],
                 signals=[["audit", "compare"], ["labels", "register"]])])

    def plan(self, **kwargs):
        return reach.run(self.spec, self.session, AS_OF, **kwargs)

    def test_one_search_per_region_and_route_on_a_small_budget(self):
        result = self.plan(budget=4)
        self.assertEqual(len(result["queries"]), 4)
        self.assertEqual({(c["route"], c["area"]) for c in result["coverage"]},
                         {(r, a) for r in ("visits", "records") for a in self.spec["geographies"]})
        self.assertTrue(all(len(c["planned"]) == 1 for c in result["coverage"]))
        first_two = [q["query"] for q in result["queries"][:2]]
        for area in self.spec["geographies"]:
            self.assertTrue(any(area in q for q in first_two))

    def test_new_interest_changes_the_first_search_without_adding_proof(self):
        self.spec.pop("hosts")
        self.assertIn("archive assistant", self.plan(budget=1)["queries"][0]["query"])
        self.session["sources"].append(dict(id="p", kind="preference", note="I enjoy trips."))
        self.session["routes"][0]["want"] = dict(state="yes", ref="p")
        result = self.plan(budget=1)
        self.assertIn("education officer", result["queries"][0]["query"])
        self.assertNotIn("site:", result["queries"][0]["query"])
        self.assertEqual(result["checks"]["visits"], "find-evidence")

    def test_scope_and_private_evidence_stay_separate(self):
        self.spec["paths"][0]["areas"] = ["Brookmere"]
        self.session["sources"][0]["note"] = "Private incident with colleague@example.org"
        original = deepcopy((self.spec, self.session))
        result = self.plan(budget=200)
        self.assertEqual(original, (self.spec, self.session))
        self.assertEqual(result["checks"], {"visits": "find-evidence", "records": "test-interest"})
        self.assertEqual({q["lens"] for q in result["queries"]}, {"work", "wide", "family", "adjacent"})
        words = [q["query"] for q in result["queries"]]
        for host in self.spec["hosts"]:
            self.assertTrue(any(q.startswith("site:" + host) for q in words))
        self.assertTrue(any(not q.startswith("site:") for q in words))
        self.assertFalse(any("school trips" in q and "North Quay" in q for q in words))
        for private in ["colleague@example.org", "orchard:12", "mill:27", "cv2", "responsibility"]:
            self.assertNotIn(private, json.dumps(result))

    def test_refused_or_blocked_directions_do_not_reappear_in_the_queue(self):
        self.session["sources"].extend([
            dict(id="decision", kind="preference", note="No group visits."),
            dict(id="access", kind="check", note="Unavailable.", dated="2026-04-19")])
        self.session["routes"][0]["want"] = dict(state="no", ref="decision")
        pool = trace(hit("1", title="School visits"), hit("2", duties="Audit labels"))
        first = self.plan(trace=pool)
        self.assertEqual(first["set_aside"], ["visits"])
        self.assertEqual(first["total"], 1)
        self.assertEqual(first["review"][0][0]["route"], "records")
        self.assertNotIn("education officer", json.dumps(first["queries"]))
        self.session["routes"][1]["access"] = dict(state="blocked", ref="access")
        last = self.plan(trace=pool)
        self.assertEqual((last["queries"], last["review"], last["coverage"]), ([], [], []))

    def test_use_original_access_date_and_reject_stale_or_future_snapshot(self):
        self.session["sources"].extend([
            dict(id="choice", kind="preference", note="Interested in archives."),
            dict(id="right", kind="check", note="Access checked.", dated="2026-04-13")])
        self.session["routes"][1].update(want=dict(state="yes", ref="choice"),
                                         access=dict(state="clear", ref="right"))
        self.assertEqual(self.plan()["checks"]["records"], "compare")
        tomorrow = reach.run(self.spec, self.session, AS_OF + timedelta(days=1))
        self.assertEqual(tomorrow["checks"]["records"], "check-access")
        for age in (-1, 8):
            with self.assertRaises(ValueError):
                reach.run(self.spec, self.session, AS_OF + timedelta(days=age))

    def test_rescan_keeps_unfinished_queries_visible_and_avoids_reissuing(self):
        prior = self.plan(budget=4)["queries"]
        prior[0].update(status="complete", hits=[])
        prior[1].update(status="partial", hits=[hit("job")])
        prior[2].update(status="failed")
        prior[3]["query"] = prior[3]["query"].upper()
        result = self.plan(trace={"queries": prior}, budget=6)
        self.assertEqual(set(result["unfinished"]), {q["id"] for q in prior[1:]})
        self.assertEqual(sum(c["completed"] for c in result["coverage"]), 1)
        self.assertEqual(len(result["queries"]), 6)
        for key in ("id", "query"):
            combined = [q[key].casefold() for q in prior + result["queries"]]
            self.assertEqual(len(set(combined)), len(combined))

    def test_review_uses_one_excerpt_per_link_and_keeps_alternate_titles(self):
        pool = trace(hit("1", title="Audit labels"), hit("1?utm_source=repost", title="Audit labels"),
                     hit("2", title="Venue host", duties="Organise BOOKINGS for classes."),
                     hit("3", title="Classes", duties="Match bookings"),
                     hit("4", title="Audit labels", candidate=False),
                     hit("5", title="Audit labels", disposition="tracked"),
                     hit("6", title="Audit labels", disposition="skip"),
                     hit("7", title="Auditing labels"), hit("8", title="School"),
                     hit("8", title="Bookings"))
        report = self.plan(trace=pool, limit=1)
        self.assertEqual(report["total"], 2)
        self.assertEqual(len(report["review"]), 1)
        entries = [item for group in self.plan(trace=pool)["review"] for item in group]
        self.assertEqual({(r["url"], r["field"], r["route"]) for r in entries},
                         {(BASE + "1", "title", "records"), (BASE + "2", "duties", "visits")})
        self.assertTrue(all(r["concepts"] == [1, 2] for r in entries))

    def test_multiple_directions_consume_only_one_review_slot_per_role(self):
        pool = trace(hit("1", title="School visits", duties="Audit the register"),
                     hit("1", title="School visits", duties="Audit labels", source="employer"))
        result = self.plan(trace=pool)
        self.assertEqual(result["total"], 1)
        self.assertEqual({r["route"] for r in result["review"][0]}, {"records", "visits"})
        self.assertTrue(all(r["source"] == "employer" for r in result["review"][0]))

    def test_casefolded_queries_and_nonoverlapping_concepts(self):
        self.spec["paths"][0]["work"] += ["ORGANISE  school trips"]
        searches = [q["query"].casefold() for q in self.plan(budget=200)["queries"]]
        self.assertEqual(len(searches), len(set(searches)))
        self.assertEqual(len(reach.matches("School visits", [["school visits"], ["visits"]])), 1)
        self.assertEqual(reach.matches("复核馆藏登记", [["馆藏"], ["登记"]]), [1, 2])

    def test_reject_incomplete_maps_unrelated_areas_and_unsafe_terms(self):
        for changes in (dict(areas=["Elsewhere"]), dict(route="absent"), dict(signals=[["audit"]]),
                        dict(signals=[["audit"], ["Audit"]]), dict(work=[]), dict(private_notes="xx")):
            spec = deepcopy(self.spec)
            spec["paths"][0].update(changes)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                reach.run(spec, self.session, AS_OF)
        paths = self.spec["paths"]
        for changes in (dict(paths=paths[:1]), dict(paths=paths * 2), dict(hosts=["jobs.example.org/apply"]),
                        dict(geographies=[])):
            with self.assertRaises(ValueError):
                reach.run(dict(self.spec, **changes), self.session, AS_OF)
        for term in ("name@example.org", "site:intranet", "012 34 56 78", "jobs.example.org", "a" * 91):
            self.spec["paths"][0]["families"] = [term]
            with self.assertRaises(ValueError):
                self.plan()
        for changes in (dict(limit=True), dict(budget=0), dict(limit=-1)):
            with self.assertRaises(ValueError):
                self.plan(**changes)

    def test_related_work_and_conflicting_preferences_across_reposts(self):
        self.spec["paths"][1]["cautions"] = ["retail", "cold calling"]
        pool = trace(hit("1", title="Audit labels"),
                     hit("1", duties="Responsible for retail sales"),
                     hit("2", title="Inventory assistant", duties="Audit the register"))
        report = self.plan(trace=pool)
        self.assertNotIn("retail", json.dumps(report))
        front, back = [group[0] for group in report["review"]]
        self.assertEqual(front["evidence"], "demonstrated")
        self.assertEqual(front["interest"], "unknown")
        self.assertEqual(front["field"], "duties")
        self.assertEqual(back["cautions"], [1])
        self.assertEqual(report["total"], 2)

    def test_one_query_rescan_serves_the_other_region(self):
        first = self.plan(budget=1)["queries"]
        first[0]["hits"] = []
        next_query = self.plan(trace=dict(queries=first), budget=1)["queries"][0]
        self.assertIn("North Quay", next_query["query"])

    def test_cli_exports_queries_only_by_default(self):
        with tempfile.TemporaryDirectory() as folder:
            spec = Path(folder) / "map.json"
            spec.write_text(json.dumps(self.spec), encoding="utf-8")
            pool = Path(folder) / "trace.json"
            data = trace(hit("7", title="School visits"))
            pool.write_text(json.dumps(data), encoding="utf-8")
            cmd = [sys.executable, "-B", reach.__file__, spec, SESSION, "--trace", pool,
                   "--as-of", AS_OF.isoformat(), "--budget", "5"]
            full = self.plan(trace=data, budget=5)
            self.assertEqual(json.loads(subprocess.check_output(cmd)), {"queries": full["queries"]})
            self.assertEqual(json.loads(subprocess.check_output(cmd + ["--report"])), full)
            spec.write_text('{"paths": [], "paths": []}', encoding="utf-8")
            bad = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(bad.returncode, 0)
            self.assertFalse(bad.stdout)
            self.assertNotIn("Traceback", bad.stderr)


if __name__ == "__main__":
    unittest.main()
