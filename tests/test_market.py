"""Offline discovery tests using fictional bakery openings."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "job-search" / "scripts"))
import market

TRACE = ROOT / "examples" / "market.json"
LINK = "https://jobs.example.org/bakery?id="


def trace(*hits):
    return {"queries": [dict(id="q1", lens="capability", query="baking jobs", hits=list(hits))]}


def role(i, label):
    return dict(id=f"r{i}", url=LINK + str(i), label=label)


class MarketTests(unittest.TestCase):
    def setUp(self):
        self.trace = json.loads(TRACE.read_text(encoding="utf-8"))

    def test_generic_plan_matches_example_order(self):
        lenses = dict(capabilities=["bread production", "pastry decoration", "Bread production"],
                      sectors=["hospitality"], geographies=["Brookmere"])
        expected = [{k: q[k] for k in ("id", "query", "lens")} for q in self.trace["queries"]]
        self.assertEqual(market.plan(lenses)["queries"], expected)
        broad = market.plan({"capabilities": ["baking"]})
        self.assertEqual(broad["queries"][0]["query"], "baking jobs")
        for extra in (dict(roles=[]), dict(capabilities=[]), dict(sectors=["name@example.org"])):
            with self.assertRaises(ValueError):
                market.plan({**lenses, **extra})

    def test_every_hit_retained_with_source_and_rank(self):
        data = market.audit(self.trace)
        self.assertEqual(data["counts"], dict(queries=4, run=3, zero=1, raw=5, unique=4,
                         candidates=3, confirmed=1, dispositions=dict(shortlist=1, verify=1, not_assessed=2)))
        self.assertEqual([q["hits"] for q in data["queries"]], [3, 2, 0, None])
        paths = data["groups"][0]["paths"]
        self.assertEqual([(p["query_id"], p["rank"], p["source"]) for p in paths],
                         [("q1", 1, "board"), ("q2", 1, "ats")])
        self.assertEqual(sum(len(g["paths"]) for g in data["groups"]), 5)

    def test_late_bridge_preserves_all_paths_and_hash_routes(self):
        a, b, c = [LINK + str(i) for i in range(3)]
        data = market.audit(trace(dict(url=a), dict(url=b), dict(url=c, aliases=[a, b]),
                                  dict(url=a + "#/jobs/2"), dict(url=a + "#/jobs/3")))
        self.assertEqual(data["groups"][0]["urls"], [a, b, c])
        self.assertEqual([len(g["paths"]) for g in data["groups"]], [3, 1, 1])
        self.assertIsNone(data["groups"][0]["candidate"])

    def test_query_based_reference_ids_survive_tracking_cleanup(self):
        base = "https://example.org/jobs?ref="
        data = market.audit(trace(dict(url=base + "1"), dict(url=base + "2"),
                                  dict(url=base + "1&utm_source=feed")))
        self.assertEqual(data["counts"]["unique"], 2)
        self.assertEqual(data["groups"][0]["urls"], [base + "1"])

    def test_labels_do_not_change_results_or_credit_submissions(self):
        labels = dict(roles=[role(17, "positive"), role(18, "control"),
                             role(19, "positive"), role(20, "unknown"),
                             dict(role(21, "submitted"), aliases=["https://board.example.org/morning-shift"])])
        data = market.audit(self.trace, labels)
        scores = data.pop("evaluation")
        self.assertEqual(data, market.audit(self.trace))
        self.assertEqual(scores["positive"], dict(total=2, hits=1, candidates=1, confirmed=1, shortlisted=1))
        self.assertEqual(scores["control"]["hits"], 1)
        self.assertEqual(scores["control"]["shortlisted"], 0)
        self.assertEqual(scores["unknown"]["total"], 2)
        self.assertEqual(scores["unknown"]["hits"], 1)
        self.assertIsNone(scores["roles"][2]["group"])

    def test_duplicate_labels_or_ambiguous_match_rejected(self):
        same = dict(id="board", url="https://board.example.org/loaf-9", label="positive")
        for roles in ([same, role(17, "positive")], [dict(same, aliases=[LINK + "18"])],
                      [role(500, "positive"), role(500, "unknown")]):
            with self.assertRaises(ValueError):
                market.audit(self.trace, dict(roles=roles))

    def test_private_links_rejected_without_echo(self):
        for url in ("https://secret@jobs.example.org", LINK + "1#access_token=secret",
                    LINK + "2&api_key=secret", LINK + "3&auth%3Dsecret",
                    LINK + "4&sessionid=secret"):
            for hit in (dict(url=url), dict(url=LINK, aliases=[url]), dict(url=LINK, employer_url=url)):
                with self.assertRaises(ValueError) as error:
                    market.audit(trace(hit))
                self.assertNotIn("secret", str(error.exception))

    def test_no_unconfirmed_shortlist_or_conflicting_decision(self):
        for hits in ([dict(url=LINK, disposition="shortlist")],
                     [dict(url=LINK, disposition=d) for d in ("skip", "verify")],
                     [dict(url=LINK, candidate=False, employer_url=LINK)],
                     [dict(url=LINK, source="ats", candidate=1)]):
            with self.assertRaises(ValueError):
                market.audit(trace(*hits))

    def test_cli(self):
        cmd = [sys.executable, "-B", market.__file__]
        result = subprocess.run(cmd + ["audit", str(TRACE)], check=True, capture_output=True, text=True)
        self.assertEqual(json.loads(result.stdout), market.audit(self.trace))
        blocked = subprocess.run(cmd + ["plan", str(TRACE), "--labels", str(TRACE)],
                                 capture_output=True, text=True)
        self.assertNotEqual(blocked.returncode, 0)
        self.assertIn("only after discovery", blocked.stderr)


if __name__ == "__main__":
    unittest.main()
