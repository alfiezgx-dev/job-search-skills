"""Public demo and private report boundaries, end to end."""
import json
from pathlib import Path
import re
import tempfile
import unittest

import hunt


class WorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.demo = hunt.demo_data()

    def test_repeatable_demo(self):
        self.assertEqual(self.demo, hunt.demo_data())
        self.assertEqual(hunt.render(self.demo),
                         (hunt.ROOT / "docs/index.html").read_text(encoding="utf-8"))

    def test_exclusions_beat_percentage(self):
        rows = self.demo["rows"]
        self.assertEqual([r["verdict"] for r in rows],
                         ["shortlist"] * 2 + ["verify"] * 2 + ["skip"] * 2 + ["tracked"])
        self.assertEqual(rows[1]["coverage"], 75)
        self.assertEqual({r["verdict"] for r in rows if r["coverage"] == 100},
                         {"shortlist", "verify", "skip", "tracked"})

    def test_counterfactual(self):
        data = hunt.load(hunt.EXAMPLES / "search.json")
        moss = next(j for j in data["jobs"] if j["key"] == "moss:3")
        moss["gates"]["sponsorship"] = "pass"
        board = hunt.build(data, {"rows": []}, hunt.date(2026, 4, 20))
        updated = next(r for r in board["rows"] if r["key"] == "moss:3")
        self.assertEqual((updated["verdict"], updated["coverage"]), ("shortlist", 100))

    def test_receipts_and_interviews(self):
        self.assertEqual(len(self.demo["ledger"]), 4)
        self.assertEqual(sorted(r["stage"] for r in self.demo["ledger"]),
                         ["confirmed", "interview", "sent", "uncertain"])

    def test_private_ledger_suppresses_existing_role(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "history.sqlite"
            hunt.ledger(db, "add", "KITE:17", "uncertain", "--proof", "portal: timeout",
                        "--company", "Kite Index", "--role", "Service Design Lead",
                        "--material", "local-only")
            result = hunt.build(hunt.load(hunt.EXAMPLES / "search.json"),
                                json.loads(hunt.ledger(db, "report", "--json")),
                                hunt.date(2026, 4, 20))
            row = next(r for r in result["rows"] if r["key"] == "kite:17")
            self.assertEqual(row["verdict"], "tracked")
            self.assertFalse(result["demo"])
            for secret in ("local-only", "portal: timeout"):
                self.assertNotIn(secret, hunt.render(result))

    def test_safe_text(self):
        data = hunt.load(hunt.EXAMPLES / "search.json")
        claim = "</script><b>Example & 测试</b>"
        data["evidence"][0]["claim"] = claim
        rendered = hunt.render(hunt.build(data, {"rows":[]}, hunt.date(2026, 4, 20)))
        self.assertNotIn(claim, rendered)
        payload = re.search(r'id="data">(.*?)</script>', rendered)[1]
        self.assertEqual(json.loads(payload)["evidence"][0]["claim"], claim)
        self.assertNotIn("innerHTML", rendered)

    def test_output_protection(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "report.html"
            hunt.write_board(target, "one", False)
            with self.assertRaises(ValueError):
                hunt.write_board(target, "two", False)
            self.assertEqual(target.read_text(), "one")
            hunt.write_board(target, "two", True)
            self.assertEqual(target.read_text(), "two")
            with self.assertRaises(ValueError):
                hunt.write_board(target.with_suffix(".db"), "bad", True)

    def test_skill_metadata_and_references(self):
        skills = list((hunt.ROOT / "skills").glob("*/SKILL.md"))
        self.assertEqual({p.parent.name for p in skills},
                         {"job-search", "career-interview", "resume-evidence", "shortlist-jobs", "track-applications"})
        for path in skills:
            text = path.read_text(encoding="utf-8")
            self.assertIn("name: " + path.parent.name + "\n", text.split("---")[1])
            self.assertNotIn("TODO", text)
            self.assertIn("$" + path.parent.name, (path.parent / "agents/openai.yaml").read_text())
            for ref in re.findall(r'\]\((references/[^)]+)\)', text):
                self.assertTrue((path.parent / ref).is_file(), ref)
