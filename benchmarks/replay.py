"""Time equal decisions on generated data. The reference reruns the original v1 scorer."""
import argparse
from datetime import date
from itertools import combinations
import json
from pathlib import Path
import platform
import random
from statistics import median
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/job-search/scripts"))
import leverage
import shortlist

TODAY = date(2026, 4, 20)


def fixture(n, q, seed=37):
    """Sparse jobs vary in prerequisites, overlaps, stale checks and exclusions."""
    rand = random.Random(seed)
    claims = [dict(id="E" + str(i), claim="Example " + str(i), source="Fictional note",
                   status="verified" if i < 6 else "unverified") for i in range(6 + q)]
    questions = [dict(id=f"Q{i:02}", claim=claims[i + 6]["id"], ask=f"Can you support example {i+6}?")
                 for i in range(q)]
    jobs, tracked = [], []
    for j in range(n):
        def requirement(ids, must=True):
            return dict(need="Check " + " or ".join(ids), evidence=ids, weight=2 if must else 1, must=must)
        key = f"synthetic:{j}"
        requirements = [requirement([rand.choice(claims[:6])["id"]])]
        for item in rand.sample(questions, rand.choices([0, 1, 2, 3], [3, 5, 3, 1])[0]):
            requirements.append(requirement([item["claim"]], rand.random() < 0.9))
        if j % 4 == 0:
            requirements.append(requirement(["E0", rand.choice(questions)["claim"]], False))
        if j % 17 == 0:
            tracked.append(key)
        jobs.append(dict(key=key, company="Synthetic", role="Role " + str(j),
                         url=f"https://jobs.example.org/synthetic/{j}", open=j % 23 != 0,
                         excluded=j % 13 == 0, checked="2026-03-01" if j % 29 == 0 else "2026-04-20",
                         gates={"site": "unknown" if j % 11 == 0 else "pass"}, requirements=requirements))
    return dict(jobs=jobs, evidence=claims, tracked=tracked), dict(questions=questions)


def full_rescan(search, plan):
    """One full evaluate() per hypothetical on the same unique-role fixture."""
    def eligible(changes=(), status="verified"):
        bank = [dict(item, status=status) if item["id"] in changes else item for item in search["evidence"]]
        return {r["key"] for r in shortlist.evaluate(dict(search, evidence=bank), TODAY)["rows"]
                if r["verdict"] == "shortlist"}
    base = eligible()
    gains = {}
    for count in (1, 2):
        for subset in combinations(plan["questions"], count):
            trial = eligible({q["claim"] for q in subset})
            gains[tuple(q["id"] for q in subset)] = trial - base
    losses = {}
    for claim in search["evidence"]:
        if claim["status"] == "verified":
            lost = base - eligible({claim["id"]}, "unverified")
            if lost:
                losses[claim["id"]] = lost
    return base, gains, losses


def incremental(search, plan):
    result = leverage.analyse(search, plan, TODAY)
    s = result["hypothetical"]
    gains = {(row["id"],): set(row["new_jobs"]) for row in s["questions"]}
    gains.update({tuple(p["ids"]): set(p["new_jobs"]) for p in s["pairs"]})
    losses = {w["claim"]: set(w["lost_jobs"]) for w in s["withdrawals"]}
    return set(result["baseline"]), gains, losses


def run(n, q, repeats, seed=37):
    data = fixture(n, q, seed)
    durations = {"full": [], "incremental": []}
    runs = [("full", full_rescan), ("incremental", incremental)]
    for i in range(repeats):
        results = {}
        for label, fn in runs[::1 if i % 2 == 0 else -1]:
            start = perf_counter()
            results[label] = fn(*data)
            durations[label].append(perf_counter() - start)
        if results["full"] != results["incremental"]:
            raise RuntimeError("Decision sets differ. Do not compare timings.")
    full, fast = (median(durations[k]) for k in ("full", "incremental"))
    return dict(python=platform.python_version(), jobs=n, questions=q, seed=seed, repeats=repeats,
                scenarios=1 + q + q*(q-1)//2 + 6, equal=True,
                median_full_ms=round(full*1000, 2), median_incremental_ms=round(fast*1000, 2),
                speedup=round(full / fast, 1))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=400)
    parser.add_argument("--questions", type=int, default=16)
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--seed", type=int, default=37)
    a = parser.parse_args()
    if not (a.jobs > 0 and a.repeats > 0 and 3 <= a.questions <= 32):
        parser.error("Use positive jobs and repeats and between 3 and 32 questions")
    print(json.dumps(run(a.jobs, a.questions, a.repeats, a.seed), indent=2))
