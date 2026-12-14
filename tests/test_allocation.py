"""Cross-check both time-limited plans against exhaustive enumeration."""
from copy import deepcopy
from itertools import combinations
from pathlib import Path
from random import Random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/job-search/scripts"))
from decide import allocate


def enumerate_plans(tasks, minutes, slots):
    plans = []
    for n in range(min(len(tasks), slots) + 1):
        for keys in combinations(sorted(tasks), n):
            cost = sum(tasks[key]["minutes"] for key in keys)
            if cost <= minutes:
                points = sum(tasks[key]["points"] for key in keys)
                plans.append(dict(keys=list(keys), minutes=cost, points=points, spare=minutes-cost))
    return sorted(plans, key=lambda p: (-p["points"], p["minutes"], p["keys"]))[:2]


class AllocationTests(unittest.TestCase):
    def test_compare_both_plans_over_small_random_pools(self):
        rng = Random(863)
        for i in range(160):
            tasks = {key: dict(minutes=rng.randint(1, 8), points=rng.randint(1, 5))
                     for key in rng.sample("abcdefgh", rng.randrange(9))}
            minutes, slots = rng.randrange(30), rng.randrange(10)
            before = deepcopy(tasks)
            with self.subTest(case=i):
                expected = enumerate_plans(tasks, minutes, slots)
                result = allocate(tasks, minutes, slots)
                self.assertEqual(tasks, before)
                self.assertEqual(result, allocate(dict(reversed(tasks.items())), minutes, slots))
                self.assertEqual(result["chosen"], expected[0])
                if len(expected) == 1:
                    self.assertIsNone(result["alternative"])
                    self.assertIsNone(result["tradeoff"])
                    continue
                a, b = expected
                self.assertEqual(result["alternative"], b)
                self.assertEqual(result["tradeoff"], dict(
                    gain=[key for key in a["keys"] if key not in b["keys"]],
                    give_up=[key for key in b["keys"] if key not in a["keys"]],
                    extra_minutes=a["minutes"]-b["minutes"], extra_points=a["points"]-b["points"]))

    def test_identical_costs_and_points_use_keys_after_saving_time(self):
        tasks = {key: dict(minutes=30, points=4) for key in "cba"}
        tasks["d"] = dict(minutes=50, points=8)
        result = allocate(tasks, 60, 2)
        self.assertEqual(result["chosen"]["keys"], ["d"])
        self.assertEqual(result["alternative"]["keys"], ["a", "b"])
        self.assertEqual(result["tradeoff"]["extra_minutes"], -10)
        del tasks["d"]
        self.assertEqual(allocate(tasks, 60, 2)["alternative"]["keys"], ["a", "c"])

    def test_empty_plan_is_feasible_and_no_task_can_be_repeated(self):
        tasks = {"one": dict(minutes=20, points=1)}
        for minutes, slots in [(20, 0), (0, 1), (19, 2)]:
            self.assertEqual(allocate(tasks, minutes, slots), allocate({}, minutes, slots))
        result = allocate(tasks, 40, 2)
        self.assertEqual(result["chosen"]["keys"], ["one"])
        self.assertEqual(result["alternative"]["keys"], [])

    def test_invalid_budget_slot_and_task_values(self):
        for bad in (True, -1, 0.5, None, "20"):
            for limits in [(bad, 2), (30, bad)]:
                with self.assertRaises(ValueError):
                    allocate({}, *limits)
        for bad in (False, 0, -1, 0.5, None, "20"):
            for field in ("minutes", "points"):
                task = {"minutes": 10, "points": 5, field: bad}
                with self.assertRaises(ValueError):
                    allocate({"one": task}, 20, 1)
