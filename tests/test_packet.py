"""Offline checks for a private single-role packet."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "examples" / "packet.json"
sys.path.insert(0, str(ROOT / "skills" / "job-search" / "scripts"))
import packet


class PacketTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(DEMO.read_text(encoding="utf-8"))

    def test_demo_matches_listing(self):
        search = json.loads((DEMO.parent / "search.json").read_text(encoding="utf-8"))
        listing = next(j for j in search["jobs"] if j["key"] == self.data["key"])
        for field in ("company", "role", "url", "checked"):
            self.assertEqual(self.data[field], listing[field])
        page = packet.render(self.data)
        self.assertIn("Fictional example", page)
        self.assertIn("22% to 13%", page)
        self.assertNotIn("500 hours", page)
        self.assertNotIn("<h2>Education", page)
        self.assertEqual(page.count("<a "), 1)
        self.assertEqual(page.count("data-copy="), 3)
        self.assertIn("kite:17 · Kite Index", page)
        self.assertIn("selectNodeContents", page)
        self.assertIn("window.print()", page)
        self.assertIn("@media print{\n.screen{display:none!important}", page)
        for tag in ("<form", "fetch(", "<script src", "innerHTML"):
            self.assertNotIn(tag, page)

    def test_multiple_jobs_and_print_boundary(self):
        self.data["positions"].append(dict(self.data["positions"][0], title="Second position"))
        self.data["education"] = ["Example School"]
        page = packet.render(dict(self.data, fictional=False))
        cv = page.split("<article", 1)[1].split("</article>", 1)[0]
        self.assertIn("Second position", cv)
        self.assertIn("Example School", cv)
        self.assertNotIn("Kite Index", cv)
        self.assertNotIn(self.data["answers"][0]["answer"], cv)
        self.assertNotIn("Fictional example", page)

    def test_untrusted_text(self):
        payload = '</script><img src="bad"> & 李'
        self.data["positions"][0]["bullets"] = [payload]
        self.data["answers"][0]["answer"] = payload
        page = packet.render(dict(self.data, name=payload, interview=payload))
        self.assertNotIn(payload, page)
        self.assertEqual(page.count("&lt;/script&gt;&lt;img src=&quot;bad&quot;&gt; &amp; 李"), 5)

    def test_require_public_link_and_review_date(self):
        for url in ("http://example.org", "javascript:alert(1)", "https://user@site.org",
                    "https://jobs.example.org/?token=secret", 'https://site.org/"onclick="go',
                    "https://localhost", "https://127.0.0.1", "https://site.org/\n"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                packet.render(dict(self.data, url=url))
        for checked in (None, "2024-02-31", "20250402", "9999-12-31"):
            with self.subTest(checked=checked), self.assertRaises(ValueError):
                packet.render(dict(self.data, checked=checked))

    def test_require_reviewable_materials(self):
        for field, value in (("role", ""), ("contact", None), ("answers", [{}]),
                             ("positions", []), ("positions", [None]), ("education", "School")):
            with self.subTest(field=field), self.assertRaises(ValueError):
                packet.render(dict(self.data, **{field: value}))

    def test_cli_writes_new_private_file_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "private" / "packet.html"
            cmd = [sys.executable, packet.__file__, DEMO, "--out", target]
            first = subprocess.run(cmd, check=True, capture_output=True)
            self.assertFalse(first.stdout)
            self.assertEqual(target.read_text(encoding="utf-8"), packet.render(self.data))
            if os.name == "posix":
                self.assertEqual(target.stat().st_mode & 0o077, 0)
            target.write_text("original", encoding="utf-8")
            retry = subprocess.run(cmd, capture_output=True)
            self.assertNotEqual(retry.returncode, 0)
            self.assertIn(b"already exists", retry.stderr)
            self.assertEqual(target.read_text(encoding="utf-8"), "original")

    def test_no_answer_required_or_fake_form(self):
        page = packet.render(dict(self.data, answers=[]))
        self.assertNotIn("Application answers", page)
        self.assertNotIn("Open listing", page)
        self.assertIn("View shortlist", page)
        live = packet.render(dict(self.data, fictional=False, answers=[]))
        self.assertIn('href="' + self.data['url'] + '"', live)
        self.assertNotIn("View shortlist", live)

    def test_reproducible_public_packet(self):
        self.assertTrue(self.data["fictional"])
        self.assertEqual(packet.render(self.data), (ROOT / 'docs/packet.html').read_text(encoding="utf-8"))

    def test_rehearsal_is_clearly_separate_and_has_no_destination(self):
        from datetime import date
        day = date(2026, 4, 20)
        page = packet.render(self.data, rehearsal=day)
        self.assertIn("Do not submit", page)
        self.assertIn("Practice only", page)
        self.assertNotIn("Before you submit", page)
        self.assertNotIn("submit the application", page)
        self.assertIn("Mock listing · " + self.data["url"], page)
        self.assertNotIn("<a ", page)
        for draft in (dict(self.data, fictional=False),
                      dict(self.data, url="https://example.org.another.org/listing"),
                      dict(self.data, url="https://otherexample.org/job")):
            with self.assertRaises(ValueError):
                packet.render(draft, rehearsal=day)
        for bad in (date(2026, 1, 1), date(9999, 1, 1)):
            with self.assertRaises(ValueError):
                packet.render(self.data, rehearsal=bad)

    def test_rehearsal_requires_current_evidence_at_the_chosen_date(self):
        import proof
        from datetime import date
        with tempfile.TemporaryDirectory() as work:
            target = Path(work) / "rehearsal.html"
            idx = Path(work) / "index.json"
            search = DEMO.parent / "search.json"
            proof.save(idx, proof.index(proof.read(search), self.data,
                                        proof.read(DEMO.parent / "support.json"), "practice"))
            cmd = [sys.executable, packet.__file__, DEMO, "--out", target, "--rehearse-on"]
            checks = ["--index", idx, "--search", search]
            for bad in (["2026-04-20"], ["2026-05-01", *checks], ["2026-02-31", *checks]):
                self.assertNotEqual(subprocess.run(cmd + bad, capture_output=True).returncode, 0)
                self.assertFalse(target.exists())
            subprocess.run(cmd + ["2026-04-20", *checks], capture_output=True, check=True)
            self.assertEqual(target.read_text(encoding="utf-8"),
                             packet.render(self.data, rehearsal=date(2026, 4, 20)))
