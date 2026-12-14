"""A positive interview or assessment can never clear another handoff check."""
from copy import deepcopy
from datetime import date
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/job-search/scripts"
sys.path.insert(0, str(SKILL))
import assessment
import next_move
import proof


class HandoffTests(unittest.TestCase):
    def setUp(self):
        self.search, self.draft, support = (
            proof.read(ROOT / "examples" / (f + ".json")) for f in ("search", "packet", "support"))
        self.index = proof.index(self.search, self.draft, support, "v1")
        self.job = self.search["jobs"][0]
        self.route = dict(id="a", jobs=["kite:17"], want="yes", access="clear",
                          can="demonstrated", future="supported", access_checked="2026-04-19")
        self.brief = dict(version=1, as_of="2026-04-20", routes=[self.route])
        employer = {k: self.job[k] for k in ("key", "company", "role", "url")}
        employer["requirements"] = [
            dict(id="C1", kind="core", need=self.job["requirements"][0]["need"], basis="Duty 1"),
            dict(id="H1", kind="hard", need=self.job["requirements"][1]["need"], basis="Required 1")]
        self.data = dict(employer=employer, sha256=assessment.freeze(employer), goal=self.job["role"],
                         relevance="target", history="new", gates={"listing": "pass"},
                         evidence=deepcopy(self.search["evidence"][:2]), matches=[
                             dict(id="C1", match="direct", evidence=["E1"], why="Designed a pilot."),
                             dict(id="H1", match="direct", evidence=["E2"], why="Briefed a director.")])

    def check_job(self, **options):
        return next_move.assess(self.search, self.draft, self.index, date(2026, 4, 20), **options)

    def test_original_check_must_still_be_current_on_each_matching_route(self):
        other = dict(self.route, id="b")
        self.brief["routes"].append(other)
        for day in ("2026-04-12", "2026-04-21", None):
            other["access_checked"] = day
            self.assertEqual(self.check_job(brief=self.brief)["step"], "verify-requirements")
        other.pop("access_checked")
        self.assertEqual(self.check_job(brief=self.brief)["step"], "verify-requirements")
        other["access_checked"] = "2026-04-13"
        self.assertEqual(self.check_job(brief=self.brief)["step"], "practice-review")
        self.brief.pop("as_of")
        self.assertEqual(self.check_job(brief=self.brief)["step"], "refresh-brief")
        other["want"] = "no"
        self.assertEqual(self.check_job(brief=self.brief)["step"], "redirect")

    def test_assessment_hard_evidence_only_in_answers(self):
        # E7 appears only in an answer. The older weighted requirements still pass.
        evidence = next(row for row in self.search["evidence"] if row["id"] == "E7")
        self.data["evidence"].append(deepcopy(evidence))
        employer = self.data["employer"]
        employer["requirements"][1]["need"] = evidence["claim"]
        self.data["sha256"] = assessment.freeze(employer)
        self.data["matches"][1].update(evidence=["E7"], why=evidence["claim"])
        result = self.check_job(assessment=self.data, brief=self.brief)
        self.assertEqual((result["step"], result["assessment_ids"]), ("review-cv-evidence", ["H1"]))

    def test_secondary_anchor_belongs_in_the_cv_and_gaps_stay_visible(self):
        self.data["employer"]["requirements"].append(
            dict(id="C2", kind="core", need="Install a new system", basis="Duty 2"))
        self.data["sha256"] = assessment.freeze(self.data["employer"])
        self.data["matches"].append(dict(id="C2", match="missing", evidence=[], why="Unproven"))
        self.data["secondary"] = dict(anchor="C1", gaps=["C2"], reason="Open to learning.",
                                      revisit="Check how much of the week is client work.")
        result = self.check_job(assessment=self.data)
        self.assertEqual((result["step"], result["priority"], result["core_gaps"]),
                         ("practice-review", "secondary", ["C2"]))
        self.data["evidence"].append(deepcopy(next(
            row for row in self.search["evidence"] if row["id"] == "E7")))
        for refs in (["E7"], ["E1", "E7"]):
            self.data["matches"][0]["evidence"] = refs
            result = self.check_job(assessment=self.data)
            self.assertEqual((result["step"], result["assessment_ids"]), ("review-cv-evidence", ["C1"]))

    def test_expired_brief_holds_current_packet_and_keeps_a_refusal(self):
        for day in ("2026-04-12", "2026-04-21"):
            brief = dict(self.brief, as_of=day)
            self.assertEqual(self.check_job(brief=brief)["step"], "refresh-brief")
        self.route.update(want="no")
        self.assertEqual(self.check_job(brief=brief)["step"], "redirect")

    def test_outlook_is_independent_and_extra_inputs_are_optional(self):
        expected = dict(key="kite:17", practice=True, step="practice-review")
        self.assertEqual(self.check_job(), expected)
        self.assertEqual(self.check_job(assessment=self.data), expected)
        for future in ("supported", "mixed", "unknown", "adverse"):
            self.route.update(future=future, can="transfer")
            self.assertEqual(self.check_job(brief=self.brief, assessment=self.data), expected)
        self.draft["summary"] += " Changed."
        self.assertEqual(self.check_job(brief=self.brief, assessment=self.data)["step"], "audit-changes")

    def test_all_matching_routes_must_clear_regardless_of_order(self):
        for changes, step in [
                (dict(want="no"), "redirect"), (dict(access="blocked"), "redirect"),
                (dict(want="unknown"), "check-preference"), (dict(want="maybe"), "check-preference"),
                (dict(can="gap"), "verify-requirements"), (dict(can="unknown"), "verify-requirements"),
                (dict(access="unknown"), "verify-requirements")]:
            other = dict(self.route, id="b", jobs=["KITE:17"], **changes)
            for routes in ([self.route, other], [other, self.route]):
                with self.subTest(changes=changes):
                    actual = self.check_job(brief=dict(self.brief, routes=routes), assessment=self.data)
                    self.assertEqual(actual["step"], step)
        self.route.update(jobs=["moss:3"], want="no")
        self.assertEqual(self.check_job(brief=self.brief)["step"], "reconcile-listing")
        self.brief["routes"].append(dict(self.route, id="b", jobs=["kite:17"], want="yes"))
        self.assertEqual(self.check_job(brief=self.brief)["step"], "practice-review")

    def test_assessment_and_listing_holds_survive_good_routes(self):
        for changes, step in [
                (dict(history="tracked"), "check-history"), (dict(history="unknown"), "verify-requirements"),
                (dict(gates={}), "verify-requirements"), (dict(relevance="outside"), "redirect")]:
            result = self.check_job(assessment=dict(self.data, **changes), brief=self.brief)
            self.assertEqual(result["step"], step)
        self.data["matches"][1]["match"] = "transfer"
        self.assertEqual(self.check_job(assessment=self.data)["step"], "verify-requirements")
        self.data["matches"][1]["match"] = "conflict"
        self.assertEqual(self.check_job(assessment=self.data)["step"], "redirect")
        self.data["matches"][1]["match"] = "direct"
        for state, step in (("unknown", "verify-requirements"), ("fail", "redirect")):
            self.job["gates"]["location"] = state
            self.assertEqual(self.check_job(brief=self.brief, assessment=self.data)["step"], step)

    def test_redirect_retains_history_from_either_source(self):
        self.route.update(want="no")
        for history in ("tracked", "unknown"):
            result = self.check_job(brief=self.brief, assessment=dict(self.data, history=history))
            self.assertEqual((result["step"], result["history"]), ("redirect", history))
        self.search["tracked"].append("kite:17")
        result = self.check_job(brief=self.brief, assessment=self.data)
        self.assertEqual((result["step"], result["history"]), ("redirect", "tracked"))

    def test_assessment_identity_criteria_and_evidence_are_rechecked(self):
        for field, value in [("key", "other"), ("company", "Other"), ("role", "Other"),
                             ("url", self.job["url"] + "?ref=another")]:
            employer = dict(self.data["employer"], **{field: value})
            data = dict(self.data, employer=employer, sha256=assessment.freeze(employer))
            self.assertEqual(self.check_job(assessment=data)["step"], "check-destination")
        for field in ("claim", "source"):
            data = deepcopy(self.data)
            data["evidence"][0][field] += " Updated."
            self.assertEqual(self.check_job(assessment=data)["step"], "refresh-assessment")
        self.data["employer"]["requirements"][0]["need"] = "Another task"
        with self.assertRaisesRegex(ValueError, "fingerprint"):
            self.check_job(assessment=self.data)

    def test_reject_invalid_routes(self):
        for brief in (dict(self.brief, version=True), dict(self.brief, version=1.0),
                      dict(self.brief, routes=[self.route, dict(self.route, id="A")]),
                      dict(self.brief, routes=[dict(self.route, jobs=["kite:17", "Kite:17"])]),
                      dict(self.brief, routes=[dict(self.route, future="guaranteed")]),
                      dict(self.brief, routes=[dict(self.route, override=True)])):
            with self.assertRaises(ValueError):
                self.check_job(brief=brief)

    def test_cli_no_raw_text_or_null_bypass(self):
        with tempfile.TemporaryDirectory() as work:
            index, brief, data = (Path(work) / x for x in ("index", "brief", "assessment"))
            self.route.update(want="maybe")
            for path, obj in ((index, self.index), (brief, self.brief), (data, self.data)):
                path.write_text(json.dumps(obj), encoding="utf-8")
            cmd = [sys.executable, "-B", SKILL / "next_move.py", ROOT / "examples/search.json",
                   ROOT / "examples/packet.json", index, "--rehearse-on", "2026-04-20",
                   "--brief", brief, "--assessment", data]
            result = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout),
                             dict(key="kite:17", practice=True, step="check-preference"))
            for path in (brief, data):
                old = path.read_text(encoding="utf-8")
                path.write_text("null", encoding="utf-8")
                result = subprocess.run(cmd, capture_output=True, text=True)
                self.assertEqual((result.returncode, result.stdout), (2, ""))
                path.write_text(old, encoding="utf-8")
