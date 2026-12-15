"""One fictional career choice from a frozen description to the application plan."""
from copy import deepcopy
from itertools import product
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "benchmarks"))
from field import review, sample
from hour import TODAY, decide, fixture

assessment = decide.assessment


def duty(rid, responsibility, frequency="regular"):
    return dict(id=rid, responsibility=responsibility, frequency=frequency,
                basis="Private detail from a role discussion.")


def practice(*duties, want="decide", importance="preference"):
    return dict(practice="Private goal for improving the booking service.",
                responsibility=want, importance=importance, duties=list(duties),
                question="Private follow-up about last month's change.",
                tradeoff="Private trade-off between setting policy and practical work.")


def application(job, evidence, responsibility):
    employer = {k: job[k] for k in ("key", "company", "role", "url")}
    employer["requirements"] = [
        dict(id="service", kind="core", need=job["requirements"][0]["need"],
             basis="First service duty")]
    return dict(employer=employer, sha256=assessment.freeze(employer),
                goal="Help more people keep bookings", relevance="target",
                history="new", gates={"listing": "pass"}, evidence=[deepcopy(evidence)],
                matches=[dict(id="service", match="direct", evidence=[evidence["id"]],
                              why="Prior work on this service.")],
                development=practice(duty("service", responsibility)))


def session():
    data = fixture()
    search = data["search"]
    data["assessments"] = [
        application(j, e, r) for j, e, r in zip(
            search["jobs"], search["evidence"], ("decide", "deliver", "deliver"))]
    return data


class DevelopmentTests(unittest.TestCase):
    def setUp(self):
        self.trace, self.rows, self.labels = sample()
        self.job = self.rows[1]

    def test_equal_responsibilities_and_frequency_are_distinct_from_past_fit(self):
        baseline = assessment.assess(self.job)
        self.assertNotIn("development", baseline)
        self.assertEqual(baseline["priority"], "primary")
        responsibilities = ("decide", "recommend", "deliver")
        for want, actual, frequency in product(responsibilities, responsibilities + ("unknown",),
                                               ("regular", "occasional", "unknown")):
            with self.subTest(want=want, actual=actual, frequency=frequency):
                if frequency == "occasional" or actual not in (want, "unknown"):
                    expected = "limited"
                elif "unknown" in (frequency, actual):
                    expected = "unknown"
                else:
                    expected = "aligned"
                data = dict(self.job, development=practice(duty("C1", actual, frequency), want=want))
                before = deepcopy(data)
                result = assessment.assess(data)
                self.assertEqual(data, before)
                self.assertEqual(result["development"]["status"], expected)
                self.assertEqual(result["development"]["duties"], {"C1": expected})
                self.assertEqual(result["priority"], "primary" if expected == "aligned" else "secondary")
                if expected != "aligned":
                    self.assertEqual(result["priority_basis"], "development-" + expected)
                for k in ("sha256", "fit", "work", "gaps", "hard", "eligibility", "action"):
                    self.assertEqual(result[k], baseline[k])
                self.assertNotIn("Private ", json.dumps(result))

    def test_multiple_duties_and_silence(self):
        # A regular duty can be important even if past evidence for it is missing.
        limited = duty("C1", "recommend")
        uncertain = duty("C2", "decide", "unknown")
        aligned = duty("I1", "deliver")
        for duties, want, expected in [
            ([], "decide", "unknown"),
            ([limited, uncertain], "decide", "unknown"),
            ([uncertain, limited], "decide", "unknown"),
            ([limited, duty("C2", "decide", "occasional")], "decide", "limited"),
            ([limited, uncertain, aligned], "deliver", "aligned"),
            ([aligned, limited], "deliver", "aligned"),
        ]:
            with self.subTest(expected=expected, want=want):
                row = dict(self.job, development=practice(*duties, want=want))
                result = assessment.assess(row)
                self.assertEqual(result["development"]["status"], expected)
                self.assertEqual(result["work"]["important"]["missing"], ["I1"])

    def test_non_negotiable_practice_preserves_other_blocks(self):
        for duties, changes, expected in [
            ([], {}, "verify"),
            ([], dict(history="tracked"), "tracked"),
            ([duty("C1", "deliver")], {}, "skip"),
            ([duty("C1", "decide", "occasional")], {}, "skip"),
            ([duty("C1", "decide", "unknown")], {}, "verify"),
            ([duty("C1", "decide")], dict(gates={"listing": "unknown"}), "verify"),
            ([duty("C1", "decide")], dict(relevance="outside"), "skip"),
            ([duty("C1", "decide")], dict(history="tracked"), "tracked"),
        ]:
            with self.subTest(duties=duties, changes=changes):
                row = dict(self.job, development=practice(*duties, importance="required"), **changes)
                result = assessment.assess(row)
                self.assertEqual(result["action"], expected)
                self.assertIsNone(result["priority"])
                self.assertEqual(result["eligibility"], "none")
        aligned = practice(duty("C1", "decide"))
        adjacent = dict(self.job, relevance="adjacent", development=aligned)
        self.assertEqual(assessment.assess(adjacent)["priority"], "secondary")
        uncertified = dict(self.rows[3], development=aligned)
        self.assertEqual(assessment.assess(uncertified)["action"], "verify")

    def test_a_chance_to_learn_cannot_count_as_past_experience(self):
        self.job["matches"][1].update(match="missing", evidence=[], why="Never taught a class.")
        self.job["development"] = practice(duty("C2", "deliver"), want="deliver")
        blocked = assessment.assess(self.job)
        self.assertEqual(blocked["development"]["status"], "aligned")
        self.assertEqual((blocked["fit"], blocked["action"]), ("incomplete", "verify"))
        self.job["secondary"] = dict(anchor="C1", gaps=["C2"], reason="Open to learning to teach.",
                                     revisit="Check how much training is offered.")
        accepted = assessment.assess(self.job)
        self.assertEqual((accepted["priority"], accepted["priority_basis"]),
                         ("secondary", "accepted-gaps"))
        self.assertEqual(accepted["work"], blocked["work"])

    def test_use_only_real_duties_and_private_sourced_observations(self):
        one = duty("C1", "deliver")
        for invalid in [None, dict(practice(one), practice=" "), practice(one, want="unknown"),
                        practice(one, importance="always"), dict(practice(one), question=""),
                        dict(practice(one), tradeoff=False), dict(practice(one), duties={}),
                        dict(practice(one), status="aligned"), practice(one, one),
                        *(practice(dict(one, **changes)) for changes in [
                            dict(id="H1"), dict(id="P1"), dict(id="absent"), dict(basis=""),
                            dict(responsibility="manager"), dict(frequency=1), dict(extra=True)])]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                assessment.assess(dict(self.rows[3], development=invalid))

    def test_discovery_separates_historical_priority_from_current_action(self):
        prior = review(self.trace, self.rows, self.labels)
        for row in self.rows:
            row["development"] = practice(duty("C1", "deliver"))
        result = review(self.trace, self.rows, self.labels)
        previous, current = result["rows"][:2]
        self.assertEqual(previous["screen_priority"], "secondary")
        self.assertEqual(previous["action"], "tracked")
        self.assertIsNone(previous["priority"])
        self.assertEqual(current["priority"], "secondary")
        self.assertEqual(current["development"]["status"], "limited")
        self.assertEqual(result["held_out"], prior["held_out"])
        self.assertNotIn("Private ", json.dumps(result))

    def test_never_compare_different_or_missing_goals_in_a_batch(self):
        for change in (None, dict(practice="Plan a budget"), dict(importance="required"),
                       dict(responsibility="recommend")):
            data = session()
            rows = deepcopy(self.rows)
            for row in rows:
                row["development"] = practice()
            for batch in (rows, data["assessments"]):
                if change is None:
                    batch[0].pop("development")
                else:
                    batch[-1]["development"].update(change)
            with self.subTest(change=change, stage="pool"), self.assertRaises(ValueError):
                review(self.trace, rows, self.labels)
            with self.subTest(change=change, stage="plan"), self.assertRaises(ValueError):
                decide.decide(data, TODAY)

    def test_one_slot_changes_when_the_candidate_changes_focus(self):
        data = session()
        for want, expected in [("decide", ["a"]), ("deliver", ["c"])]:
            for row in data["assessments"]:
                row["development"]["responsibility"] = want
            plan = decide.decide(data, TODAY, slots=1)
            self.assertEqual(plan["preparation_order"], expected)
            self.assertEqual(plan["tasks"][expected[0]]["development"]["status"], "aligned")
            self.assertNotIn("Private ", json.dumps(plan))
        # A held opportunity cannot absorb the slot, even if it is now aligned.
        data["pay"]["roles"][2]["floor"] = 100000
        plan = decide.decide(data, TODAY, slots=1)
        self.assertEqual(plan["preparation_order"], ["b"])
        self.assertIsNone(plan["tasks"]["c"]["priority"])

    def test_unrelated_or_ambiguous_jobs_cannot_borrow_a_development_signal(self):
        for hold in ("identity", "reconcile-copies"):
            with self.subTest(hold=hold):
                data = session()
                if hold == "identity":
                    row = data["assessments"][0]
                    row["employer"]["company"] = "Another employer"
                    row["sha256"] = assessment.freeze(row["employer"])
                else:
                    jobs = data["search"]["jobs"]
                    jobs.append(dict(jobs[0], key="copy"))
                task = decide.decide(data, TODAY)["tasks"]["a"]
                self.assertIn(hold, task["holds"])
                self.assertIsNone(task["priority"])
                self.assertIsNone(task["core_gaps"])
                self.assertNotIn("development", task)

    def test_packet_handoff_keeps_the_candidates_choice(self):
        search, draft, support = (decide.proof.read(ROOT / "examples" / (f + ".json"))
                                  for f in ("search", "packet", "support"))
        index = decide.proof.index(search, draft, support, "v1")
        row = application(search["jobs"][0], search["evidence"][0], "recommend")

        def handoff():
            return decide.next_move.assess(search, draft, index, TODAY, assessment=row)

        result = handoff()
        self.assertEqual((result["step"], result["priority"]), ("practice-review", "secondary"))
        self.assertEqual(result["development"]["status"], "limited")
        self.assertNotIn("Private ", json.dumps(result))
        row["development"]["importance"] = "required"
        self.assertEqual(handoff()["step"], "redirect")
        row["development"]["duties"].clear()
        self.assertEqual(handoff()["step"], "verify-requirements")
        # A development hold must not attach an unrelated role's judgement to the packet.
        original_role = draft["role"]
        draft["role"] = "Different job"
        self.assertNotIn("development", handoff())
        draft["role"] = original_role
        # Sort the duplicate after the original so the original survives de-duplication.
        search["jobs"].append(dict(search["jobs"][0], key="z-copy:17"))
        self.assertNotIn("development", handoff())
        row["development"]["importance"] = "preference"
        held = handoff()
        self.assertEqual(held["step"], "reconcile-listing")
        self.assertNotIn("development", held)
