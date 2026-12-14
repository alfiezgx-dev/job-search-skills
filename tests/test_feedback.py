"""Private observations and fair comparisons across two follow-up windows."""
from copy import deepcopy
from datetime import date, timedelta
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/job-search/scripts"))
import feedback

AS_OF = date(2024, 4, 1)


def entry(key, family="delivery", *, age=28, invite=None, level="mid", area="gb", start="sent"):
    sent = AS_OF - timedelta(days=age)
    events = [dict(stage=start, at=sent.isoformat())]
    if invite is not None:
        events.append(dict(stage="interview", at=(sent + timedelta(days=invite)).isoformat()))
    return dict(key=key, geography=area, level=level, family=family, events=events)


def note(key, *, source="employer", reason="ownership", at="2024-04-01"):
    return dict(key=key, at=at, source=source, reason=reason)


def learn(rows, notes=()):
    return feedback.learn(dict(applications=rows), list(notes), AS_OF)


class FeedbackTests(unittest.TestCase):
    def test_existing_history_is_immutable_and_rejection_does_not_erase_interview(self):
        history = json.loads((ROOT / "examples/outcomes.json").read_text(encoding="utf-8"))
        notes = [note("demo:1", at="2024-03-28")]
        original = deepcopy((history, notes))
        report = feedback.learn(history, notes, AS_OF)
        self.assertEqual(original, (history, notes))
        self.assertTrue(report["review_only"])
        pair, = report["comparisons"]
        self.assertEqual(pair["status"], "tie-change")
        self.assertEqual(pair["mature"], [1, 1])
        self.assertEqual(pair["interviews_21"], [1, 0])
        self.assertEqual(pair["interviews_28"], [1, 1])
        self.assertTrue(pair["small_sample"])
        self.assertEqual(report["experiments"][0]["note_indices"], [0])
        self.assertNotIn("demo:", json.dumps(report))

    def test_real_reversal_on_the_same_applications(self):
        rows = [entry("a", invite=21), entry("b"), entry("c", "ops", invite=22),
                entry("d", "ops", invite=28, start="confirmed")]
        pair, = learn(rows)["comparisons"]
        self.assertEqual(pair["status"], "reversed")
        self.assertEqual(pair["mature"], [2, 2])
        self.assertEqual(pair["interviews_21"], [1, 0])
        self.assertEqual(pair["interviews_28"], [1, 2])
        self.assertEqual(learn(rows)["experiments"], [])

    def test_young_applications_cannot_manufacture_a_shift(self):
        rows = [entry("a"), entry("b", "ops"), entry("c", "ops", age=27, invite=2)]
        result = learn(rows)
        pair, = result["comparisons"]
        self.assertEqual(pair["status"], "tied")
        self.assertEqual(pair["mature"], [1, 1])
        self.assertEqual(result["stats"]["immature"], 1)
        self.assertEqual(result["stats"]["rejected"], 0)

    def test_market_and_level_never_pooled(self):
        rows = [entry("a"), entry("b", "ops", area="us"), entry("c", "ops", level="senior")]
        self.assertEqual(learn(rows)["comparisons"], [])
        self.assertEqual(learn([])["experiments"], [])

    def test_sample_threshold_uses_distinct_applications_in_each_family(self):
        rows = [entry(f"f{i}", invite=0) for i in range(10)] + [
            entry(f"b{i}", "ops") for i in range(10)]
        self.assertTrue(learn(rows[:-1])["comparisons"][0]["small_sample"])
        pair, = learn(rows)["comparisons"]
        self.assertFalse(pair["small_sample"])
        self.assertEqual(pair["status"], "unchanged")
        self.assertEqual(learn(rows)["experiments"], [])

    def test_generic_reply_silence_or_guess_never_produces_an_experiment(self):
        rows = [entry("a", invite=15), entry("b"), entry("c", start="prepared")]
        notes = [note("a", source="guess", reason="compensation"), note("a", source="generic"),
                 note("a", reason="other"), note("a", at="2024-04-02"), note("b"), note("c"),
                 note("a", at="2024-03-14")]
        report = learn(rows, notes)
        self.assertEqual(report["experiments"], [])
        self.assertEqual(report["ignored"], dict(future=1, unattributed=3, unanchored=3))

    def test_copies_do_not_outvote_independent_episodes_or_leak_identifiers(self):
        rows = [entry(k, invite=1) for k in ("secret-key", "second", "third")]
        notes = [note("secret-key", reason="scope")] * 4 + [note("second"), note("THIRD")]
        result = learn(rows, notes)
        experiment, = result["experiments"]
        self.assertEqual(experiment["reason"], "ownership")
        self.assertEqual(experiment["note_indices"], [4, 5])
        self.assertEqual(result["ignored"]["duplicate"], 3)
        self.assertNotIn("secret-key", json.dumps(result))

    def test_eligibility_checks_survive_a_more_frequent_experiment_across_groups(self):
        rows = [entry("private-one", "ops", invite=1), entry("private-two", area="us", invite=2),
                entry("third", invite=1), entry("fourth", invite=1), entry("pending")]
        notes = [note("private-one", reason="eligibility"), note("third"), note("fourth"),
                 note("private-two", reason="eligibility"), note("PRIVATE-ONE", reason="eligibility"),
                 note("pending", reason="eligibility"), note("third", reason="eligibility", source="guess"),
                 note("fourth", reason="eligibility", at="2024-04-02")]
        result = learn(rows, notes)
        experiment, = result["experiments"]
        self.assertEqual(experiment["reason"], "ownership")
        audit, = result["process_checks"]
        self.assertEqual(audit["reason"], "eligibility")
        self.assertEqual(audit["note_indices"], [0, 3])
        self.assertIn("wording", audit["action"])
        self.assertNotIn("private-", json.dumps(result))
        self.assertEqual(learn(rows, notes[5:])["process_checks"], [])

    def test_explicit_compensation_note_keeps_the_private_minimum(self):
        rows = [entry("a", age=5)]
        rows[0]["events"].append(dict(stage="rejected", at="2024-04-01"))
        report = learn(rows, [note("A", reason="compensation")])
        self.assertIn("unchanged", report["experiments"][0]["action"])
        self.assertEqual(report["comparisons"], [])

    def test_reject_ambiguous_sensitive_or_malformed_inputs_without_echoing_them(self):
        secret = "private@example.org"
        for item in [note(secret), note("a", source=secret), note("a", reason=secret),
                     dict(note("a"), text=secret), note("a", at=secret), note("a", reason=[])]:
            with self.subTest(field=type(item)), self.assertRaises(ValueError) as error:
                learn([entry("a")], [item])
            self.assertNotIn(secret, str(error.exception))
        with self.assertRaises(ValueError):
            feedback.learn({"applications": []}, {}, AS_OF)
        with self.assertRaises(ValueError):
            learn([entry("a"), entry("A")])
