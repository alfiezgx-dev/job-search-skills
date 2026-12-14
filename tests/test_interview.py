"""Private conversation planner, correction and packet handoff on fictional material."""
from copy import deepcopy
from datetime import date
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "benchmarks"))
from conversation import interview, observation, replay, sample
import next_move
import proof


class ConversationTests(unittest.TestCase):
    def setUp(self):
        self.data = sample()

    def test_equivalent_entry_points(self):
        for path in ("scripts/interview.py", "references/interview.md",
                     "references/interview-format.md", "references/interview-examples.md"):
            self.assertEqual((ROOT/"skills/job-search"/path).read_bytes(),
                             (ROOT/"skills/career-interview"/path).read_bytes())
        self.assertEqual({k:set(v) for k,v in interview.STATES.items()},
                         {k:set(v) for k,v in next_move.DIMENSIONS.items()})

    def test_one_question_then_stop(self):
        states = [interview.plan(s) for _,s in replay()]
        self.assertEqual([x["question"]["id"] if x["question"] else None for x in states],
                         ["responsibility","daily-work",None,None])
        self.assertEqual(states[1]["brief"]["routes"][0]["want"], "unknown")
        self.assertEqual(states[2]["next_steps"]["visits"], "set-aside")
        self.assertEqual(states[2]["brief"]["routes"][0]["can"], "demonstrated")
        self.assertEqual(states[3]["brief"]["routes"][0]["can"], "gap")
        self.assertEqual(states[3]["brief"]["routes"][0]["want"], "no")
        self.assertEqual(states[2]["brief"]["routes"][1], states[3]["brief"]["routes"][1])

    def test_no_answer_leaks_into_evidence(self):
        before = deepcopy(self.data)
        decision = interview.plan(self.data)
        self.assertEqual(before, self.data)
        self.assertEqual(decision["brief"]["routes"][0]["can"], "unknown")
        self.assertNotIn("effects",decision["question"])
        for src in self.data["sources"]:
            self.assertNotIn(src["note"], json.dumps(decision["brief"]))

    def test_skip_stop_and_limit(self):
        for mode in ("skip","finish"):
            self.assertIsNone(interview.plan(dict(self.data,mode=mode))["question"])
        for outcome in ("answered","skipped","unsure","other"):
            h = [dict(id="responsibility",outcome=outcome)]
            r = interview.plan(dict(self.data,history=h))
            self.assertEqual(r["question"]["id"],"daily-work")
            self.assertEqual(r["brief"]["routes"][0]["can"],"unknown")
            self.assertEqual(interview.plan(dict(self.data,history=h,budget=1))["reason"],"budget")
        self.assertIsNone(interview.plan(dict(self.data,budget=0))["question"])

    def test_forks_without_impact_are_retired(self):
        for q in self.data["questions"]:
            for effect in q["effects"]:
                effect["a"] = effect["b"]
        self.assertEqual(interview.plan(self.data)["reason"],"no-material-question")

    def test_repeated_listings_do_not_outvote_better_questions(self):
        self.data["routes"][1]["jobs"].extend("extra-"+str(i) for i in range(90))
        self.data["questions"].reverse()
        self.assertEqual(interview.plan(self.data)["question"]["id"], "responsibility")
        self.data["questions"][1]["effort"] = 3
        self.assertEqual(interview.plan(self.data)["question"]["id"], "daily-work")

    def test_raise_a_new_choice_only_with_a_new_source(self):
        self.data["questions"][0]["refs"] = ["brief1"]
        with self.assertRaises(ValueError):
            interview.plan(self.data)
        self.data["questions"][0]["refs"] = ["cv1"]
        with self.assertRaises(ValueError):
            interview.plan(self.data)
        self.data["sources"] = self.data["sources"][:2]
        self.data["routes"][1].pop("future")
        self.data["questions"].pop()
        self.assertIsNotNone(interview.plan(self.data)["question"])

    def test_expired_checks_and_unknown_outlook(self):
        observation(self.data,"records","access","clear","All checks passed.")
        for as_of,access,future in (("2026-04-27","clear","mixed"),("2026-04-28","unknown","mixed"),
                                    ("2026-12-01","unknown","unknown")):
            r = interview.plan(dict(self.data,as_of=as_of))["brief"]["routes"][1]
            self.assertEqual((r["access"],r["future"]),(access,future))

    def test_a_job_or_old_opinion_cannot_prove_a_skill(self):
        for dim,state,ref in (("can","demonstrated","brief1"),("want","yes","cv1"),
                              ("access","clear","outlook"),("future","supported","brief1")):
            data = deepcopy(self.data)
            data["routes"][0][dim] = dict(state=state,ref=ref)
            with self.assertRaises(ValueError):
                interview.plan(data)

    def test_retire_blocked_directions_but_keep_their_evidence(self):
        observation(self.data,"visits","want","no","Avoid this task.")
        observation(self.data,"records","access","blocked","Closed.")
        result = interview.plan(self.data)
        self.assertIsNone(result["question"])
        self.assertEqual(result["brief"]["routes"][1]["can"],"demonstrated")

    def test_invalid_inputs(self):
        for bad in (dict(budget=True),dict(mode="auto-apply"),dict(as_of="2020-01-01"),
                    dict(questions=self.data["questions"]*2),dict(sources=self.data["sources"]*2),
                    dict(routes=[]),dict(private_email="redacted")):
            with self.assertRaises(ValueError):
                interview.plan(dict(self.data,**bad))
        with self.assertRaises(ValueError):
            json.loads('{"mode":"ask","mode":"skip"}',object_pairs_hook=interview.unique)

    def test_export_is_minimal_and_runnable(self):
        for name in ("job-search","career-interview"):
            p = ROOT/"skills"/name/"scripts/interview.py"
            raw = subprocess.check_output([sys.executable,"-B",p,ROOT/"examples/interview.json","--brief"])
            self.assertEqual(json.loads(raw),interview.plan(self.data)["brief"])
            self.assertNotIn(b"teachers",raw)

    def test_authored_example_runs_from_docs(self):
        content=(ROOT/"skills/career-interview/references/interview-format.md").read_text(encoding="utf-8")
        item=json.loads(content.split("```json")[1].split("```")[0])
        self.assertEqual(interview.plan(item)["question"]["id"],"allocation")

    def test_reexport_cannot_extend_access_by_another_week(self):
        route = dict(id="r", jobs=["kite:17"])
        session = dict(as_of="2026-04-06", sources=[], routes=[route], questions=[])
        observation(session, "r", "can", "demonstrated", "Ran a pilot.")
        observation(session, "r", "want", "yes", "Interested.")
        observation(session, "r", "access", "clear", "Checked.")
        session["as_of"] = "2026-04-13"
        brief = interview.plan(session)["brief"]
        self.assertIsNone(next_move.brief_hold(brief, "kite:17", date(2026, 4, 13)))
        self.assertEqual(next_move.brief_hold(brief, "kite:17", date(2026, 4, 20)),
                         "verify-requirements")

    def test_real_handoff_boundary(self):
        # Fictional packet with a high legacy score. A new task boundary still matters.
        search, draft, mapping = (proof.read(ROOT / "examples" / (f+".json"))
                                  for f in ("search","packet","support"))
        index=proof.index(search,draft,mapping,"v1")
        route=dict(id="outreach",jobs=[draft["key"].lower()])
        session=dict(as_of="2026-04-20",sources=[],routes=[route],questions=[])
        def step():
            return next_move.assess(search,draft,index,date(2026,4,20),
                                    brief=interview.plan(session)["brief"])["step"]
        observation(session,"outreach","can","demonstrated","Led a fictional reminder pilot.")
        observation(session,"outreach","want","yes","Interested.")
        observation(session,"outreach","access","clear","Current constraint checks passed.")
        self.assertEqual(step(),"practice-review")
        observation(session,"outreach","want","no","No further outreach roles.")
        self.assertEqual(step(),"redirect")
        observation(session,"outreach","future","supported","Fictional purchase.")
        self.assertEqual(step(),"redirect")
        self.assertEqual(search,proof.read(ROOT/"examples/search.json"))
