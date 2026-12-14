"""Regression cases for contradictions between independent stages."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "benchmarks"))
from hour import TODAY, decide, fixture, page_data


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.data = fixture()
        self.route = dict(id="service", jobs=["a", "b", "c"], want="yes", access="clear",
                          can="transfer", future="unknown", access_checked=TODAY.isoformat())
        self.data["brief"] = dict(version=1, routes=[self.route], as_of=TODAY.isoformat())

    def plan(self):
        return decide.decide(self.data, TODAY)

    def test_published_choices_come_from_the_planner(self):
        self.assertEqual((ROOT/"docs/hour-data.js").read_text(encoding="utf-8"), page_data())

    def test_vacancies_distinguished_only_by_ref_survive_every_step(self):
        for job, quote in zip(self.data["search"]["jobs"], self.data["pay"]["observations"]):
            url = "https://jobs.example.org/apply?ref=" + job["key"]
            job["url"] = url + "&utm_campaign=jobs"
            quote["source"] = url
        self.assertEqual(self.plan()["chosen"]["keys"], ["b", "c"])

    def test_changed_mind_and_access_stop_research_as_well_as_preparation(self):
        self.assertTrue(self.plan()["horizon"]["service"]["terms"])
        for want, access in (("no", "clear"), ("yes", "blocked"), ("maybe", "unknown")):
            self.route.update(want=want, access=access)
            result = self.plan()
            self.assertFalse(result["chosen"]["keys"])
            self.assertFalse(result["horizon"]["service"]["terms"])

    def test_brief_moved_jobs_to_a_new_route(self):
        self.route.update(want="no", jobs=["a"])
        self.data["brief"]["routes"].append(dict(self.route, id="other", jobs=["b","c"], want="yes"))
        result = self.plan()
        self.assertFalse(result["chosen"]["keys"])
        self.assertIn("reconcile-listing", result["tasks"]["b"]["holds"])
        self.assertEqual(result["horizon"]["service"]["status"], "exclude")

    def test_stale_brief_with_no_vacancies_cannot_drive_new_search(self):
        self.route["jobs"] = []
        self.data["plan"]["routes"][0]["jobs"] = []
        self.data["brief"]["as_of"] = "2026-04-04"
        self.assertFalse(self.plan()["horizon"]["service"]["terms"])

    def test_prepared_work_is_not_a_new_task(self):
        self.data["history"]["applications"].append(dict(key="B", family="operations",
            level="mid", geography="gb", events=[dict(stage="prepared", at=TODAY.isoformat())]))
        result = self.plan()
        self.assertIn("already-prepared", result["tasks"]["b"]["holds"])
        self.assertEqual(result["chosen"]["keys"], ["a"])

    def test_conflicting_target_distinct_from_ability_to_prepare(self):
        self.data["pay"]["roles"][1].update(company=" ELM ", target=31000)
        result = self.plan()["tasks"]["b"]
        self.assertFalse(result["holds"])
        self.assertIn("conflict", result["quote_check"]["guidance"])
        self.assertNotIn("31000", repr(result))

    def test_pay_placement_rechecks_the_whole_bundle_without_changing_the_floor(self):
        evidence = self.data["search"]["evidence"]
        claim = dict(id="scope", claim="Owned reconciliation", source="Private record", status="verified")
        evidence.append(claim)
        pay = self.data["pay"]
        pay["evidence"] = deepcopy(evidence)
        role = pay["roles"][1]
        role.update(target=35500, scope_proof=["eb", "scope"])
        current = self.plan()
        advice = current["tasks"]["b"]["quote_check"]
        self.assertIn("matched responsibility", advice["guidance"])
        self.assertNotIn("review", advice)
        for change in (dict(claim="Only forwarded reminders"), dict(source="Different record"),
                       dict(status="unverified"), None):
            with self.subTest(change=change):
                evidence[3:] = [dict(claim, **change)] if change else []
                original = deepcopy(self.data)
                result = self.plan()
                self.assertEqual(self.data, original)
                self.assertEqual(result["chosen"], current["chosen"])
                quote = result["tasks"]["b"]["quote_check"]
                self.assertEqual(quote["review"], "refresh-pay-proof")
                self.assertIn("Establish comparable responsibilities", quote["guidance"])
                self.assertNotIn("Private record", repr(result))
                self.assertNotIn("35500", repr(result))
        role["floor"] = 40000
        held = self.plan()["tasks"]["b"]
        self.assertIn("pay-fail", held["holds"])
        self.assertIn("ceiling", held["quote_check"]["guidance"])
        self.assertEqual(held["quote_check"]["review"], "refresh-pay-proof")
        evidence.append(claim)
        role["floor"] = 34000
        self.assertEqual(self.plan(), current)

    def test_rights_record_blocks_the_affected_job_and_never_waives_a_hold(self):
        forms = []
        for key in "abc":
            facts = dict(key=key, market="west", checked=TODAY.isoformat(), confirmed=True,
                         basis="granted", authorized_now="yes", sponsor_at_start="no",
                         sponsor_future="unknown")
            item = dict(question="Can you start without employer sponsorship?",
                        kind="sponsor_at_start", polarity="inverse", selected="yes", readback="yes")
            forms.append(dict(key=key, market="west", facts=facts, questions=[item]))
        self.data["work_rights"] = forms
        self.assertEqual(self.plan()["chosen"]["keys"], ["b","c"])
        forms[1]["questions"][0]["readback"] = "no"
        plan = self.plan()
        self.assertIn("work-rights", plan["tasks"]["b"]["holds"])
        self.assertEqual(plan["chosen"]["keys"], ["a"])
        self.assertNotIn("Can you start", str(plan))
        forms.pop(0)
        self.data["search"]["jobs"][2]["gates"]["access"] = "unknown"
        self.assertIn("missing-work-rights", self.plan()["tasks"]["a"]["holds"])
        self.assertFalse(self.plan()["chosen"]["keys"])

    def test_confirmed_eligibility_feedback_prompts_an_audit_without_changing_salary(self):
        current = self.plan()
        self.data["notes"][0]["reason"] = "eligibility"
        updated = self.plan()
        self.assertEqual(updated["tasks"], current["tasks"])
        self.assertIn("wording", updated["feedback"]["experiments"][0]["action"])
        self.assertEqual(updated["feedback"]["process_checks"][0]["note_indices"], [0])
