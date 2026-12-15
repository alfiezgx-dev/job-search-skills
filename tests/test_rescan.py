"""Private ledger, immutable discovery and live listing checks are separate inputs."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "skills" / "job-search" / "scripts"))
import rescan

A, B = ("https://jobs.example.org/bread?ref=" + n for n in ("1", "2"))
BOARD = "https://board.example.org/rolls"
NOW = "2026-06-09"


def trace(*hits):
    return dict(queries=[dict(id="q", query="bread jobs", lens="work", hits=list(hits))])


def hit(url, **extra):
    return dict(url=url, employer_url=url, title="Bread baker", **extra)


def records(*history, **extra):
    return dict(dict(as_of=NOW, since="2026-06-07", history_checked=True,
                     history=list(history), checks=[dict(url=A, checked=NOW, state="open")]), **extra)


def run(data, *hits):
    return rescan.reconcile(trace(*(hits or (hit(A),))), data)["rows"]


class RescanTests(unittest.TestCase):
    def test_requisition_scope(self):
        # Exercise the provider parser on fictional URLs.
        with patch.object(rescan, 'SMART_HOST', "ats.example.org"):
            first = "https://ats.example.org/Bakery/123"
            alt = first + "-early-shift?trid=abc"
            self.assertEqual(rescan.identity(alt), first)
            for change in ["/Other/123", "/Bakery/124", "/Bakery/123?ref=9", "/Bakery/123#/second"]:
                self.assertNotEqual(rescan.identity("https://ats.example.org" + change), first)
            self.assertNotEqual(rescan.identity("https://other.example.org/Bakery/123-a?trid=1"),
                                "https://other.example.org/Bakery/123")
            r = run(records(dict(url=first, status="submitted", proof="receipt"),
                            checks=[dict(url=alt, checked=NOW, state="open")]),
                    hit(first), hit(alt))
            self.assertEqual(len(r), 1)
            self.assertEqual(r[0]["history"], "tracked")
            self.assertEqual(r[0]["url"], alt)

    def test_same_title_distinct_links_even_after_rejection(self):
        data = records(dict(url=A, status="rejected", proof="portal"))
        data["checks"].append(dict(url=B, state="open", checked=NOW, posted=NOW))
        old, new = run(data, hit(A), hit(B))
        self.assertEqual(old["action"], "tracked")
        self.assertEqual((new["action"], new["recency"]), ("assess", "new-posting"))
        self.assertEqual(new["history"], "new")

    def test_new_to_search_does_not_assume_new_posting(self):
        self.assertEqual(run(records())[0]["recency"], "new-discovery")
        r = run(records(dict(url=A, status="seen")))[0]
        self.assertEqual((r["recency"], r["action"]), ("rediscovered", "assess"))
        self.assertEqual(run(records(history_checked=False))[0]["history"], "unknown")
        self.assertEqual(run(records(history_checked=False))[0]["action"], "verify")

    def test_no_history_or_role_inference_from_title(self):
        with self.assertRaises(ValueError):
            run(records(dict(title="Bread baker", status="submitted")))
        self.assertEqual(run(records(checks=[]), dict(url=A, title="Bread baker"))[0]["action"], "verify")
        with self.assertRaises(ValueError):
            run(records(), dict(url=A, title="Bread baker"))

    def test_prior_alias_and_unconfirmed_attempts(self):
        for status in ["hold", "login", "uncertain", "submitted", "rejected"]:
            r = run(records(dict(url=BOARD, aliases=[A], status=status)))[0]
            self.assertEqual((r["history"], r["action"]), ("unknown", "verify"))
        r = run(records(dict(url=BOARD, status="submitted", proof="receipt")), hit(A, aliases=[BOARD]))[0]
        self.assertEqual(r["history"], "tracked")

    def test_ambiguous_history_cannot_join_distinct_frozen_records(self):
        data = records(dict(url=A, aliases=[B], status="submitted", proof="candidate"))
        data["checks"].append(dict(url=B, checked=NOW, state="open"))
        rows = run(data, hit(A), hit(B))
        self.assertEqual(len(rows), 2)
        self.assertTrue(all(r["action"] == "verify" for r in rows))

    def test_conflicting_alias_keeps_closed_open_pair_out(self):
        r = run(records(), hit(A, aliases=[BOARD]), hit(B, aliases=[BOARD]))[0]
        self.assertEqual(r["action"], "verify")
        with patch.object(rescan, "SMART_HOST", "ats.example.org"):
            a, b = ("https://ats.example.org/Co/" + s for s in ("100", "200"))
            r = run(records(checks=[dict(url=a, checked=NOW, state="open")]), hit(a, aliases=[b]))[0]
            self.assertEqual(r["action"], "verify")
            r = run(records(dict(url=b, aliases=[a], status="submitted", proof="receipt"),
                            checks=[dict(url=a, checked=NOW, state="open")]), hit(a))[0]
            self.assertEqual(r["action"], "verify")

            # A shared mirror must not bridge conflicting records on opposite sides.
            r = run(records(dict(url=b, aliases=[BOARD], status="submitted", proof="receipt"),
                            checks=[dict(url=a, checked=NOW, state="open")]), hit(a, aliases=[BOARD]))[0]
            self.assertEqual(r["action"], "verify")

    def test_stale_future_and_same_day_conflict(self):
        stale = dict(url=A, checked="2026-06-08", state="open")
        closed = dict(url=A, checked=NOW, state="closed")
        opened = dict(url=A, checked=NOW, state="open")
        for checks in [[], [stale], [opened, closed], [dict(opened, state="unknown")]]:
            r = run(records(checks=checks))[0]
            self.assertEqual((r["action"], r["gates"]["listing"]), ("verify", "unknown"))
        self.assertEqual(run(records(checks=[stale, closed]))[0]["gates"]["listing"], "fail")
        for bad in [dict(opened, checked="2026-06-10"), dict(opened, posted="2026-06-10")]:
            with self.assertRaises(ValueError):
                run(records(checks=[bad]))

    def test_explicit_trace_decisions_still_bind(self):
        for value, action in [("tracked", "tracked"), ("skip", "skip"), ("verify", "verify")]:
            r = run(records(), hit(A, disposition=value))[0]
            self.assertEqual(r["action"], action)

    def test_privacy_and_suppression(self):
        with self.assertRaises(ValueError):
            run(records(dict(url=BOARD + "?token=secret", status="seen")))
        data = trace(hit(A))
        data["suppressed"] = [rescan.market.fingerprint(BOARD)]
        with self.assertRaises(ValueError):
            rescan.reconcile(data, records(dict(url=A, aliases=[BOARD], status="seen")))

    def test_cli_matches_function_and_preserves_inputs(self):
        data = trace(hit(A))
        saved = deepcopy(data)
        expected = rescan.reconcile(data, records())
        self.assertEqual(data, saved)
        with tempfile.TemporaryDirectory() as folder:
            files = [Path(folder) / x for x in ("trace.json", "checks.json")]
            for filename, item in zip(files, [data, records()]):
                filename.write_text(json.dumps(item), encoding="utf-8")
            out = subprocess.run([sys.executable, "-B", rescan.__file__, *files], check=True,
                                 capture_output=True, text=True)
            self.assertEqual(json.loads(out.stdout), expected)
