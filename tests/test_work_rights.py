"""Form checks compare private confirmations and readback. They cannot certify eligibility."""

from copy import deepcopy
from datetime import date, timedelta
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills/job-search"
sys.path.insert(0, str(SKILL / "scripts"))
import work_rights
sys.path.insert(0, str(SKILL.parents[1] / "benchmarks"))
from hour import decide, fixture

TODAY = date(2026, 4, 20)


def question(wording, kind, value, polarity="direct"):
    return dict(question=wording, kind=kind, polarity=polarity, selected=value, readback=value)


class WorkRightsTests(unittest.TestCase):
    def setUp(self):
        self.facts = dict(key="demo:1", market="local-market", checked=TODAY.isoformat(),
                          confirmed=True, basis="granted", authorized_now="yes",
                          sponsor_at_start="no", sponsor_future="unknown")
        self.item = question("Can you start without employer sponsorship?", "sponsor_at_start", "yes", "inverse")
        self.data = dict(key="DEMO:1", market="local-market", facts=self.facts, questions=[self.item])

    def result(self):
        return work_rights.check_form(self.data, TODAY)

    def test_inverse_direct_and_private_output(self):
        self.data["questions"].extend([
            question("Are you currently authorized to work here?", "authorized_now", "yes"),
            question("Do you need sponsorship to start?", "sponsor_at_start", "no"),
            question("Are you unable to work here now?", "authorized_now", "no", "inverse")])
        original = deepcopy(self.data)
        self.assertEqual(self.result(), dict(key="demo:1", status="clear", review_only=True, issues=[],
                         questions=[dict(index=i, status="clear", issues=[]) for i in range(4)]))
        self.assertEqual(self.data, original)

    def test_future_unknown_is_not_no(self):
        self.data["questions"].append(question("Will you require sponsorship in future?", "sponsor_future", "no"))
        self.assertEqual(self.result()["questions"][1]["issues"], ["confirm-fact"])
        self.assertEqual(self.result()["status"], "hold")
        self.facts["sponsor_future"] = "yes"
        self.assertEqual(self.result()["questions"][1]["issues"], ["option-conflict"])
        self.data["questions"][1].update(selected="yes", readback="yes")
        self.assertEqual(self.result()["status"], "clear")

    def test_combined_question_is_logical_or(self):
        for start, future, choice in product(("yes", "no"), ("yes", "no", "unknown"), ("yes", "no")):
            with self.subTest(start=start, future=future, choice=choice):
                self.facts.update(sponsor_at_start=start, sponsor_future=future)
                self.data["questions"] = [question("Will you need sponsorship now or in the future?",
                                                   "sponsor_ever", choice)]
                valid = "yes" in (start, future) if choice == "yes" else start == future == "no"
                self.assertEqual(self.result()["status"], "clear" if valid else "hold")

    def test_present_and_any_time_need_both_periods_even_when_the_form_reads_back_no(self):
        for wording in (
            "Do you currently require employer sponsorship, or will you need it at any point during employment?",
            "Will you require sponsorship now or at any time?",
            "Do you need any employer sponsorship now or later?",
            "Do you now, or at any stage in the future, need visa sponsorship?",
            "At any time during employment or at the start, will you require sponsorship?",
            "Will you need sponsorship at any point during employment?"):
            with self.subTest(wording=wording):
                self.facts["sponsor_future"] = "yes"
                item = question(wording, "sponsor_at_start", "no")
                self.data["questions"] = [item]
                self.assertEqual(self.result()["questions"][0]["issues"], ["review-wording"])
                item["kind"] = "sponsor_ever"
                self.assertEqual(self.result()["questions"][0]["issues"], ["option-conflict"])
                item.update(selected="yes", readback="yes")
                self.assertEqual(self.result()["status"], "clear")
                self.facts["sponsor_future"] = "unknown"
                self.assertEqual(self.result()["questions"][0]["issues"], ["confirm-fact"])

    def test_future_only_is_not_a_combined_question(self):
        self.facts.update(sponsor_at_start="yes", sponsor_future="no")
        item = question("Will you require sponsorship at any point in the future?", "sponsor_future", "no")
        self.data["questions"] = [item]
        self.assertEqual(self.result()["status"], "clear")
        item.update(kind="sponsor_ever", selected="yes", readback="yes")
        self.assertEqual(self.result()["questions"][0]["issues"], ["review-wording"])

    def test_timing_polarity_compounds_and_unclear_wording(self):
        self.facts["sponsor_future"] = "no"
        for item in (
            question("Do you need sponsorship to start?", "sponsor_at_start", "yes", "inverse"),
            question("Can you start without sponsorship?", "sponsor_at_start", "no"),
            question("Do you require sponsorship?", "sponsor_at_start", "no"),
            question("Do you have the right to work here without sponsorship?", "sponsor_at_start", "yes", "inverse"),
            question("Do you have a visa and will you need sponsorship later?", "sponsor_future", "no"),
            question("Do you have a permanent right to work?", "authorized_now", "yes"),
            question("Are you authorized at the start date?", "authorized_now", "yes"),
            question("Will you need sponsorship now or later?", "sponsor_at_start", "no"),
            question("Will you need sponsorship now and later?", "sponsor_ever", "no"),
            question("Do you need visa or employer sponsorship now and later?", "sponsor_ever", "no"),
            question("Do you need sponsorship now and/or at any time?", "sponsor_ever", "no"),
            question("Do you need sponsorship now or after 12 months?", "sponsor_at_start", "no"),
            question("Will you require sponsorship at any time in the next 12 months?", "sponsor_ever", "no"),
            question("Do you need sponsorship now or will you need it?", "sponsor_at_start", "no"),
            question("Are you authorized throughout this contract?", "authorized_now", "yes"),
            question("Can you work for any employer now?", "authorized_now", "yes"),
            question("Can you legally work now or will you need sponsorship later?", "sponsor_ever", "no"),
            question("Can you start without sponsorship for the duration?", "sponsor_at_start", "yes", "inverse"),
            question("Have you ever needed sponsorship?", "sponsor_ever", "no"),
            question("Will you need sponsorship later?", "sponsor_at_start", "no"),
            question("Will you ever need sponsorship?", "sponsor_at_start", "no"),
            question("Can you not start without sponsorship?", "sponsor_at_start", "yes", "inverse"),
            question("Question", "ambiguous", "yes"), question("Question", [], "yes"),
            question("Question", "authorized_now", "yes", "ambiguous"),
            question(" ", "authorized_now", "yes")):
            with self.subTest(item=item):
                self.data["questions"] = [item]
                self.assertEqual(self.result()["questions"][0]["issues"], ["review-wording"])
                self.assertEqual(self.result()["status"], "hold")

    def test_planned_unconfirmed_wrong_scope_stale_or_missing(self):
        for edit in (dict(basis="planned"), dict(basis="unknown"), dict(confirmed=1),
                     dict(confirmed=False), dict(authorized_now="unknown"), dict(authorized_now="no"),
                     dict(sponsor_at_start="unknown"), dict(key="demo:2"), dict(market="elsewhere"),
                     dict(checked="2026-04-21"), dict(checked="2026-04-12")):
            with self.subTest(edit=edit):
                self.data["facts"] = dict(self.facts, **edit)
                self.assertEqual(self.result()["status"], "hold")
                self.assertEqual(self.result()["questions"], [])
        self.data["facts"] = dict(self.facts, checked="2026-04-13")
        self.assertEqual(self.result()["status"], "clear")
        self.data["questions"] = []
        self.assertEqual(self.result()["issues"], ["missing-questions"])
        with self.assertRaises(ValueError):
            work_rights.check_form(self.data, date.today() + timedelta(days=1))

    def test_no_questions_requires_a_separate_current_confirmation_for_this_form(self):
        receipt = dict(key="demo:1", market="local-market", checked=TODAY.isoformat(), confirmed=True)
        self.data.update(questions=[], no_questions_checked=receipt)
        self.assertEqual(self.result(), dict(key="demo:1", status="clear", review_only=True, issues=[], questions=[]))
        for edit in (dict(confirmed=1), dict(confirmed=False), dict(key="demo:2"), dict(market="elsewhere"),
                     dict(checked="2026-04-12"), dict(checked="2026-04-21"), dict(checked=None)):
            with self.subTest(edit=edit):
                self.data["no_questions_checked"] = dict(receipt, **edit)
                self.assertEqual(self.result()["status"], "hold")
        self.data["no_questions_checked"] = receipt
        self.data["questions"] = [self.item]
        self.assertEqual(self.result()["issues"], ["check-no-questions"])
        del self.data["questions"]
        self.assertEqual(self.result()["issues"], ["check-no-questions"])

    def test_no_questions_never_waives_the_facts_check(self):
        self.data.update(questions=[], no_questions_checked=dict(key="demo:1", market="local-market",
                         checked=TODAY.isoformat(), confirmed=True))
        for edit in (dict(basis="planned"), dict(basis="unknown"), dict(confirmed=False),
                     dict(authorized_now="unknown"), dict(authorized_now="no"), dict(sponsor_at_start="unknown"),
                     dict(checked="2026-04-12"), dict(market="elsewhere"), dict(key="demo:2")):
            with self.subTest(edit=edit):
                self.data["facts"] = dict(self.facts, **edit)
                self.assertEqual(self.result()["status"], "hold")

    def test_planner_distinguishes_unchecked_from_checked_and_rechecks_when_a_question_appears(self):
        data = fixture()
        forms = data["work_rights"] = []
        for key in "abc":
            forms.append(dict(key=key, market=self.data["market"], facts=dict(self.facts, key=key),
                              questions=[self.item] if key == "a" else []))
        self.assertEqual(decide.decide(data, TODAY)["chosen"]["keys"], ["a"])
        for form in forms[1:]:
            form["no_questions_checked"] = dict(key=form["key"], market=form["market"],
                                                checked=TODAY.isoformat(), confirmed=True)
        self.assertEqual(decide.decide(data, TODAY)["chosen"]["keys"], ["b", "c"])
        data["search"]["jobs"][1]["gates"]["access"] = "unknown"
        self.assertEqual(decide.decide(data, TODAY)["chosen"]["keys"], ["a"])
        data["search"]["jobs"][1]["gates"]["access"] = "pass"
        del forms[1]["no_questions_checked"]
        forms[1]["facts"]["sponsor_future"] = "yes"
        forms[1]["questions"] = [question("Will you require sponsorship now or at any point during employment?",
                                          "sponsor_at_start", "no")]
        plan = decide.decide(data, TODAY)
        self.assertIn("work-rights", plan["tasks"]["b"]["holds"])
        self.assertEqual(plan["chosen"]["keys"], ["a"])

    def test_proposed_option_and_actual_readback(self):
        for edit, issue in ((dict(selected=True), "check-option"), (dict(selected="no"), "option-conflict"),
                            (dict(readback="no"), "readback-conflict"), (dict(readback=None), "read-back")):
            with self.subTest(edit=edit):
                self.data["questions"] = [dict(self.item, **edit)]
                self.assertEqual(self.result()["questions"][0]["issues"], [issue])
                self.assertEqual(self.result()["status"], "hold")

    def test_documented_form(self):
        guide = (SKILL / "references/work-rights.md").read_text(encoding="utf-8")
        data = json.loads(guide.split("```json")[1].split("```")[0])
        self.assertEqual(work_rights.check_form(data, TODAY)["status"], "clear")
        data["questions"].append(question("Will you require sponsorship later?", "sponsor_future", "no"))
        result = work_rights.check_form(data, TODAY)
        self.assertEqual(result["status"], "hold")
        self.assertEqual(result["questions"][1]["issues"], ["confirm-fact"])

    def test_cli_no_echo_even_on_errors(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "private.json"
            for raw, code in ((json.dumps(self.data), 0), ('{"private-text":1,"private-text":2}', 2),
                              (json.dumps(dict(self.data, extra="private-text")), 2)):
                path.write_text(raw, encoding="utf-8")
                run = subprocess.run([sys.executable, "-B", str(SKILL / "scripts/work_rights.py"),
                                      str(path), "--as-of", TODAY.isoformat()], capture_output=True, text=True)
                self.assertEqual(run.returncode, code)
                if not code:
                    self.assertEqual(json.loads(run.stdout), self.result())
                for secret in ("private-text", "local-market", "granted", "sponsorship", "yes", "unknown"):
                    self.assertNotIn(secret, run.stdout + run.stderr)
