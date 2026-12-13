"""Exercise the command line against an isolated, disposable database."""

from contextlib import redirect_stderr, redirect_stdout
from datetime import date, timedelta
from io import StringIO
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "track-applications" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import ledger  # noqa: E402


class LedgerTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = Path(directory.name) / "local records" / "jobs.sqlite3"

    def run_cli(self, *args, fails=False):
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            if fails:
                with self.assertRaises(SystemExit) as caught:
                    ledger.main(["--db", str(self.db), *args])
                self.assertEqual(caught.exception.code, 2)
                return err.getvalue()
            ledger.main(["--db", str(self.db), *args])
        return out.getvalue()

    def add(self, stage, proof=None, at="2024-01-01", key="demo-1", *extra):
        args = ["add", key, stage, "--at", at, "--company", "Example", "--role", "Analyst"]
        if proof:
            args.extend(["--proof", proof])
        return self.run_cli(*args, *extra)

    def report(self):
        return json.loads(self.run_cli("report", "--json"))

    def test_identity_and_permissions(self):
        self.run_cli("add", "demo-1", "prepared", fails=True)
        self.add("prepared", key="DEMO-1")
        self.run_cli("add", "demo-1", "prepared", "--company", "Other", fails=True)
        self.run_cli("add", "demo-1", "prepared", "--role", "Other", fails=True)
        self.add("prepared", key="demo-2")
        self.assertEqual([r["key"] for r in self.report()["rows"]], ["demo-1", "demo-2"])
        if os.name == "posix":
            self.assertEqual(self.db.stat().st_mode & 0o777, 0o600)

    def test_uncertain_and_sent_do_not_confirm(self):
        self.add("prepared")
        self.add("uncertain", "portal: timeout after submit")
        self.assertEqual(self.report()["stats"]["submitted"], 0)
        self.run_cli("add", "demo-1", "sent", "--proof", "sent folder: application sent")
        stats = self.report()["stats"]
        self.assertEqual((stats["submitted"], stats["sent"], stats["confirmed"]), (1, 1, 0))
        self.add("confirmed", "email: receipt", key="demo-2")
        stats = self.report()["stats"]
        self.assertEqual((stats["submitted"], stats["sent"], stats["confirmed"]), (2, 1, 1))

    def test_repeated_receipt_and_later_outcome(self):
        self.add("prepared", None, "2024-01-01", "demo-1", "--material", "cv-v2")
        self.add("confirmed", "portal: application received", "2024-01-02")
        self.add("interview", "recruiter: interview invitation", "2024-01-03")
        self.add("interview", "recruiter: interview invitation #round2", "2024-01-04")
        self.add("rejected", "email: rejected", "2024-01-05")
        result = self.add("confirmed", " Portal: Application RECEIVED ", "2024-01-06")
        self.assertIn("already recorded", result)
        self.assertEqual(len(json.loads(self.run_cli("history", "demo-1"))), 5)
        report = self.report()
        row = report["rows"][0]
        self.assertEqual((row["stage"], row["material"]), ("rejected", "cv-v2"))
        self.assertNotIn("proof", row)
        self.assertEqual([report["stats"][k] for k in
                          ("applications", "submitted", "confirmed", "interview", "rejected")],
                         [1, 1, 1, 1, 1])

    def test_only_observed_milestones_count_and_backfills_preserve_latest(self):
        self.add("offer", "email: offer", "2024-01-04")
        self.assertEqual(self.report()["stats"]["submitted"], 0)
        self.add("confirmed", "portal: application received", "2024-01-02")
        self.add("sent", "email: sent", "2024-01-01")
        row = self.report()["rows"][0]
        self.assertTrue(row["sent"] and row["confirmed"] and row["offer"])
        self.assertFalse(row["interview"])
        self.assertEqual(row["stage"], "offer")
        self.run_cli("add", "demo-1", "prepared", "--at", "2024-01-03", fails=True)
        self.add("withdrawn", "user: withdrawn", "2024-01-05")
        self.run_cli("add", "demo-1", "rejected", "--proof", "email: rejected", fails=True)
        self.assertEqual(self.report()["rows"][0]["stage"], "withdrawn")

    def test_follow_up_and_date_validation(self):
        today = date.today()
        self.add("prepared", key="demo-0")
        self.add("prepared", None, "2024-01-01", "demo-1", "--due", today.isoformat())
        self.assertEqual(self.report()["rows"][0]["key"], "demo-1")
        self.assertEqual(self.report()["stats"]["due_now"], 1)
        self.assertIn("* due ", self.run_cli("report"))
        for opts in (["--at", "2024-02-30"], ["--at", "20240301"],
                     ["--at", (today + timedelta(days=1)).isoformat()],
                     ["--at", "2024-02-01", "--due", "2024-01-31"]):
            self.run_cli("add", "demo-1", "confirmed", "--proof", "email: receipt",
                         *opts, fails=True)
        self.run_cli("add", "demo-1", "withdrawn", "--proof", "user: withdrawn",
                     "--due", today.isoformat(), fails=True)
        self.add("rejected", "email: rejected")
        self.assertEqual(self.report()["stats"]["due_now"], 0)

    def test_evidence_is_stage_specific(self):
        self.add("prepared")
        for stage in ledger.STAGES[1:]:
            self.run_cli("add", "demo-1", stage, fails=True)
        for stage, proof in (("sent", "portal: clicked submit"),
                             ("confirmed", "received"),
                             ("confirmed", "sent folder: receipt"),
                             ("confirmed", "portal: no receipt"),
                             ("confirmed", "portal: pending"),
                             ("rejected", "user: no reply"),
                             ("offer", "email: interview invitation")):
            self.run_cli("add", "demo-1", stage, "--proof", proof, fails=True)
        self.assertEqual(self.report()["rows"][0]["stage"], "prepared")

    def test_rejects_common_private_inputs_without_echoing_them(self):
        self.add("prepared")
        for detail in ("person@example.invalid", "+1 555 010 1000", "password=placeholder",
                       "https://example.invalid", "a\nb"):
            error = self.run_cli("add", "demo-1", "uncertain", "--proof",
                                 "user: " + detail, fails=True)
            self.assertNotIn(detail, error)
        self.run_cli("add", "demo-1", "prepared", "--material", "/tmp/example", fails=True)
        self.run_cli("add", "token-123", "prepared", "--company", "Example",
                     "--role", "Analyst", fails=True)
        self.assertEqual(self.report()["stats"]["applications"], 1)

    def test_read_commands_do_not_create_empty_databases(self):
        self.run_cli("report", fails=True)
        self.run_cli("history", "demo-1", fails=True)
        self.assertFalse(self.db.exists())


if __name__ == "__main__":
    unittest.main()
