#!/usr/bin/env python3
"""Paired retrieval audit at equal query counts and a common rank cutoff."""

import argparse
import json
from pathlib import Path

import market
from rescan import conflicts, identity
from shortlist import check, unique_fields


def capture(trace, depth):
    data = market.audit(trace)
    check(data["queries"] and not data["unfinished"], "Require complete, nonempty runs")
    blocked = set(trace.get("suppressed", []))
    urls = set()
    count = 0
    for group in data["groups"]:
        # Only the link actually returned at this rank can earn credit. Employer
        # verification, aliases added later and history cannot supply a missing hit.
        for path in group["paths"]:
            if path["rank"] <= depth:
                key = identity(path["url"])
                check(market.fingerprint(key) not in blocked, "Respect suppressed listings")
                urls.add(key)
                count += 1
    return urls, dict(queries=len(data["queries"]), results=count, distinct_links=len(urls))


def compare(before, after, labels, depth):
    check(type(depth) is int and depth > 0, "Use a positive depth")
    left, a = capture(before, depth)
    right, b = capture(after, depth)
    check(a["queries"] == b["queries"], "Match query counts first")
    result = dict(depth=depth, before=a, after=b)
    for label in market.LABELS:
        result[label] = dict(reference=0, before=0, after=0, gained=[], lost=[], both=[], neither=[])
    seen = set()
    validated = market.evaluate([], labels)["roles"]
    for role, checked in zip(labels["roles"], validated):
        _, urls = market.links(role, "reference")
        keys = {identity(u) for u in urls}
        check(not conflicts(keys) and seen.isdisjoint(keys), "Reconcile conflicting reference identities")
        seen.update(keys)
        old, new = bool(keys & left), bool(keys & right)
        row = result[checked["label"]]
        row["reference"] += 1
        row["before"] += int(old)
        row["after"] += int(new)
        field = ("both" if new else "lost") if old else ("gained" if new else "neither")
        row[field].append(checked["id"])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("before", "after", "labels"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--depth", type=int, required=True)
    args = parser.parse_args()

    def read(p):
        return json.loads(p.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_fields)

    try:
        result = compare(read(args.before), read(args.after), read(args.labels), args.depth)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ValueError, OSError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
