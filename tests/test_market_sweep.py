"""Review overlooked public links without importing decisions or application history."""
from pathlib import Path
import copy
import json
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "job-search" / "scripts"))
import market


def hit(n, **details):
    return dict(url="https://jobs.example.org/open/" + str(n), **details)


def route(key, *hits):
    return dict(id=key, lens=key, query="work " + key, hits=list(hits))


def sample():
    return dict(queries=[
        route("work", hit(1, source="ats"), hit(2, title="Night Baker"),
              hit(9, title="Head baker", disposition="tracked"), hit(4, candidate=False)),
        route("field", hit(5, title="Bakery", aliases=[hit(2)["url"]]),
              hit(6, title="Site lead", source="employer"),
              hit(7, title="Baker", disposition="skip"), hit(8, disposition="verify")),
        route("quiet"), dict(id="later", lens="quiet", query="more jobs")])


class SweepTests(unittest.TestCase):
    def test_outcome_and_adjacent_search_each_area_independently(self):
        plan = market.plan(dict(capabilities=["bread production"], outcomes=["reduce spoilage"],
                                adjacent=["line lead", "REDUCE SPOILAGE"], geographies=["East", "West"]))
        self.assertEqual(len(plan["queries"]), 6)
        self.assertEqual([q["query"] for q in plan["queries"]][-4:],
                         ["reduce spoilage East jobs", "reduce spoilage West jobs",
                          "line lead East jobs", "line lead West jobs"])

    def test_small_budget_covers_routes_and_preserves_every_matching_heading(self):
        initial = sample()
        original = copy.deepcopy(initial)
        result = market.sweep(initial, 2, ["bake", "lead"])
        self.assertEqual(initial, original)
        self.assertEqual(result["pending"], 3)
        self.assertEqual(result["untitled"], 1)
        self.assertEqual(result["remaining"], 1)
        self.assertEqual([item["lens"] for item in result["review"]], ["work", "field"])
        self.assertEqual(len(result["skim"]), 2)
        self.assertEqual(result["skim"][0]["headings"], ["Night Baker", "Bakery"])
        self.assertEqual(result["review"][0]["routes"], ["work", "field"])
        self.assertEqual(result["coverage"]["quiet"]["empty"], 1)
        self.assertEqual(result["coverage"]["quiet"]["unrun"], 1)
        self.assertEqual(market.sweep(initial, 1, ["bake", "lead"])["skim"], result["skim"])

    def test_uncategorized_heads_still_appear_and_decisions_stay_final(self):
        result = market.sweep(sample(), 200, ["bake"])
        self.assertEqual(result["remaining"], 0)
        self.assertEqual({r["url"] for r in result["review"]}, {hit(i)["url"] for i in [1, 2, 6]})
        self.assertEqual(result["coverage"]["work"]["groups"], 4)
        self.assertEqual(result["coverage"]["field"]["groups"], 4)
        self.assertEqual(market.sweep(dict(queries=[]))["review"], [])
        self.assertEqual(market.sweep(dict(queries=[route("a", hit(1), hit(2, title="Baker"),
                         hit(3, title="Baker"))]), 2, ["bake"])["review"][1]["url"], hit(1)["url"])

    def test_duplicate_links_do_not_create_independent_sources_or_quota(self):
        a = route("a", hit(1), hit(1), hit(1))
        b = route("b", hit(1), hit(2))
        out = market.sweep(dict(queries=[a, b]), 8)
        self.assertEqual([item["routes"] for item in out["review"]], [["a", "b"], ["b"]])
        self.assertEqual(out["pending"], 2)

    def test_stages_describe_misses_without_changing_original_decisions(self):
        trace = sample()
        trace["queries"][0]["hits"].extend([hit(10, candidate=True),
            hit(11, employer_url=hit(11)["url"]), hit(12, employer_url=hit(12)["url"],
            disposition="shortlist")])
        roles = [dict(hit(n), id="r" + str(n), label="submitted") for n in [0,1,4,7,9,10,11,12]]
        scored = market.audit(trace, dict(roles=roles))
        e = scored.pop("evaluation")
        self.assertEqual(scored, market.audit(trace))
        self.assertEqual(e["positive"]["total"], 0)
        self.assertEqual([r["checkpoint"] for r in e["roles"]], [
            "not-found", "not-reviewed", "screened-out", "skip", "tracked", "unconfirmed", "review", "shortlist"])

    def test_privacy_and_limits(self):
        for term in ["a@b.org", "https://example.org"]:
            with self.assertRaises(ValueError):
                market.sweep(sample(), focus=[term])
        for title in ["a@b.org", "https://example.org", "token=abc", "line\nbreak"]:
            with self.assertRaises(ValueError) as err:
                market.sweep(dict(queries=[route("a", hit(1, title=title))]))
            self.assertNotIn(title, str(err.exception))
        for limit in [True, -1, 0, "4"]:
            with self.assertRaises(ValueError):
                market.sweep(sample(), limit)

    def test_sweep_cli_forbids_reference_data(self):
        base = [sys.executable, "-B", market.__file__, "sweep", ROOT / "examples/market.json"]
        good = subprocess.run(base + ["--focus", "pastry"], check=True, capture_output=True)
        self.assertEqual(json.loads(good.stdout)["pending"], 1)
        for args in [["--labels", "held-out.json"], ["--limit", "0"]]:
            self.assertNotEqual(subprocess.run(base + args, capture_output=True).returncode, 0)


class PlannerTests(unittest.TestCase):
    def setUp(self):
        self.data = dict(capabilities=["bread production"], geographies=["East", "West"],
                         families=["Head baker", "Shift lead", "Bread maker", "Pastry chef"],
                         hosts=["cooks.example.org", "bakes.example.org"],
                         outcomes=["reduce food waste", "batch yield"], adjacent=["quality supervisor"])

    def test_budget_rotates_sites_roles_and_regions(self):
        q = market.plan(self.data, 12)["queries"]
        self.assertEqual(len(q), 12)
        self.assertEqual([x["query"].split()[-2] for x in q], ["East", "West"] * 6)
        self.assertEqual([x["lens"] for x in q[::2]],
                         ["family", "family", "outcome", "family", "family", "adjacent"])
        self.assertEqual(q[0]["query"], 'site:cooks.example.org "Head baker" East jobs')
        self.assertEqual(q[2]["query"], 'site:bakes.example.org "Shift lead" East jobs')
        self.assertNotIn("baker", q[4]["query"])

    def test_exhaustion_preserves_all_queries_without_repetition(self):
        full = market.plan(self.data)["queries"]
        budget = market.plan(self.data, 1000)["queries"]
        self.assertEqual(len(full), 24)
        self.assertEqual(len({q["query"] for q in budget}), 24)
        self.assertEqual({q["query"] for q in full}, {q["query"] for q in budget})
        self.assertEqual(market.plan(dict(capabilities=["mix", "Mix"]), 20),
                         market.plan(dict(capabilities=["mix"])))

    def test_host_guard_and_budget(self):
        for host in ["https://example.org", "a.example.org/1", "localhost", "a@b.org", "127.0.0.1",
                     "jobs.example.org?token=x", "*.example.com", "jobs.example.com job"]:
            with self.assertRaises(ValueError):
                market.plan(dict(self.data, hosts=[host]))
        for bad in [0, False, -3, 5.2]:
            with self.assertRaises(ValueError):
                market.plan(self.data, bad)
        with self.assertRaises(ValueError):
            market.plan(dict(self.data, families=[]))

    def test_one_host_and_two_regions_need_no_repetition(self):
        q = market.plan(dict(self.data, hosts=["a.example.org"], families=["baker"]), 8)["queries"]
        self.assertEqual(sum(r["lens"] == "family" for r in q), 2)
        self.assertEqual(len(q), 8)
        self.assertEqual(q[2]["lens"], "outcome")

    def test_context_is_optional_and_stays_out_of_exploratory_queries(self):
        items = market.plan(dict(self.data, context="bakery"), 6)["queries"]
        self.assertIn("bakery", items[0]["query"])
        self.assertNotIn("bakery", items[-1]["query"])
        with self.assertRaises(ValueError):
            market.plan(dict(self.data, context="private@example.org"))
