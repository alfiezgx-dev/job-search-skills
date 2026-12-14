"""Check priority order independently of the planner's time and slot states."""
from itertools import combinations, permutations, product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/job-search/scripts"))
from decide import allocate


def best_two(tasks, minutes, slots):
    plans = []
    for size in range(min(slots, len(tasks)) + 1):
        for keys in combinations(sorted(tasks), size):
            cost = sum(tasks[k]["minutes"] for k in keys)
            if cost > minutes:
                continue
            total = sum(tasks[k]["points"] for k in keys)
            backup = sum(tasks[k]["points"] for k in keys if tasks[k].get("priority") == "secondary")
            primary = total - backup
            plans.append((-primary, -backup, cost, keys, total))
    return [dict(keys=list(keys), minutes=cost, points=total, spare=minutes-cost)
            for _, _, cost, keys, total in sorted(plans)[:2]]


class PriorityAllocationTests(unittest.TestCase):
    def test_primary_wins_even_if_the_points_difference_is_negative(self):
        tasks = dict(main=dict(minutes=30, points=1),
                     spare=dict(minutes=5, points=10000, priority="secondary"))
        for order in permutations(tasks.items()):
            result = allocate(dict(order), 30, 2)
            self.assertEqual(result["chosen"]["keys"], ["main"])
            self.assertEqual(result["alternative"]["keys"], ["spare"])
            self.assertEqual(result["tradeoff"], dict(gain=["main"], give_up=["spare"],
                                                      extra_minutes=25, extra_points=-9999))
        self.assertEqual(allocate(tasks, 35, 1)["chosen"]["keys"], ["main"])
        self.assertEqual(allocate(tasks, 35, 2)["chosen"]["keys"], ["main", "spare"])
        self.assertEqual(allocate(tasks, 5, 1)["chosen"]["keys"], ["spare"])

    def test_both_plans_for_all_priority_assignments_and_caps(self):
        pool = dict(d=(1, 1), c=(2, 2), b=(2, 2), a=(3, 2))
        for levels in product(("primary", "secondary"), repeat=len(pool)):
            tasks = {k: dict(minutes=m, points=p, priority=level)
                     for (k, (m, p)), level in zip(pool.items(), levels)}
            for minutes, slots in product(range(9), range(5)):
                with self.subTest(levels=levels, minutes=minutes, slots=slots):
                    expected = best_two(tasks, minutes, slots)
                    result = allocate(tasks, minutes, slots)
                    self.assertEqual(result["chosen"], expected[0])
                    self.assertEqual(result["alternative"], expected[1] if len(expected) > 1 else None)

    def test_reject_unknown_priority(self):
        for bad in (None, False, 1, [], {}, "", "high", "Secondary"):
            with self.subTest(priority=bad), self.assertRaises(ValueError):
                allocate({"job": dict(minutes=5, points=1, priority=bad)}, 10, 1)
