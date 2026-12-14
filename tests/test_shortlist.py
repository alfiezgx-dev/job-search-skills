"""Offline checks for the shortlist CLI and its scoring contract."""

import json
import subprocess
import sys
import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "shortlist-jobs" / "scripts"))
import shortlist


TODAY = date(2026, 5, 10)
LINK = "https://jobs.example.org/openings/21"
PROOF = {"id": "E1", "claim": "Wrote SQL reports", "source": "Resume p. 1", "status": "verified"}


def listing(**changes):
    return {
        "key": "ats:atlas:21", "company": "Atlas", "role": "Analyst", "url": LINK,
        "checked": "2026-05-03", "open": True, "gates": {"location": "pass"},
        "requirements": [
            {"need": "SQL", "weight": 2, "evidence": ["E1", "E1"], "must": True},
            {"need": "Python"},
        ],
        **changes,
    }


def report(*jobs, tracked=(), evidence=(PROOF,), days=7):
    return shortlist.evaluate({"jobs": list(jobs), "tracked": list(tracked),
                               "evidence": list(evidence)}, TODAY, days)["rows"]


class ShortlistTests(unittest.TestCase):
    def test_weighted_once_per_requirement(self):
        row, = report(listing())
        self.assertEqual(row["verdict"], "shortlist")
        self.assertEqual(row["coverage"], 67)
        self.assertEqual(row["matched"], ["E1"])
        self.assertEqual(row["gaps"], ["Python"])
        self.assertIn("2/3", " ".join(row["reasons"]))

    def test_unsourced_unverified_and_inferred_never_score(self):
        for changes in [{"source": None}, {"source": " "}, {"status": "unverified"},
                        {"status": "inferred"}]:
            with self.subTest(changes=changes):
                row, = report(listing(), evidence=[dict(PROOF, **changes)])
                self.assertEqual((row["verdict"], row["coverage"], row["matched"]), ("verify", 0, []))
                self.assertEqual(row["gaps"], ["SQL", "Python"])
                self.assertIn(changes.get("status", "missing source"), " ".join(row["reasons"]))

    def test_unverified_extra_reference_preserves_eligible_match(self):
        job = listing()
        job["requirements"][0]["evidence"].append("E2")
        row, = report(job, evidence=[PROOF, dict(PROOF, status="unverified", id="E2")])
        self.assertEqual((row["verdict"], row["coverage"], row["matched"]), ("shortlist", 67, ["E1"]))
        self.assertIn("E2 (unverified)", " ".join(row["reasons"]))

    def test_missing_must_with_other_matches(self):
        job = listing()
        job["requirements"][1]["must"] = True
        row, = report(job)
        self.assertEqual((row["coverage"], row["verdict"]), (67, "verify"))
        self.assertIn("Python", " ".join(row["reasons"]))

    def test_blockers_take_priority_even_with_complete_coverage(self):
        for change in [{"open": False}, {"excluded": True},
                       {"gates": {"visa": "fail", "location": "unknown"}}]:
            with self.subTest(change=change):
                job = listing(checked=None, requirements=[{"need": "SQL", "evidence": ["E1"]}], **change)
                row, = report(job)
                self.assertEqual((row["verdict"], row["coverage"]), ("skip", 100))

    def test_check_dates_missing_gates_and_open(self):
        for change in [{"checked": "2026-05-02"}, {"checked": "2026-05-11"}, {"checked": None},
                       {"gates": {"visa": "unknown"}}, {"gates": {}}, {"open": None},
                       {"requirements": []}, {"requirements": [{"need": "SQL"}]}]:
            with self.subTest(change=change):
                self.assertEqual(report(listing(**change))[0]["verdict"], "verify")
        self.assertEqual(report(listing(), days=6)[0]["verdict"], "verify")
        self.assertEqual(report(listing(checked=TODAY.isoformat()), days=0)[0]["verdict"], "shortlist")

    def test_duplicate_links_keep_job_identity_and_conservative_verdict(self):
        duplicate = listing(key="board:11", open=False,
                            url="https://JOBS.EXAMPLE.ORG:443/openings/21/?gh_src=x&utm_source=y#apply")
        distinct = listing(key="ats:atlas:22", url=LINK + "?id=22")
        rows = report(listing(), duplicate, distinct)
        self.assertEqual([(r["url"], r["verdict"]) for r in rows], [(LINK + "?id=22", "shortlist"),
                                                                    (LINK, "skip")])
        self.assertIn("duplicate", " ".join(rows[1]["reasons"]))

    def test_ref_can_identify_a_vacancy_but_never_splits_the_same_key(self):
        first = listing(url=LINK + "?ref=21&utm_source=feed")
        second = listing(key="ats:atlas:22", url=LINK + "?ref=22")
        self.assertEqual({row["url"] for row in report(first, second)},
                         {LINK + "?ref=21", LINK + "?ref=22"})
        self.assertEqual(len(report(first, dict(first, url=LINK + "?ref=partner"))), 1)

    def test_transitive_duplicates_suppress_tracked_key(self):
        other = listing(key="board:22", url=LINK + "?id=22")
        bridge = listing(key="board:22", url=LINK + "?utm_medium=email")
        row, = report(listing(), other, bridge, tracked=["BOARD:22"])
        self.assertEqual((row["key"], row["verdict"]), ("board:22", "tracked"))
        self.assertIn("3 duplicate", " ".join(row["reasons"]))

    def test_keys_and_query_order_normalize_but_hash_routes_survive(self):
        first = listing(key="ATS:Atlas:21", url=LINK + "?b=2&a=1#jobs/5")
        copy = listing(key="other", url=LINK + "?a=1&utm_source=x&b=2#jobs/5")
        other = listing(key="different", url=LINK + "?a=1&b=2#jobs/6")
        rows = report(first, copy, other)
        self.assertEqual([r["key"] for r in rows], ["ats:atlas:21", "different"])

    def test_malformed_fields_report_input_paths(self):
        cases = [
            (listing(checked="2026-02-29"), "checked"),
            (listing(gates={"visa": "yes"}), "gates.visa"),
            (listing(open=1), "open"),
            (listing(requirements=[{"need": "SQL", "weight": True}]), "weight"),
            (listing(requirements=[{"need": "SQL", "must": "false"}]), "must"),
            (listing(requirements=[{"need": "SQL"}, {"need": "sql"}]), "repeats"),
            (listing(requirements=[{"need": "SQL", "evidence": ["E404"]}]), "unknown ID E404"),
            (listing(exclude=True), "unknown fields"),
        ]
        for job, error in cases:
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                report(job)
        with self.assertRaisesRegex(ValueError, "duplicates E1"):
            report(listing(), evidence=[PROOF, PROOF])

    def test_unsafe_links_are_rejected(self):
        for url in ["file:///tmp/file", "javascript:alert(1)", "//jobs.example.org/",
                    "https://user:pass@jobs.example.org", "http://jobs.example.org",
                    "https://127.0.0.1", "https://localhost", "https://[::1]",
                    "https://jobs.example.org:99999", LINK + "\n", LINK + "\\hidden", LINK + "%0d",
                    LINK + "?access_token=secret", LINK + "?X-Amz-Signature=secret"]:
            with self.subTest(url=url), self.assertRaisesRegex(ValueError, "url"):
                report(listing(url=url))

    def test_command_line_json_and_actionable_failures(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "input.json"
            cmd = [sys.executable, "-B", shortlist.__file__, str(path), "--as-of", str(TODAY)]
            path.write_text(json.dumps({"jobs": [listing()], "evidence": [PROOF]}), encoding="utf-8")
            out = subprocess.run(cmd + ["--json"], text=True, capture_output=True, check=True)
            self.assertEqual(json.loads(out.stdout), {"rows": report(listing())})
            self.assertNotIn(PROOF["source"], out.stdout)
            out = subprocess.run(cmd, text=True, capture_output=True, check=True)
            self.assertIn("SHORTLIST  67%", out.stdout)
            for bad, detail in [("{", "line 1"), ('{"jobs": [], "jobs": []}', "Duplicate JSON")]:
                path.write_text(bad, encoding="utf-8")
                result = subprocess.run(cmd, text=True, capture_output=True)
                self.assertEqual((result.returncode, result.stdout), (2, ""))
                self.assertIn(detail, result.stderr)
                self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
