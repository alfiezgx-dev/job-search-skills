"""The packet handoff should surface one review step without exposing draft text."""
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
import next_move
import proof


class NextMoveTests(unittest.TestCase):
    def setUp(self):
        self.search, self.draft, self.support = (
            proof.read(ROOT / "examples" / (f + ".json")) for f in ("search", "packet", "support"))
        self.job = self.search["jobs"][0]
        self.index = proof.index(self.search, self.draft, self.support, "v1")

    def assess(self):
        return next_move.assess(self.search, self.draft, self.index, date(2026, 4, 20))

    def test_listing_decisions_come_before_packet_review(self):
        for key, step in [("ink:88", "check-history"), ("fern:41", "redirect"),
                          ("moss:3", "verify-requirements"), ("missing", "reconcile-listing")]:
            with self.subTest(key=key):
                self.draft["key"] = key
                self.assertEqual(self.assess()["step"], step)

    def test_duplicate_by_canonical_url_blocks_review(self):
        self.search["jobs"].append(dict(self.job, key="other:17", url=self.job["url"] + "?utm_source=feed"))
        self.assertEqual(self.assess()["step"], "reconcile-listing")

    def test_destination_and_check_dates_must_match(self):
        self.job["role"] = "Different role"
        self.assertEqual(self.assess()["step"], "check-destination")
        self.job.update(role=self.draft["role"], checked="2026-04-20")
        self.assertEqual(self.assess()["step"], "recheck-date")
        self.draft["checked"] = "2026-04-01"
        self.assertEqual(self.assess()["step"], "recheck-date")

    def test_changed_evidence_and_copy_report_only_field_names(self):
        self.search["evidence"][2]["source"] = "Revised pilot log"
        self.draft["answers"][0]["answer"] = "New private text"
        self.assertEqual(self.assess(), {
            "key": "kite:17", "practice": True, "step": "audit-changes",
            "fields": ["answer.0", "answer.1", "interview", "job.0.bullet.1", "packet", "summary"]})

    def test_answers_notes_and_job_header_do_not_cover_a_required_cv_claim(self):
        # E7 already supports answer.0 in the example.
        for field in ("interview", "job.0"):
            self.support[field].append("E7")
        self.index = proof.index(self.search, self.draft, self.support, "v2")
        req = {"need": "Identify the approver", "must": True, "evidence": ["E7"]}
        self.job["requirements"].append(req)
        self.assertEqual(self.assess(), {"key": "kite:17", "practice": True,
                                         "step": "review-cv-evidence", "requirement_indices": [3]})
        req["must"] = False
        self.assertEqual(self.assess()["step"], "practice-review")

    def test_unexpected_index_data_requires_rebuild(self):
        self.index["fields"]["summary"]["extra"] = True
        with self.assertRaises(ValueError):
            self.assess()

    def test_cli_rehearsal_is_limited_to_fictional_packets(self):
        with tempfile.TemporaryDirectory() as work:
            packet, index = Path(work) / "packet.json", Path(work) / "index.json"
            command = [sys.executable, SKILL / "next_move.py", ROOT / "examples/search.json",
                       packet, index, "--rehearse-on", "2026-04-20"]
            for fictional in (True, False):
                self.draft["fictional"] = fictional
                self.index = proof.index(self.search, self.draft, self.support, "v1")
                packet.write_text(json.dumps(self.draft), encoding="utf-8")
                index.write_text(json.dumps(self.index), encoding="utf-8")
                result = subprocess.run(command, capture_output=True, text=True)
                if fictional:
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(json.loads(result.stdout),
                                     {"key": "kite:17", "step": "practice-review", "practice": True})
                else:
                    self.assertEqual(self.assess()["step"], "personal-review")
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")

    def test_numeric_schema_must_be_an_integer(self):
        for value in (True, 1.0, "1"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.index["schema"] = value
                self.assess()
