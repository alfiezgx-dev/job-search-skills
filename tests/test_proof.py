"""One correction must invalidate only dependent passages, across every draft."""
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
import proof


class ProofTests(unittest.TestCase):
    def setUp(self):
        self.data, self.draft, self.map = (
            proof.read(ROOT / "examples" / (f + ".json")) for f in ("search", "packet", "support"))
        self.record = proof.index(self.data, self.draft, self.map, "cv-v1")

    def test_selective_invalidation(self):
        old = deepcopy(self.record)
        self.data["evidence"][2]["status"] = "unverified"
        result = proof.compare(self.data, self.record)
        self.assertTrue(result["review"])
        self.assertEqual(result["changes"], {
            "summary": ["E3"], "answer.1": ["E3"], "job.0.bullet.1": ["E3"], "interview": ["E3"]})
        self.assertFalse(result["checked_packet"])
        self.assertEqual(self.record, old)

    def test_version_keeps_previously_sent_material_intact(self):
        new = deepcopy(self.draft)
        new["interview"] = "How did you propose a reminder?"
        new["summary"] = "Service coordinator who designed a library reminder."
        new["positions"][0]["bullets"].pop(1)
        new["answers"].pop(1)
        support = {"summary": ["E1"], "job.0": ["E1"], "job.0.bullet.0": ["E1"],
                   "job.0.bullet.1": ["E2", "E4"], "answer.0": ["E1", "E2", "E7"], "interview": ["E1"]}
        newer = proof.index(self.data, new, support, "cv-v2")
        self.data["evidence"][2]["claim"] = "Revised result"
        self.assertTrue(proof.compare(self.data, self.record)["review"])
        self.assertFalse(proof.compare(self.data, newer)["review"])

    def test_each_of_changed_source_deleted_claim_and_changed_text_requires_review(self):
        for k in ("claim", "source", "deleted"):
            data = deepcopy(self.data)
            if k == "deleted":
                data["evidence"].pop(0)
            else:
                data["evidence"][0][k] += " changed"
            self.assertTrue(proof.compare(data, self.record)["review"])
        self.draft["answers"][0]["answer"] = "edited"
        self.draft["education"].append("added")
        result = proof.compare(self.data, self.record, self.draft)
        self.assertEqual(set(result["changes"]), {"answer.0", "education.0", "packet"})

    def test_no_unrelated_flags(self):
        self.data["evidence"][4]["source"] = "Other source"
        self.assertFalse(proof.compare(self.data, self.record, self.draft)["review"])

    def test_rehearsal_cannot_reuse_a_retracted_result(self):
        new = dict(self.draft, interview="Describe an example of learning at work.")
        general = proof.index(self.data, new, dict(self.map, interview=[]), "cv-v2")
        self.data["evidence"][2]["status"] = "unverified"
        self.assertIn("interview", proof.compare(self.data, self.record)["changes"])
        self.assertNotIn("interview", proof.compare(self.data, general)["changes"])

    def test_map_requires_full_sourced_coverage(self):
        for refs in (["E5"], ["E6"], ["missing"], [], ["E1", "E1"]):
            with self.assertRaises(ValueError):
                proof.index(self.data, self.draft, dict(self.map, summary=refs), "v2")
        self.map.pop("summary")
        with self.assertRaises(ValueError):
            proof.index(self.data, self.draft, self.map, "v2")

    def test_no_contact_text_and_no_overwrite(self):
        s = json.dumps(self.record)
        for word in ("Alex", "example.org", "Kite Index", "branches", "22%"):
            self.assertNotIn(word, s)
        with tempfile.TemporaryDirectory() as work:
            dest = Path(work) / "notes.json"
            proof.save(dest, self.record)
            with self.assertRaises(FileExistsError):
                proof.save(dest, self.record)

    def test_preflight_validates_identity_and_gates(self):
        now = date(2026, 4, 20)
        proof.preflight(self.data, self.record, self.draft, now)
        with self.assertRaises(ValueError):
            proof.preflight(self.data, self.record, self.draft, date(2026, 4, 30))
        for field, value in [("role", "Different title"), ("excluded", True),
                             ("open", False), ("gates", {"hours": "unknown"})]:
            changed = deepcopy(self.data)
            changed["jobs"][0][field] = value
            with self.assertRaises(ValueError):
                proof.preflight(changed, self.record, self.draft, now)

    def test_cli_stops_changed_packet_before_writing(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            data = root / "search.json"
            draft = root / "packet.json"
            idx = root / "proof.json"
            out = root / "scratch.html"
            today = date.today().isoformat()
            self.draft["checked"] = today
            self.data["jobs"][0]["checked"] = today
            data.write_text(json.dumps(self.data))
            draft.write_text(json.dumps(self.draft))
            def run(*args):
                return subprocess.run([sys.executable, *args], capture_output=True, text=True)
            result = run(SKILL / "proof.py", "index", data, draft, ROOT / "examples/support.json",
                         "--version", "v1", "--out", idx)
            self.assertEqual(result.returncode, 0, result.stderr)
            check = [SKILL / "proof.py", "check", data, idx, "--packet", draft, "--json"]
            render = [SKILL / "packet.py", draft, "--search", data, "--index", idx, "--out", out]
            self.assertEqual(run(*check).returncode, 0)
            self.assertEqual(run(*render).returncode, 0)
            out.unlink()
            self.draft["summary"] = "Overclaim"
            draft.write_text(json.dumps(self.draft))
            self.assertEqual(run(*check).returncode, 1)
            self.assertEqual(run(*render).returncode, 2)
            self.assertFalse(out.exists())
