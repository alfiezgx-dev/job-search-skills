"""One fictional vacancy, independent work, qualification and action decisions."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/job-search/scripts"))
import assessment


class AssessmentTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "examples/assessment.json").read_text(encoding="utf-8"))

    def certified(self):
        data = deepcopy(self.data)
        data["evidence"][2]["claim"] = "Hold a first aid certificate valid through the start date."
        data["matches"][3].update(match="direct", why="Confirmed valid at start.")
        return data

    def test_partial_qualification_never_passes(self):
        before = deepcopy(self.data)
        result = assessment.assess(self.data)
        self.assertEqual(self.data, before)
        self.assertEqual(result["work"]["core"], dict(direct=["C1"], transfer=["C2"], missing=[]))
        self.assertEqual(result["work"]["important"]["missing"], ["I1"])
        self.assertEqual(result["gaps"], ["C2", "I1"])
        self.assertEqual(result["preference"]["missing"], ["P1"])
        self.assertEqual(result["hard"]["transfer"], ["H1"])
        self.assertEqual((result["eligibility"], result["action"]), ("unknown", "verify"))
        self.assertNotIn("workshop", json.dumps(result))
        self.data["matches"][3].update(match="missing", evidence=[])
        result = assessment.assess(self.data)
        self.assertEqual((result["eligibility"], result["action"]), ("unknown", "verify"))

    def test_core_work_unaffected_by_other_decisions(self):
        baseline = assessment.assess(self.certified())
        self.assertEqual((baseline["eligibility"], baseline["action"]), ("pass", "review"))
        for changes, action in [
            (dict(history="tracked"), "tracked"), (dict(history="unknown"), "verify"),
            (dict(relevance="unknown"), "verify"), (dict(relevance="outside"), "skip"),
            (dict(relevance="adjacent", goal="Move into teaching"), "review"),
            (dict(gates={}), "verify"), (dict(gates={"pay":"pass"}), "verify"),
            (dict(gates={"listing":"unknown"}), "verify"),
            (dict(gates={"listing":"fail"}), "skip"),
            (dict(gates={"listing":"pass", "pay":"unknown"}), "verify"),
            (dict(gates={"listing":"pass", "pay":"fail"}), "skip")
        ]:
            with self.subTest(changes=changes):
                result = assessment.assess(dict(self.certified(), **changes))
                self.assertEqual(result["action"], action)
                for key in ("work", "gaps", "eligibility", "sha256"):
                    self.assertEqual(result[key], baseline[key])

    def test_confirmed_conflict_blocks_even_if_tracked(self):
        self.data["history"] = "tracked"
        self.data["evidence"][2]["claim"] = "Cannot obtain certification before the required start."
        self.data["matches"][3].update(match="conflict", why="Candidate confirmed the deadline conflict.")
        result = assessment.assess(self.data)
        self.assertEqual((result["eligibility"], result["action"], result["history"]),
                         ("fail", "skip", "tracked"))
        self.assertEqual(result["work"], assessment.assess(self.certified())["work"])

    def test_one_satisfied_requirement_cannot_clear_another(self):
        data = self.certified()
        data["employer"]["requirements"].append(dict(id="H2", kind="hard",
            need="Hold a current teaching licence", basis="Essential criteria, item 2"))
        data["sha256"] = assessment.freeze(data["employer"])
        data["matches"].append(dict(id="H2", match="missing", evidence=[], why="No licence evidence"))
        result = assessment.assess(data)
        self.assertEqual((result["eligibility"], result["action"]), ("unknown", "verify"))

    def test_no_explicit_hard_requirements_and_no_core_evidence(self):
        data = self.certified()
        data["employer"]["requirements"].pop(3)
        data["sha256"] = assessment.freeze(data["employer"])
        data["matches"].pop(3)
        self.assertEqual(assessment.assess(data)["eligibility"], "none")
        data["matches"][0].update(match="missing", evidence=[])
        self.assertEqual(assessment.assess(data)["action"], "verify")
        self.assertEqual(assessment.assess(data)["fit"], "incomplete")
        data["matches"][1].update(match="missing", evidence=[])
        self.assertEqual(assessment.assess(data)["action"], "verify")

        self.assertEqual(assessment.assess(data)["fit"], "unsupported")

    def test_analogy_needs_corroboration_when_supporting_work_is_missing(self):
        data = self.certified()
        self.assertEqual(assessment.assess(data)["fit"], "transfer")
        data["matches"][0].update(match="transfer")
        self.assertEqual(assessment.assess(data)["action"], "verify")
        data["matches"][2].update(match="direct", evidence=["E1"])
        self.assertEqual(assessment.assess(data)["action"], "review")
        for row in data["matches"][:2]:
            row.update(match="direct")
        self.assertEqual(assessment.assess(data)["fit"], "direct")

    def test_private_redirect_rejected(self):
        self.data["employer"]["url"] += "?session=hidden"
        with self.assertRaises(ValueError):
            assessment.freeze(self.data["employer"])

    def test_criteria_locked_but_mapping_order_independent(self):
        employer = self.data["employer"]
        self.assertEqual(assessment.freeze(dict(reversed(list(employer.items())))), self.data["sha256"])
        prior = assessment.assess(self.data)
        self.data["matches"].reverse()
        self.assertEqual(assessment.assess(self.data), prior)
        for field, value in (("role", "Guide"), ("key", "museum:other"), ("url", "https://example.org")):
            with self.assertRaisesRegex(ValueError, "fingerprint"):
                assessment.assess(dict(self.data, employer=dict(employer, **{field:value})))
        for field, value in (("need", "Tidy rooms"), ("kind", "important"), ("basis", "Duties 2")):
            data = deepcopy(self.data)
            data["employer"]["requirements"][0][field] = value
            with self.assertRaisesRegex(ValueError, "fingerprint"):
                assessment.assess(data)

    def test_reject_bad_employer_inputs(self):
        employer = self.data["employer"]
        rows = employer["requirements"]
        for invalid in [dict(employer, evidence=[]), dict(employer, url="http://example.org"),
                        dict(employer, url="https://example.org?token=hidden"),
                        dict(employer, requirements=rows[2:])]:
            with self.assertRaises(ValueError):
                assessment.freeze(invalid)
        for changes in (dict(id="c1"), dict(need=" RESOLVE  group booking CLASHES "),
                        dict(kind="must"), dict(basis=" "), dict(weight=2)):
            with self.assertRaises(ValueError):
                assessment.freeze(dict(employer, requirements=rows + [dict(rows[1], id="C3",
                    need="Discuss exhibits") | changes]))

    def test_matches_require_exact_coverage_and_sourced_facts(self):
        rows = self.data["matches"]
        for invalid in [rows[1:], rows + [rows[0]], rows + [dict(rows[1], id="other")]]:
            with self.assertRaises(ValueError):
                assessment.assess(dict(self.data, matches=invalid))
        for changes in (dict(evidence=[]), dict(evidence=["E1", "E1"]), dict(evidence=["absent"]),
                        dict(match="conflict"), dict(match="missing"), dict(match="partial"),
                        dict(why=""), dict(override=True)):
            with self.assertRaises(ValueError):
                assessment.assess(dict(self.data, matches=[dict(rows[0], **changes)] + rows[1:]))
        for changes in (dict(status="unverified"), dict(status="inferred"), dict(source=" ")):
            data = deepcopy(self.data)
            data["evidence"][2].update(changes)
            with self.assertRaisesRegex(ValueError, "verified"):
                assessment.assess(data)

    def test_malformed_context_and_hidden_overrides(self):
        for changes in (dict(goal=" "), dict(relevance="great"), dict(history=True), dict(gates=[]),
                        dict(gates={"listing":True}), dict(eligibility="pass"), dict(sha256=None)):
            with self.assertRaises(ValueError):
                assessment.assess(dict(self.data, **changes))

    def test_cli_round_trip_and_duplicate_property(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.json"

            def run(mode, body):
                path.write_text(body, encoding="utf-8")
                return subprocess.run([sys.executable, "-B", assessment.__file__, mode, str(path)],
                                      capture_output=True, text=True)

            frozen = run("freeze", json.dumps(self.data["employer"]))
            self.assertEqual(frozen.stdout.strip(), self.data["sha256"], frozen.stderr)
            checked = run("assess", json.dumps(self.data))
            self.assertEqual(checked.returncode, 0, checked.stderr)
            self.assertEqual(json.loads(checked.stdout), assessment.assess(self.data))
            bad = run("assess", '{"history":"tracked","history":"new"}')
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn("Duplicate JSON property", bad.stderr)
            self.assertNotIn("Traceback", bad.stderr)


if __name__ == "__main__":
    unittest.main()
