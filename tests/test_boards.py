"""Replay fictional public ATS snapshots through discovery and review, entirely offline."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/job-search/scripts"))
import boards
import market

BOARD = ROOT / "examples/board.json"
BASE = "https://jobs.example.org/"


class BoardTests(unittest.TestCase):
    def test_ashby_preserves_raw_paths_without_confirming_openings(self):
        page = json.loads(BOARD.read_text(encoding="utf-8"))
        original = deepcopy(page)
        trace, stats = boards.import_board("ashby", page, "bakery")
        self.assertEqual(page, original)
        self.assertEqual(stats, dict(rows=4, imported=3, skipped=1, nonpublic=1,
                                     duplicates=1, truncated=0, status="partial"))
        self.assertNotIn("Trial Bakery Assistant", json.dumps(trace))
        report = market.audit(trace)
        self.assertEqual(report["counts"]["raw"], 3)
        self.assertEqual(report["counts"]["unique"], 2)
        self.assertEqual(report["counts"]["confirmed"], 0)
        self.assertEqual(report["counts"]["candidates"], 0)
        self.assertEqual([p["rank"] for p in report["groups"][0]["paths"]], [1, 3])
        self.assertEqual(market.sweep(trace)["pending"], 2)

    def test_greenhouse_totals_and_job_ids(self):
        rows = [dict(title="班次主管", absolute_url=BASE + f"?gh_jid={n}&gh_src=tracking",
                     location=dict(name="Brookmere")) for n in (41, 42)]
        for total, status in [(2, "complete"), (10, "partial")]:
            page = dict(jobs=rows, meta=dict(total=total))
            trace, stats = boards.import_board("greenhouse", page, "p1", coverage="complete")
            self.assertEqual((stats["status"], stats["truncated"]), (status, total - len(rows)))
            self.assertEqual(trace["queries"][0]["hits"], [
                dict(title="班次主管", location="Brookmere", url=BASE + f"?gh_jid={n}", source="ats")
                for n in (41, 42)])
            self.assertEqual(market.audit(trace)["counts"]["unique"], 2)

    def test_lever_pagination_requires_an_explicit_check(self):
        page = [dict(text="Baker", hostedUrl=BASE + "bakery/3",
                     categories=dict(location="North Quay", team="private-team"),
                     applyUrl=BASE + "apply", description="private-notes")]
        for flag, expected in [(None, "partial"), ("partial", "partial"), ("complete", "complete")]:
            trace, stats = boards.import_board("lever", page, "b", coverage=flag)
            self.assertEqual(stats["status"], expected)
            self.assertEqual(trace["queries"][0]["hits"], [
                dict(url=BASE + "bakery/3", title="Baker", location="North Quay", source="ats")])
            self.assertNotIn("private-", json.dumps([trace, stats]))
        page.append(dict(text="Baker", applyUrl=BASE + "bakery/4"))
        _, stats = boards.import_board("lever", page, "b", coverage="complete")
        self.assertEqual((stats["status"], stats["skipped"]), ("partial", 1))

    def test_explicit_next_page_overrides_requested_completion(self):
        for flag in [dict(hasMore=True), dict(has_more=True), dict(nextCursor="private-cursor"),
                     dict(meta={"next_page": 2}), dict(pagination={"hasNextPage": True})]:
            with self.subTest(flag=flag):
                trace, stats = boards.import_board("ashby", dict(jobs=[], **flag), "a",
                                                   coverage="complete")
                self.assertEqual(stats["status"], "partial")
                self.assertEqual(market.audit(trace)["counts"]["zero"], 0)
                self.assertNotIn("private-cursor", json.dumps([trace, stats]))
        page = dict(jobs=[], hasMore=False, nextCursor=None)
        trace, _ = boards.import_board("ashby", page, "a")
        self.assertEqual(market.audit(trace)["counts"]["zero"], 1)

    def test_repeated_pages_respect_aliases_and_prior_decisions(self):
        alias = BASE + "bakery/8"
        trace = dict(queries=[dict(id="q1", lens="work", query="baker jobs", hits=[
            dict(url=BASE + "baker-8", aliases=[alias], disposition="tracked")])])
        original = deepcopy(trace)
        page = dict(jobs=[dict(title="Baker", jobUrl=alias + "?utm_medium=feed")])
        updated, stats = boards.import_board("ashby", page, "q2", trace)
        self.assertEqual(trace, original)
        self.assertEqual(stats["duplicates"], 1)
        self.assertEqual(market.audit(updated)["counts"]["dispositions"], {"tracked": 1})
        self.assertEqual(market.sweep(updated)["pending"], 0)
        with self.assertRaises(ValueError):
            boards.import_board("ashby", page, "Q2", updated)

    def test_visibility_flags_override_otherwise_valid_links(self):
        flags = [dict(isListed=False), dict(public=1), dict(is_private=True),
                 dict(isInternal=True), dict(hidden="false"), dict(unlisted=True),
                 dict(confidential=True), dict(visibility="internal"),
                 dict(status="closed"), dict(state=None), dict(isPublished="true"),
                 dict(isInternalOnly=True), dict(isDraft=True), dict(isArchived=True),
                 dict(isOpen=False), dict(isClosed=True), dict(isActive=False),
                 dict(isDeleted=True), dict(isExpired=True)]
        rows = [dict(title="Sensitive", jobUrl=BASE + str(i), **flag)
                for i, flag in enumerate(flags)]
        rows.append(dict(title="Public", jobUrl=BASE + "open/3", visibility=" PUBLIC "))
        trace, stats = boards.import_board("ashby", dict(jobs=rows), "a", coverage="complete")
        self.assertEqual(stats["nonpublic"], len(flags))
        self.assertEqual((stats["imported"], stats["status"]), (1, "partial"))
        self.assertNotIn("Sensitive", json.dumps([trace, stats]))

    def test_unsafe_routes_and_headings_do_not_reach_output(self):
        urls = ["http://jobs.example.org/1", "https://hidden@jobs.example.org/1",
                "https://jobs.internal/1", "https://jobs.corp/1", BASE, BASE + "one#apply",
                BASE + "one?token=hidden", BASE + "one?auth%253Dhidden",
                BASE + "one?redirect=hidden", BASE + "one/%252E%252E/hidden",
                BASE + "one/%2561pply", BASE + "one/login", BASE + "one/application"]
        rows = [dict(title="Baker", jobUrl=url) for url in urls]
        for value in ["hidden%2540example.org", "hidden&#64;example.org", "hidden\nbaker",
                      "hidden 123 456 7890", "<a>hidden</a>", "password=hidden"]:
            rows.extend([dict(title=value, jobUrl=BASE + "one"),
                         dict(title="Baker", location=value, jobUrl=BASE + "one")])
        rows.extend([None, {}, dict(title=True, jobUrl=BASE + "one")])
        trace, stats = boards.import_board("ashby", dict(jobs=rows), "a")
        self.assertEqual((stats["skipped"], stats["status"]), (len(rows), "partial"))
        self.assertEqual(trace["queries"][0]["hits"], [])
        self.assertNotIn("hidden", json.dumps([trace, stats]))
        self.assertEqual(market.audit(trace)["counts"]["zero"], 0)

    def test_malformed_snapshots_cannot_be_counted_as_empty_boards(self):
        for provider, page in [
            ("other", {}), ("lever", {"jobs": []}), ("lever", [{"postings": []}]),
            ("ashby", {"jobs": [], "error": "private-message"}),
            ("ashby", {"jobs": [], "isPublic": False}), ("ashby", {"jobs": None}),
            ("greenhouse", {"jobs": [], "meta": None}),
            ("greenhouse", {"jobs": [{}], "meta": {"total": 0}}),
            ("greenhouse", {"jobs": [], "meta": {"total": False}}),
        ]:
            with self.subTest(provider=provider, page=page), self.assertRaises(ValueError) as err:
                boards.import_board(provider, page, "p")
            self.assertNotIn("private-message", str(err.exception))

    def test_incomplete_routes_are_visible_separately_from_zero_results(self):
        def route(key, **data):
            return dict(id=key, lens="ashby", query="bakery jobs", **data)

        trace = dict(queries=[route("a"), route("b", status="failed"),
                              route("c", status="partial", hits=[]), route("d", hits=[])])
        report = market.audit(trace)
        self.assertEqual(report["unfinished"], ["a", "b", "c"])
        self.assertEqual(report["completion"], dict(unrun=1, failed=1, partial=1, complete=1))
        self.assertEqual(report["counts"]["zero"], 1)
        coverage = market.sweep(trace)["coverage"]["ashby"]
        for field in ("unrun", "failed", "partial", "empty"):
            self.assertEqual(coverage[field], 1)
        for extra in [dict(status="failed", hits=[]), dict(status="unrun", hits=[]),
                      dict(status="complete"), dict(status="partial"), dict(status="bogus")]:
            with self.assertRaises(ValueError):
                market.audit(dict(queries=[route("a", **extra)]))

    def test_cli_chains_private_files_and_keeps_diagnostics_off_stdout(self):
        def run(*args):
            return subprocess.run([sys.executable, "-B", *args], capture_output=True,
                                  text=True, encoding="utf-8")

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "trace.json"
            args = [boards.__file__, "ashby", BOARD]
            first = run(*args, "--id", "p1")
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertIn("imported=3", first.stderr)
            path.write_text(first.stdout, encoding="utf-8-sig")
            more = run(*args, "--id", "p2", "--trace", path)
            self.assertEqual(more.returncode, 0, more.stderr)
            self.assertIn("duplicates=3", more.stderr)
            path.write_text(more.stdout, encoding="utf-8")
            result = run(market.__file__, "audit", path)
            self.assertEqual(result.returncode, 0, result.stderr)
            counts = json.loads(result.stdout)["counts"]
            self.assertEqual((counts["raw"], counts["unique"]), (6, 2))
            for bad in ['{"jobs":[],"jobs":["private-note"]}', '{"private-note":']:
                path.write_text(bad, encoding="utf-8")
                failed = run(boards.__file__, "ashby", path, "--id", "p3")
                self.assertNotEqual(failed.returncode, 0)
                self.assertEqual(failed.stdout, "")
                self.assertNotIn("private-note", failed.stderr)
                self.assertNotIn("Traceback", failed.stderr)
