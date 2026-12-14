"""Future responsibilities are research leads, never openings or candidate achievements."""
from copy import deepcopy
from datetime import date, timedelta
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "job-search" / "scripts"))
import horizon

TODAY = date(2026, 4, 20)


class HorizonTests(unittest.TestCase):
    def setUp(self):
        plan = json.loads((ROOT / "examples/directions.json").read_text(encoding="utf-8"))
        self.routes = plan["routes"]
        self.route = self.routes[0]
        self.signals = self.route["signals"]
        self.signals[1]["origin"] = "east"
        self.signals[1]["detail"] = "An independent venue funded exception reviews."
        self.item = dict(route="service", shift="Automated reminders leave exceptions for staff.",
                         buyer="Venue operator", decision="Decide when to intervene.",
                         displaced_by="The vendor may handle exceptions.",
                         probe="Check who sets the intervention rules at two venues.",
                         review_on="2026-05-01", terms=["booking exception handling", "service recovery"])

    def current(self):
        return horizon.inspect(self.routes, [self.item], TODAY)["service"]

    def held(self, expected):
        row = self.current()
        self.assertEqual(row["status"], expected)
        self.assertFalse(row["terms"])
        self.assertTrue(row["research_only"] and row["next_step"])

    def test_two_independent_signals_allow_research_only(self):
        old = deepcopy((self.routes, self.item))
        row = self.current()
        self.assertEqual(row["status"], "explore")
        self.assertTrue(row["research_only"])
        self.assertEqual(row["terms"], self.item["terms"])
        self.assertEqual(row["evidence"]["budget"], ["east"])
        self.assertEqual(row["evidence"]["use"], ["west"])
        self.assertEqual(row["review_on"], "2026-05-01")
        self.assertEqual(row["hypothesis"]["displaced_by"], self.item["displaced_by"])
        for excluded in ("kite:17", "preference_source", "jobs", "episodes", "shortlist"):
            self.assertNotIn(excluded, json.dumps(row))
        self.assertEqual(old, (self.routes, self.item))
        self.assertEqual(horizon.inspect(self.routes, [], TODAY), {})

    def test_syndication_and_recruiting_language_are_not_independent_use(self):
        self.signals[1]["origin"] = "WEST"
        self.signals.extend(dict(self.signals[0], kind=k, origin=k, source=k)
                            for k in ("hiring", "pitch"))
        self.held("watch")
        self.assertEqual(self.current()["evidence"]["supporting"], ["west"])
        self.signals[:2] = []
        self.held("watch")

    def test_two_budgets_or_two_users_do_not_prove_both(self):
        self.signals[0]["kind"] = "budget"
        self.held("check-use")
        for signal in self.signals:
            signal["kind"] = "use"
        self.held("check-budget")

    def test_link_cannot_have_two_origins_even_across_routes(self):
        self.signals[0]["source"] = "https://example.org/study?utm_source=a#results"
        copy = dict(self.signals[0], source="https://example.org/study#table", origin="south")
        self.routes[1]["signals"].append(copy)
        with self.assertRaisesRegex(ValueError, "different origins"):
            horizon.inspect(self.routes, [self.item, dict(self.item, route="workshops")], TODAY)
        self.signals.append(copy)
        with self.assertRaisesRegex(ValueError, "different origins"):
            self.current()

    def test_freshness_and_reversal_use_the_same_window(self):
        for age, expected in ((-1, "future"), (181, "old")):
            self.signals[0]["at"] = (TODAY - timedelta(days=age)).isoformat()
            self.held("watch")
            facts = self.current()["evidence"]
            self.assertFalse(facts["use"])
            self.assertEqual(facts["excluded"], [dict(index=0, reason=expected)])
        self.signals[0]["at"] = (TODAY - timedelta(days=180)).isoformat()
        self.assertEqual(self.current()["status"], "explore")
        reversal = dict(self.signals[0], kind="reversal", at="2026-04-20", source="Closure notice")
        self.signals.append(reversal)
        self.held("challenged")
        self.assertEqual(self.current()["evidence"]["contrary"], ["west"])
        reversal["at"] = "2026-04-21"
        self.assertEqual(self.current()["status"], "explore")

    def test_declined_and_unresolved_preferences_override_demand(self):
        self.route["preference"] = "open"
        self.assertEqual(self.current()["status"], "explore")
        self.route["preference"] = "unknown"
        self.held("check-preference")
        self.route["preference"] = "avoid"
        self.held("exclude")

    def test_review_date_and_buyer(self):
        self.item.pop("buyer")
        self.held("identify-buyer")
        for buyer in (None, " ", "Unknown", "TBD", "?"):
            self.item["buyer"] = buyer
            self.held("identify-buyer")
        self.item["buyer"] = "Operator"
        for day in ("2026-04-19", TODAY.isoformat()):
            self.item["review_on"] = day
            self.held("review-due")

    def test_invalid_inputs_cannot_smuggle_an_opening_or_query(self):
        for edit in (dict(route="bogus"), dict(terms=[]), dict(terms=["x@example.org"]),
                     dict(terms=["site:example.org"]), dict(terms=["+1 123456789"]),
                     dict(review_on="2026-04-31"), dict(probe=""), dict(buyer=1),
                     dict(confirmed=True), dict(jobs=["kite:17"])):
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                horizon.inspect(self.routes, [dict(self.item, **edit)], TODAY)
        with self.assertRaises(ValueError):
            horizon.inspect(self.routes, [self.item, dict(self.item, route="SERVICE")], TODAY)
