"""Role-specific pay checks using fictional employer postings."""
from copy import deepcopy
from datetime import date
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/job-search/scripts"))
import pay

AS_OF = date(2026, 4, 20)


class PayTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "examples/pay.json").read_text(encoding="utf-8"))
        self.role = self.data["roles"][0]
        self.rows = self.data["observations"]

    def first(self):
        return pay.assess(self.data, AS_OF)["roles"][0]

    def test_same_target_different_employers_and_no_private_amounts(self):
        before = deepcopy(self.data)
        report = pay.assess(self.data, AS_OF)
        self.assertEqual(self.data, before)
        self.assertTrue(report["review_only"])
        for private in ("33500", "37000", "study rooms", "Fictional CV"):
            self.assertNotIn(private, json.dumps(report))
        first, second = report["roles"]
        self.assertEqual(first["employer"]["band"], [34000, 38000])
        self.assertEqual(first["employer"]["target_position"], "inside")
        self.assertEqual(second["employer"]["target_position"], "above")
        self.assertEqual((first["floor_gate"], second["floor_gate"]), ("pass", "fail"))
        for role in (first, second):
            peers = role["benchmark"]
            self.assertEqual(peers["band"], [35000, 39000])
            self.assertEqual(peers["target_position"], "inside")
            self.assertEqual(len(peers["sources"]), 3)
            self.assertNotIn(role["key"], {p["key"] for p in peers["sources"]})
            self.assertEqual([r["reason"] for r in role["excluded"]], ["duplicate", "basis"])

    def test_exact_bounds_and_missing_preferences(self):
        for target, position in [(33999, "below"), (34000, "inside"), (38000, "inside"),
                                 (38001, "above"), (None, "unset")]:
            self.role.update(target=target)
            self.assertEqual(self.first()["employer"]["target_position"], position)
        for floor, gate in [(34000, "pass"), (34001, "unknown"), (38000, "unknown"),
                            (38001, "fail"), (None, None)]:
            self.role.update(floor=floor)
            self.assertEqual(self.first().get("floor_gate"), gate)
        self.assertNotIn("floor_gate", self.first())

    def test_peers_cannot_confirm_a_budget(self):
        self.rows.pop(0)
        row = self.first()
        self.assertEqual(row["employer"]["status"], "unknown")
        self.assertEqual(row["floor_gate"], "unknown")
        self.assertEqual(row["benchmark"]["target_position"], "inside")
        self.assertIn("approved", row["guidance"])
        self.rows.clear()
        self.assertEqual(self.first()["benchmark"]["status"], "insufficient")

    def test_exclude_mismatched_uncertain_and_outdated_rows(self):
        original = self.rows[1]
        for field, values in [
            ("market", ["West Quay", "remote", None]), ("level", ["senior", "unknown"]),
            ("function", ["ticketing"]), ("currency", ["EUR"]), ("kind", ["board", None]),
            ("basis", ["ote", "contract", "net", "monthly", "total", None]),
            ("checked", [None, "2026-01-19", "2026-04-21"]), ("source", [None]),
            ("high", [None]), ("low", [None])
        ]:
            for value in values:
                with self.subTest(field=field, value=value):
                    self.rows[1] = dict(original, **{field: value})
                    result = self.first()
                    self.assertIsNone(result["benchmark"]["band"])
                    self.assertEqual(result["employer"]["target_position"], "inside")
        self.rows[1] = dict(original, checked="2026-01-20")
        self.assertEqual(self.first()["benchmark"]["status"], "available")

    def test_unresolved_remote_or_wrong_basis_cannot_pass(self):
        for changes in (dict(market="remote"), dict(market=None), dict(basis="hourly")):
            self.data["roles"][0] = dict(self.role, **changes)
            result = self.first()
            self.assertEqual(result["floor_gate"], "unknown")
            self.assertEqual(result["employer"]["target_position"], "unknown")
            self.assertIsNone(result["benchmark"]["band"])

    def test_distinct_bands_on_one_listing_require_exact_geography(self):
        self.rows.append(dict(self.rows[0], market="West Quay", low=40000, high=44000))
        self.assertEqual(self.first()["employer"]["band"], [34000, 38000])
        self.role.update(market="West Quay")
        self.assertEqual(self.first()["employer"]["band"], [40000, 44000])
        self.assertIsNone(self.first()["benchmark"]["band"])

    def test_conflicting_quotes_are_quarantined(self):
        self.rows.append(dict(self.rows[0], high=41000, checked="2026-04-20"))
        self.assertEqual(self.first()["employer"]["status"], "conflict")
        self.assertEqual(self.first()["floor_gate"], "unknown")
        self.rows[-1] = dict(self.rows[1], key="another", company="Another",
                             source=self.rows[1]["source"] + "?utm_campaign=mirror")
        self.assertIsNone(self.first()["benchmark"]["band"])

    def test_one_source_cannot_validate_two_jobs_at_the_same_employer(self):
        self.rows.append(dict(self.rows[0], key="museum:visits:43", low=28000, high=31000))
        self.data["roles"].append(dict(self.role, key="museum:visits:43"))
        report = pay.assess(self.data, AS_OF)
        for row in report["roles"][::2]:
            self.assertEqual(row["employer"]["status"], "conflict")
            self.assertEqual(row["floor_gate"], "unknown")
        self.rows[-1].update(source="https://jobs.example.org/museum/43")
        self.assertEqual(self.first()["floor_gate"], "pass")
        self.assertEqual(self.first()["excluded"][-1]["reason"], "same_employer")

    def test_one_vote_per_employer_and_no_order_dependence(self):
        self.rows.append(dict(self.rows[2], company="  FICTIONAL sail   archive ",
                              key="sail:old", source="https://jobs.example.org/sail/old",
                              checked="2026-04-17", low=10000, high=20000))
        original = self.first()
        self.assertEqual(original["benchmark"]["band"], [35000, 39000])
        self.rows.reverse()
        self.assertEqual(self.first()["benchmark"], original["benchmark"])

    def test_outlier_vs_split_market(self):
        self.rows[1].update(low=900000, high=990000)
        self.assertEqual(self.first()["benchmark"]["band"], [36000, 40000])
        self.rows[2].update(low=50000, high=60000)
        result = self.first()
        self.assertEqual(result["benchmark"]["status"], "conflict")
        self.assertIsNone(result["benchmark"]["band"])
        self.assertIn("mixed", result["guidance"])

    def test_scope_and_private_minimum_change_guidance(self):
        self.assertIn("matched responsibility", self.first()["guidance"])
        self.role.pop("scope_proof")
        self.assertIn("Establish", self.first()["guidance"])
        self.role.update(target=32000)
        self.assertIn("private minimum", self.first()["guidance"])

    def test_reject_bad_inputs_and_unverified_scope(self):
        for changes in (dict(target=True), dict(target=3.5), dict(floor=-1), dict(currency="$"),
                        dict(authorized=True), dict(scope_proof=["missing"]), dict(key="QUAY:visits:15")):
            self.data["roles"][0] = dict(self.role, **changes)
            with self.assertRaises(ValueError):
                self.first()
        self.data["roles"][0] = self.role
        original = self.rows[0]
        for changes in (dict(low=39000), dict(high="38000"), dict(low=False),
                        dict(checked="2026-02-30"), dict(source="https://example.org/?token=hidden")):
            self.rows[0] = dict(original, **changes)
            with self.assertRaises(ValueError):
                self.first()
        self.rows[0] = original
        self.data["evidence"][0].update(status="inferred")
        with self.assertRaisesRegex(ValueError, "verified"):
            self.first()

    def test_range_overlap_and_uncertain_basis(self):
        for target, position in [([32000, 33000], "below"), ([32000, 34000], "partial"),
                                 ([34000, 38000], "inside"), ([34000, 39000], "partial"),
                                 ([35000, 41000], "partial"), ([39000, 41000], "above")]:
            self.role.update(target=target)
            row = self.first()
            self.assertEqual(row["employer"]["target_position"], position)
            self.assertEqual(row["public_overlap"], [35000, 38000])
            self.assertNotIn("target", row)
            self.assertNotIn("floor", row)
        for target in [[True, 39000], [40000, 35000], [-2, 0], [1], ["1", "2"]]:
            self.role.update(target=target)
            with self.assertRaises(ValueError):
                self.first()
        self.role.update(target=None)
        self.rows[0].update(basis="annual_unspecified")
        self.assertIsNone(self.first()["public_overlap"])
        self.assertEqual(self.first()["floor_gate"], "unknown")

    def test_assessment_gate_never_unlocks_an_existing_hold(self):
        data = json.loads((ROOT / "examples/assessment.json").read_text())
        original = deepcopy(data)
        for floor, decision in [(None, "verify"), (30000, "verify"), (35500, "verify"), (39000, "skip")]:
            self.role.update(floor=floor)
            joined = pay.attach(data, pay.assess(self.data, AS_OF))
            self.assertEqual(pay.assessment.assess(joined)["action"], decision)
            self.assertEqual(data, original)
        self.role.update(floor=30000)
        report = pay.assess(self.data, AS_OF)
        for state in ("unknown", "fail"):
            data["gates"]["pay"] = state
            self.assertEqual(pay.attach(data, report)["gates"]["pay"], state)
        for field in ("key", "company"):
            altered = deepcopy(report)
            altered["roles"][0][field] = "different"
            with self.assertRaises(ValueError):
                pay.attach(data, altered)
        self.rows[0].update(source="https://jobs.example.org/other")
        with self.assertRaises(ValueError):
            pay.attach(data, pay.assess(self.data, AS_OF))

    def test_private_cli_handoff_and_replay(self):
        raw = subprocess.check_output([sys.executable, pay.__file__, ROOT / "examples/pay.json",
                                       "--as-of", AS_OF.isoformat(), "--assessment",
                                       ROOT / "examples/assessment.json"])
        self.assertEqual(json.loads(raw)["gates"]["pay"], "pass")
        self.assertNotIn(b"33500", raw)
        output = subprocess.check_output([sys.executable, ROOT / "benchmarks/search_and_pay.py"])
        replay = json.loads(output)
        self.assertEqual([replay[k] for k in ("headings", "with_duties", "after_refusal")], [1, 2, 0])
        self.assertEqual(replay["first_role"], dict(action="verify", qualification="unknown",
                                                     pay="pass", fit="transfer"))

    def test_cli_and_duplicate_json_fields(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "fixture.json"
            cmd = [sys.executable, "-B", pay.__file__, str(path), "--as-of", AS_OF.isoformat()]
            path.write_text(json.dumps(self.data), encoding="utf-8")
            ok = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stderr)
            self.assertEqual(json.loads(ok.stdout), pay.assess(self.data, AS_OF))
            path.write_text('{"roles": [], "roles": []}', encoding="utf-8")
            bad = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn("Duplicate JSON property", bad.stderr)
            self.assertNotIn("Traceback", bad.stderr)


if __name__ == "__main__":
    unittest.main()
