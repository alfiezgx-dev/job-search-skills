#!/usr/bin/env python3
"""Join a frozen discovery trace to private assessments, then evaluate held-out roles."""

import argparse
from collections import Counter
import json
from pathlib import Path

import rescan
import stress
from assessment import assess, check_development_batch
from market import LABELS, audit, evaluate, public
from shortlist import array, check, unique_fields


def stricter(data, current):
    """A repeat search cannot clear a constraint from the original assessment."""
    gates = dict(data.get("gates", {}))
    gates.setdefault("listing", "unknown")
    for name, value in current["gates"].items():
        gates[name] = max(value, gates.get(name, "pass"), key=("pass", "unknown", "fail").index)
    history = max(data["history"], current["history"], key=("new", "unknown", "tracked").index)
    return dict(data, history=history, gates=gates)


def queues(results):
    buckets = {k: [] for k in ("supported", "stretch", "scope_unchecked",
                                "secondary", "verify", "tracked", "skip")}
    for key, row in results["rows"].items():
        bucket = row["action"]
        if bucket == "review":
            scope = row["defining"]
            if row["priority"] == "secondary":
                bucket = "secondary"
            elif not scope["scope"]:
                bucket = "scope_unchecked"
            elif scope["indirect"] or scope["unresolved"]:
                bucket = "stretch"
            else:
                bucket = "supported"
        buckets[bucket].append(key)
    return buckets


def review(trace, assessments, labels=None, *, records=None, diagnostics=None):
    report = audit(trace)
    index = {url: g for g in report["groups"] for url in g["urls"]}
    # A previous disposition may contain application history. Compute the screen
    # independently, without using it as a label or as a shortcut to eligibility.
    rows, seen = {}, set()
    applied, assigned, current = [], set(), {}
    if records is not None:
        ledger = rescan.reconcile(trace, records)
        current = {gid: row for row in ledger["rows"] for gid in row["groups"]}
    for data in array(assessments, "assessments"):
        result = assess(data)
        key = result["key"]
        check(key not in seen, "Duplicate assessment key")
        seen.add(key)
        url = public(data["employer"]["url"], "employer.url")
        group = index.get(url)
        check(group is not None, "Assessment absent from discovery. Check the URL or verified aliases")
        gid = group["id"]
        check(gid not in rows, f"{gid} has multiple assessments")
        check(group["candidate"] is not False, f"{gid} was marked as noise")
        if records is not None:
            row = current[gid]
            check(not assigned.intersection(row["groups"]), "Assess the same opening only once")
            assigned.update(row["groups"])
            data = stricter(data, row)
            result = assess(data)
        applied.append(data)
        # Remove only the effect of prior contact, never a constraint or closed listing.
        independent = assess(dict(data, history="new"))
        if result["gates"].get("listing") == "pass":
            check(url in group["employer_urls"], f"{gid} needs a confirmed employer URL")
        rows[gid] = dict(group=gid, key=key, fit=result["fit"], gaps=result["gaps"],
                         eligibility=result["eligibility"], screen=independent["action"],
                         screen_priority=independent["priority"], priority=result["priority"],
                         priority_basis=result["priority_basis"],
                         history=result["history"], action=result["action"])
        if records is not None:
            rows[gid].update(recency=row["recency"], availability=row["availability"],
                             prior_status=row["status"], gates=result["gates"])
        if "development" in result:
            rows[gid]["development"] = result["development"]
    check_development_batch(assessments)
    summary = dict(trace=report["counts"], assessed=len(rows),
                   unassessed_groups=len(report["groups"]) - len(rows),
                   actions=dict(Counter(r["action"] for r in rows.values())),
                   priorities=dict(Counter(r["priority"] for r in rows.values() if r["priority"])),
                   rows=list(rows.values()))
    if records is not None:
        summary["rescan"] = dict(as_of=ledger["as_of"], history_checked=ledger["history_checked"],
                                 actions=ledger["actions"], outstanding_identities=len(ledger["rows"])-len(rows))
    if diagnostics is not None:
        summary["stress"] = stress.analyse(applied, diagnostics)
        summary["queues"] = queues(summary["stress"])
    if labels is not None:
        totals = {k: dict(reference=0, found=0, assessed=0, supported=0, passed_screen=0,
                          review_now=0) for k in LABELS}
        for item in evaluate(report["groups"], labels)["roles"]:
            t = totals[item["label"]]
            t["reference"] += 1
            t["found"] += item["group"] is not None
            row = rows.get(item["group"])
            if row:
                t["assessed"] += 1
                t["supported"] += row["fit"] in ("direct", "transfer")
                t["passed_screen"] += row["screen"] == "review"
                t["review_now"] += row["action"] == "review"
        summary["held_out"] = totals
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    parser.add_argument("assessments", type=Path)
    parser.add_argument("--labels", type=Path)
    parser.add_argument("--records", type=Path, help="Dated employer checks and prior attempts")
    parser.add_argument("--stress", action="store_true", help="Challenge single points of failure")
    parser.add_argument("--review", type=Path, help="Frozen scope notes and shared checks (implies --stress)")
    args = parser.parse_args()

    def read(path):
        return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_fields)

    try:
        records = read(args.records) if args.records else None
        notes = read(args.review) if args.review else []
        if args.records:
            check(isinstance(records, dict), "Supply a records object")
        if args.review:
            array(notes, "review")
        result = review(read(args.trace), read(args.assessments),
                        read(args.labels) if args.labels else None, records=records,
                        diagnostics=notes if args.review or args.stress else None)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except (ValueError, OSError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
