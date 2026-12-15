"""The batch cannot lose a previous hold or count a second copy of one opening."""
from copy import deepcopy
import json
from pathlib import Path
import sys
from unittest import TestCase
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/job-search/scripts"))
import assessment
import rescan
import review_pool


class BatchTests(TestCase):
    def setUp(self):
        job = json.loads((ROOT / "examples/assessment.json").read_text(encoding="utf-8"))
        job["matches"][3]["match"] = "direct"
        self.job = job
        self.url = job["employer"]["url"]
        today = "2026-05-05"
        self.records = dict(as_of=today, since="2026-05-03", history_checked=True, history=[],
                            checks=[dict(url=self.url, checked=today, state="open")])
        self.trace = dict(queries=[dict(id="a", query="visits", lens="work",
                                        hits=[dict(url=self.url, employer_url=self.url)])])

    def run_one(self, **kw):
        return review_pool.review(self.trace, [self.job], records=self.records, **kw)

    def test_same_criteria_can_lead_to_four_actions(self):
        unchanged = deepcopy(self.job)
        row = self.run_one()["rows"][0]
        self.assertEqual((row["action"], row["recency"]), ("review", "new-discovery"))
        self.records["history"].append(dict(url=self.url, status="login"))
        self.assertEqual(self.run_one()["rows"][0]["action"], "verify")
        self.records["history"][0].update(status="submitted", proof="receipt")
        self.assertEqual(self.run_one()["rows"][0]["action"], "tracked")
        self.records["checks"][0]["state"] = "closed"
        self.assertEqual(self.run_one()["rows"][0]["action"], "skip")
        self.assertEqual(self.job, unchanged)

    def test_screen_only_ignores_history_and_never_clears_holds(self):
        self.job["gates"]["pay"] = "unknown"
        row = self.run_one(diagnostics=[])["rows"][0]
        self.assertEqual(row["action"], "verify")
        self.assertEqual(row["screen"], "verify")
        self.assertEqual(self.run_one(diagnostics=[])["stress"]["rows"][row["key"]]["unresolved"],
                         ["gate:pay"])
        self.job["gates"] = {}
        self.assertEqual(self.run_one()["rows"][0]["action"], "verify")
        self.job["gates"] = {"listing": "pass"}
        self.job["history"] = "unknown"
        self.assertEqual(self.run_one()["rows"][0]["action"], "verify")
        self.job["history"] = "tracked"
        self.assertEqual(self.run_one()["rows"][0]["action"], "tracked")

    def test_scope_separates_stretch_from_defensible(self):
        key = self.job["employer"]["key"]
        basis = dict(key=key, sha256=self.job["sha256"],
                     defining=[dict(id="C2", scope="wider", basis="Three sites rather than one.")])
        self.assertEqual(self.run_one(diagnostics=[basis])["queues"]["stretch"], [key])
        basis["defining"] = [dict(id="C1", scope="comparable", basis="Same booking duty.")]
        self.assertEqual(self.run_one(diagnostics=[basis])["queues"]["supported"], [key])
        self.records["history_checked"] = False
        self.assertEqual(self.run_one(diagnostics=[basis])["queues"]["verify"], [key])

    def test_same_provider_id_rejected_twice(self):
        with patch.object(rescan, "SMART_HOST", "jobs.example.org"):
            jobs = []
            self.trace["queries"][0]["hits"].clear()
            self.records["checks"].clear()
            for suffix in ["a", "b"]:
                obj = deepcopy(self.job)
                url = "https://jobs.example.org/Bakery/123-" + suffix
                obj["employer"].update(key=suffix, url=url)
                obj["sha256"] = assessment.freeze(obj["employer"])
                jobs.append(obj)
                self.trace["queries"][0]["hits"].append(dict(url=url, employer_url=url))
                self.records["checks"].append(dict(url=url, checked=self.records["as_of"], state="open"))
            with self.assertRaisesRegex(ValueError, "same opening"):
                review_pool.review(self.trace, jobs, records=self.records)
