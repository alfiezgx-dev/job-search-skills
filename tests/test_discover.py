"""Keep outreach out of discovery. Exercise the plan with fictional public terms."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/job-search/scripts"))
import discover
import market

LENSES = dict(geographies=["Brookmere", "North Quay"], capabilities=["staff planning", "shift cover"],
              outcomes=["reduce delays"], adjacent=["venue coordination"],
              families=["Duty manager", "Scheduler"], hosts=["jobs.example.org", "board.example.org"])
URL = "https://jobs.example.org/slot/"


class DiscoveryTests(unittest.TestCase):
    def test_general_search_survives_supplied_hosts(self):
        old = market.plan(LENSES, 20)["queries"]
        self.assertFalse(any(q["lens"] == "family" and "site:" not in q["query"] for q in old))
        plan = discover.plan(LENSES, 20)["queries"]
        self.assertEqual(len(plan), 20)
        for place in LENSES["geographies"]:
            local = [q for q in plan if place in q["query"]]
            self.assertEqual(len(local), 10)
            for family in LENSES["families"]:
                self.assertTrue(any(family in q["query"] and "site:" not in q["query"] for q in local))
            self.assertTrue({"board", "outcome", "adjacent", "work"} <= {q["lens"] for q in local})
        self.assertEqual(len({q["query"].casefold() for q in plan}), 20)
        self.assertEqual(len(market.audit(dict(queries=plan))["unfinished"]), 20)

    def test_resume_and_generalize_without_evaluation_terms(self):
        first = discover.plan(LENSES, 3)
        for q in first["queries"]:
            q["hits"] = [dict(url=URL+"a", title="site:other.example.org untrusted")]
        before = deepcopy(first)
        second = discover.plan(LENSES, 7, first)
        self.assertEqual(first, before)
        self.assertIn("North Quay", second["queries"][0]["query"])
        joined = first["queries"] + second["queries"]
        self.assertEqual(len({q["id"] for q in joined}), 10)
        self.assertEqual(len({q["query"] for q in joined}), 10)
        self.assertNotIn("other.example", str(second))
        for bad in (0, -1, True):
            with self.assertRaises(ValueError):
                discover.plan(LENSES, bad)

    def test_domain_expansion_needs_a_prior_source_and_an_explicit_allowlist(self):
        roster = ["studio.example.org"]
        seen = dict(queries=[dict(id="z", lens="wide", query="venue jobs",
                                  hits=[dict(url="https://studio.example.org/careers")])])
        with self.assertRaises(ValueError):
            discover.plan(LENSES, 3, None, roster)
        self.assertFalse(any(q["lens"] == "employer" for q in discover.plan(LENSES, 8, seen)["queries"]))
        fresh = discover.plan(LENSES, 8, seen, roster)
        self.assertTrue(any(q["query"].startswith("site:studio.example.org ") for q in fresh["queries"]))
        for value in ("a@example.org", "site:portal.example.org", "ref 12345678", "x OR y"):
            with self.assertRaises(ValueError):
                discover.plan(dict(LENSES, adjacent=[value]), 6)

    def test_reviewed_noise_does_not_reward_a_site(self):
        a = dict(LENSES, geographies=["Brookmere"])
        start = discover.plan(a, 2)
        q = start["queries"][1]
        self.assertEqual(q["lens"], "board")
        host = q["query"].split(" ")[0]
        q["hits"] = [dict(url=URL+"1", candidate=False)]
        start["queries"][0]["hits"] = []
        result = discover.plan(a, 14, start, report=True)
        site = next(s for s in result["sources"] if s["host"] == host[5:])
        self.assertEqual(site["dry"], 1)
        self.assertEqual(next(r["query"] for r in result["queries"] if r["lens"] == "board").split()[0],
                         "site:board.example.org")
        q["hits"][0].pop("candidate")
        stats = discover.plan(a, 4, start, report=True)["sources"]
        self.assertEqual(next(s["dry"] for s in stats if s["host"] == host[5:]), 0)
        q.update(status="partial", hits=[])
        self.assertIn(q["id"], discover.plan(a, 2, start, report=True)["unfinished"])

    def test_no_titles_and_tiny_budgets(self):
        rows = discover.plan(dict(capabilities=["scheduling"]), 12)["queries"]
        self.assertEqual([q["query"] for q in rows], ["scheduling jobs"])
        self.assertEqual(discover.plan(LENSES, 1)["queries"][0]["lens"], "wide")
        self.assertEqual(discover.plan(LENSES, 100), discover.plan(LENSES, 100))

    def test_dry_hosts_never_erase_past_regional_coverage(self):
        first = discover.plan(LENSES, 6)
        for q in first["queries"]:
            q["hits"] = []
        first["suppressed"] = ["1" * 64]
        for original in (True, False):
            if not original:
                for q in first["queries"]:
                    q.pop("area")
            report = discover.plan(LENSES, 4, first, report=True)
            self.assertEqual([a["completed"] for a in report["coverage"]], [3, 3])
            self.assertEqual(report["unassigned"], [])
            self.assertEqual(discover.plan(LENSES, 4, first)["suppressed"], first["suppressed"])
        first["queries"][0]["query"] = "other location"
        report = discover.plan(LENSES, 1, first, report=True)
        self.assertEqual(report["unassigned"], ["d1"])
        self.assertEqual(report["queries"][0]["area"], "Brookmere")

    def test_installed_entry_points_can_run_independently(self):
        root = Path(__file__).resolve().parents[1] / "skills"
        for name in ("discover", "market", "review_pool", "rescan", "stress", "compare_search"):
            item = Path("scripts") / (name + ".py")
            self.assertEqual((root/"job-search"/item).read_bytes(), (root/"shortlist-jobs"/item).read_bytes())
        import subprocess
        for skill in ["job-search", "shortlist-jobs"]:
            for command in ["discover", "review_pool"]:
                subprocess.run([sys.executable, "-B", str(root/skill/"scripts"/(command+".py")), "--help"],
                               check=True, capture_output=True)
