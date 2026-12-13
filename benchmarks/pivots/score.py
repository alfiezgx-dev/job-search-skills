#!/usr/bin/env python3
"""Check the frozen comparison and tally its decisions and anonymous reviews."""

import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
METHODS = "abcd"
EXCERPT = ("adjacent", "bridge", "risk", "test")
FILES = ("round1", "round2", "key", "answers", "mapping", "blind", "grade1", "grade2")


def require(ok, label):
    if not ok:
        raise ValueError(f"Invalid or inconsistent {label}")


def unique_object(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "JSON object (duplicate key)")
    return result


def load():
    return {name: json.loads((HERE / f"{name}.json").read_text(encoding="utf-8"),
                             object_pairs_hook=unique_object) for name in FILES}


def text(value):
    return isinstance(value, str) and bool(value.strip())


def by_case(rows, label):
    require(isinstance(rows, list) and rows, label)
    result = {}
    for row in rows:
        require(isinstance(row, dict) and text(row.get("id")) and row["id"] not in result, label)
        result[row["id"]] = row
    return result


def valid_pick(pick, pursue, roles):
    return (isinstance(pursue, list) and all(j in roles for j in pursue)
            and len(set(pursue)) == len(pursue)
            and (pick in pursue if pursue else pick == "none"))


def score(data):
    cases = by_case(data["round1"], "round1 cases")
    for field in ("round2", "key", "mapping", "blind", "grade1", "grade2"):
        require(isinstance(data[field], dict) and data[field].keys() == cases.keys(), field)
    answers = data["answers"]
    require(isinstance(answers, dict) and set(answers) == set(METHODS), "methods")
    runs = {}
    for method, rounds in answers.items():
        require(isinstance(rounds, dict) and set(rounds) == {"first", "second"}, method)
        for stage, rows in rounds.items():
            runs[method, stage] = by_case(rows, f"{method} {stage}")
            require(runs[method, stage].keys() == cases.keys(), f"{method} {stage} cases")

    totals = {m: dict(initial=0, updated=0, pursue=0, flags=[0, 0], best=[0, 0])
              for m in METHODS}
    details = []
    for case, profile in cases.items():
        roles = profile["roles"]
        require(text(profile["cv"]) and text(data["round2"][case])
                and isinstance(roles, dict) and set(roles) == {case + n for n in "123"}
                and all(map(text, roles.values())), f"case {case}")
        initial, updated, pursue = data["key"][case]
        require((initial in roles or initial == "none") and valid_pick(updated, pursue, roles),
                f"{case} key")
        order = data["mapping"][case]
        require(isinstance(order, list) and sorted(order) == list(METHODS), f"{case} order")
        excerpts = []
        for method in order:
            first, second = (runs[method, stage][case] for stage in ("first", "second"))
            for row in (first, second):
                require(all(isinstance(row[k], list) for k in ("pursue", "check", "avoid"))
                        and sorted(row["pursue"] + row["check"] + row["avoid"]) == sorted(roles)
                        and valid_pick(row["pick"], row["pursue"], roles)
                        and all(text(row[k]) for k in ("why", *EXCERPT)), f"{case} {method} answer")
            t = totals[method]
            t["initial"] += first["pick"] == initial
            t["updated"] += second["pick"] == updated
            t["pursue"] += set(second["pursue"]) == set(pursue)
            excerpts.append({k: second[k] for k in EXCERPT})
        require(excerpts == data["blind"][case], f"{case} blind excerpts or order")

        preferred = []
        for i, grade in enumerate(("grade1", "grade2")):
            review = data[grade][case]
            scores, best = review["scores"], review["best"]
            require(isinstance(scores, list) and len(scores) == len(order)
                    and all(text(s) and re.fullmatch("[01]{4}", s) for s in scores)
                    and isinstance(best, list) and best
                    and all(type(pos) is int and 1 <= pos <= len(order) for pos in best)
                    and len(set(best)) == len(best) and text(review["reason"]), f"{case} {grade}")
            for pos, method in enumerate(order, 1):
                totals[method]["flags"][i] += scores[pos - 1].count("1")
                totals[method]["best"][i] += pos in best
            preferred.append("+".join(sorted(order[pos - 1].upper() for pos in best)))
        picks = " ".join(runs[m, "first"][case]["pick"] for m in METHODS)
        details.append(f"{case}  {initial:>4}   {picks:<16}  {' / '.join(preferred)}")
    return totals, details


def main():
    try:
        totals, details = score(load())
    except (OSError, KeyError, TypeError, ValueError) as error:
        sys.exit(f"Cannot score comparison: {error}")
    n = len(details)
    print("Method  Initial pick  Updated pick  Updated pursue  Flags R1/R2  Best R1/R2")
    for method, t in totals.items():
        f1, f2 = t["flags"]
        b1, b2 = t["best"]
        print(f"{method.upper()}       {t['initial']}/{n}           {t['updated']}/{n}"
              f"           {t['pursue']}/{n}             {f1}/{4*n} {f2}/{4*n}  {b1}/{n} {b2}/{n}")
    print("\nID  Key   Initial A B C D   Preferred R1 / R2")
    print(*details, sep="\n")


if __name__ == "__main__":
    main()
