"""Public fields from fictional Career-Ops exports. No live scans or external dependency."""
from pathlib import Path
import json
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/job-search/scripts"))
import boards
import market

URL = "https://jobs.example.org/museum/42"
OFFER = dict(title="Visit coordinator", location="North Quay", url=URL,
             blacklisted=False, source="other", note="private-note")
RECEIPT = dict(version="careerops.scan.receipt@1", added_urls=[URL], scanned=3,
               filtered=5, duplicates=2, added=1, skipped=0, failed_boards=[dict(reason="private-note")],
               unverified_zero=["private-note"], partial=[], errors=[])


class ExportTests(unittest.TestCase):
    def test_import_only_headings_and_link_then_count_one_unverified_group(self):
        scan = dict(offers=[OFFER, dict(OFFER, blacklisted=True, url=URL + "x")],
                    datasetStatus={"a": "ok", "b": "stale"}, cappedBoards=3, capHit=True,
                    unreachableBoards=4, stoppedByOutage=True, parkedSources=["private-note"])
        a, counts = boards.import_board("career-ops", scan, "external")
        b, extra = boards.import_board("career-ops", RECEIPT, "watch", a)
        self.assertEqual((counts["nonpublic"], counts["imported"], extra["duplicates"]), (1, 1, 1))
        report = market.audit(b)
        self.assertEqual(report["completion"], {"partial": 2})
        self.assertEqual(report["counts"]["unique"], 1)
        self.assertEqual(report["counts"]["confirmed"], 0)
        self.assertIsNone(report["groups"][0]["candidate"])
        left, right = report["queries"]
        self.assertEqual(left["scan"]["unhealthy_sources"], 1)
        self.assertEqual(left["scan"]["unreachableBoards"], 4)
        self.assertTrue(left["scan"]["stoppedByOutage"])
        self.assertEqual(right["scan"]["upstream_duplicates"], 2)
        self.assertEqual(right["scan"]["failed_boards"], 1)
        self.assertEqual(right["scan"]["unverified_zero"], 1)
        self.assertNotIn("private-note", json.dumps([a, b, counts, extra, report]))
        self.assertNotIn("title", b["queries"][1]["hits"][0])

    def test_no_resurrected_blacklist_or_silent_complete(self):
        rows = [OFFER, dict(OFFER, blacklisted=True, url=URL + "?utm_source=mirror"),
                dict(url=URL + "2", title="No visibility flag"), dict(OFFER, url=URL + "/apply")]
        trace, stats = boards.import_board("career-ops", dict(offers=rows), "x")
        self.assertEqual((stats["imported"], stats["skipped"]), (0, 4))
        self.assertEqual(market.audit(trace)["counts"]["zero"], 0)
        with self.assertRaises(ValueError):
            boards.import_board("career-ops", RECEIPT, "r", coverage="complete")

    def test_refuse_ambiguous_malformed_or_unsupported_exports(self):
        for raw in [dict(RECEIPT, version="future"), dict(RECEIPT, offers=[]),
                    dict(RECEIPT, added=3), dict(RECEIPT, errors="private-note"),
                    dict(offers=[], stoppedEarly=True), dict(offers=[], postingsKept=4),
                    dict(offers=[], datasetStatus="private-note"), {}, []]:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                boards.import_board("career-ops", raw, "x")
        trace, _ = boards.import_board("career-ops", RECEIPT, "x")
        trace["queries"][0]["scan"]["errors"] = "private-note"
        with self.assertRaises(ValueError):
            market.audit(trace)

    def test_cli_exports_fictional_job_for_review(self):
        out = subprocess.check_output([sys.executable, boards.__file__, "career-ops",
                                       ROOT / "examples/scan.json", "--id", "sample"],
                                      stderr=subprocess.PIPE)
        trace = json.loads(out)
        self.assertEqual(market.audit(trace)["counts"]["confirmed"], 0)
        self.assertEqual(trace["queries"][0]["hits"][0]["url"], URL)

    def test_suppressed_link_never_returns_through_a_second_import(self):
        full = dict(offers=[dict(OFFER, blacklisted=True)])
        for first, later in [(full, RECEIPT), (RECEIPT, full)]:
            trace, _ = boards.import_board("career-ops", first, "first")
            frozen = json.dumps(trace)
            derived, _ = boards.import_board("career-ops", later, "more", trace)
            self.assertEqual(frozen, json.dumps(trace))
            self.assertNotIn(URL, json.dumps(derived))
            self.assertEqual(market.sweep(derived)["pending"], 0)
            again, _ = boards.import_board("ashby", {"jobs": [
                dict(title="Listed", jobUrl=URL + "?utm_source=again")]}, "a", derived)
            self.assertEqual(market.sweep(again)["pending"], 0)

    def test_known_other_region_cannot_displace_requested_area(self):
        from datetime import date
        import reach
        spec = json.loads((ROOT / "examples/reach.json").read_text())
        spec["paths"][0]["areas"] = ["Brookmere"]
        session = json.loads((ROOT / "examples/interview.json").read_text())
        jobs = [dict(title="School visits host", location=area, jobUrl=URL + str(i))
                for i, area in enumerate(["North Quay", "Brookmere"])]
        trace, _ = boards.import_board("ashby", dict(jobs=jobs), "a")
        report = reach.run(spec, session, date(2026, 4, 20), trace, limit=1)
        self.assertEqual(report["total"], 2)
        top = report["review"][0][0]
        self.assertEqual((top["url"], top["area_check"]), (URL + "1", "listed"))
