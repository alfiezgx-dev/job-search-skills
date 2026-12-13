"""Audit the archived two-round comparison without model calls."""

from pathlib import Path
import runpy
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "benchmarks" / "pivots" / "score.py"
SCORER = runpy.run_path(str(SCRIPT))


class PivotTests(unittest.TestCase):
    def setUp(self):
        self.data = SCORER["load"]()

    def test_published_results(self):
        totals, rows = SCORER["score"](self.data)
        self.assertEqual(len(rows), 8)
        self.assertEqual(set(self.data["key"]), set("DEFGHJKM"))
        self.assertEqual(self.data["key"]["F"][0], "F2")
        for method, flags, best in [
            ("a", [31, 32], 7), ("b", [30, 30], 0),
            ("c", [27, 30], 0), ("d", [30, 30], 1),
        ]:
            self.assertEqual(totals[method], dict(initial=7, updated=8, pursue=8,
                                                  flags=flags, best=[best, best]))
            first = {row["id"]: row for row in self.data["answers"][method]["first"]}
            self.assertEqual(first["F"]["pick"], "F1")
            self.assertIn("F2", first["F"]["pursue"])
        for review in ("grade1", "grade2"):
            pos, = self.data[review]["E"]["best"]
            self.assertEqual(self.data["mapping"]["E"][pos - 1], "d")

    def test_corrupt_inputs(self):
        for description, mutate in [
            ("missing update", lambda d: d["round2"].pop("F")),
            ("duplicate role", lambda d: d["answers"]["a"]["second"][0]["check"].append("D2")),
            ("changed excerpt", lambda d: d["blind"]["E"][0].update(test="Different exercise")),
            ("wrong order", lambda d: d["mapping"]["F"].reverse()),
            ("repeated method", lambda d: d["mapping"].update(D=list("aaad"))),
            ("bad score", lambda d: d["grade1"]["J"].update(scores=["1102"] * 4)),
            ("bad position", lambda d: d["grade2"]["K"].update(best=[0])),
            ("duplicate vote", lambda d: d["grade2"]["E"].update(best=[3, 3])),
        ]:
            with self.subTest(description):
                data = SCORER["load"]()
                mutate(data)
                with self.assertRaises(ValueError):
                    SCORER["score"](data)

    def test_ties_credit_each_selected_method_once(self):
        self.data["grade1"]["E"]["best"] = [3, 4]
        totals, _ = SCORER["score"](self.data)
        self.assertEqual(totals["a"]["best"], [8, 7])
        self.assertEqual(totals["d"]["best"], [1, 1])
