#!/usr/bin/env python3
"""Find fragile assessment decisions and shared checks, locally and without edits."""

import argparse
from collections import defaultdict
import json
from pathlib import Path

import assessment
from rescan import identity
from shortlist import array, check, key_for, record, text, unique_fields


def pending(data, result):
    """Name unresolved checks. No favourable answer is simulated."""
    checks = [f"gate:{k}" for k, v in result["gates"].items() if v == "unknown"]
    if "listing" not in result["gates"]:
        checks.append("gate:listing")
    for label in ("missing", "transfer"):
        checks.extend("hard:" + rid for rid in result["hard"][label])
    for field in ("history", "relevance"):
        if data[field] == "unknown":
            checks.append(field)
    goal = result.get("development", {})
    if goal.get("importance") == "required" and goal.get("status") == "unknown":
        checks.append("practice")
    core, other = result["work"]["core"], result["work"]["important"]
    kinds = {r["id"]: r["kind"] for r in data["employer"]["requirements"]}
    if (core["missing"] or "secondary" in data) and not assessment.secondary_case(data, kinds, core):
        checks.append("core-case")
    if not core["direct"] and other["missing"] and not (other["direct"] or other["transfer"]):
        checks.append("unsupported-important")
    return sorted(checks)


def reversals(data, result):
    """Challenge a single interpretation at a time, retaining every original constraint."""
    changes = []

    def test(scenario, ids, **patch):
        revised = assessment.assess(dict(data, **patch))
        if (revised["action"], revised["priority"]) != (result["action"], result["priority"]):
            changes.append(dict(scenario=scenario, ids=ids,
                                action=revised["action"], priority=revised["priority"]))

    # One statement under several IDs is still one claim. Any link in a bundle
    # may be essential. Challenge directness, never invent new supporting facts.
    claims = {e["id"].strip(): " ".join(e["claim"].casefold().split()) for e in data["evidence"]}
    direct = set(result["work"]["core"]["direct"])
    dependencies = defaultdict(set)
    for m in data["matches"]:
        if m["id"].strip() in direct:
            for ref in m["evidence"]:
                dependencies[claims[ref.strip()]].add(ref.strip())
    for refs in dependencies.values():
        matches = [dict(m, match="transfer")
                   if m["id"].strip() in direct and any(e.strip() in refs for e in m["evidence"])
                   else m for m in data["matches"]]
        test("core-analogy", sorted(refs), matches=matches)

    # Check literal thresholds independently from the work. No change to a
    # conflict, unknown, or any other prerequisite is permitted.
    for rid in result["hard"]["direct"]:
        test("qualification-unconfirmed", [rid],
             matches=[dict(m, match="transfer") if m["id"].strip() == rid else m
                      for m in data["matches"]])
    goal = data.get("development")
    if goal:
        for rid, state in result["development"]["duties"].items():
            if state == "aligned":
                duties = [dict(d, responsibility="unknown") if d["id"].strip() == rid else d
                          for d in goal["duties"]]
                test("authority-unclear", [rid], development=dict(goal, duties=duties))
    return changes


def scope_review(notes, core):
    """Read employer-defining outcomes independently of the type of work desired."""
    scope = {}
    for row in array(notes.get("defining", []), "defining"):
        record(row, "defining duty", "id scope basis")
        rid = text(row.get("id"), "defining.id")
        check(rid not in scope and any(rid in ids for ids in core.values()),
              "Use a distinct core duty for each scope comparison")
        check(row.get("scope") in ("comparable", "wider", "different", "unknown"),
              "Check scope against both sources")
        text(row.get("basis"), "defining.basis")
        scope[rid] = row["scope"]
    return dict(scope=scope or None,
                indirect=[i for i in scope if i not in core["direct"]],
                unresolved=[i for i in scope if scope[i] != "comparable"])


def analyse(items, review=None):
    notes = {}
    for note in array([] if review is None else review, "review"):
        record(note, "review item", "key sha256 defining checks")
        key = key_for(note.get("key"), "review.key")
        check(key not in notes, "Repeated review key")
        notes[key] = note

    rows, urls, facts = {}, set(), {}
    for data in array(items, "assessments"):
        base = assessment.assess(data)
        key = base["key"]
        url = identity(data["employer"]["url"])
        check(key not in rows and url not in urls, "Reconcile duplicate jobs before comparison")
        urls.add(url)
        note = notes.pop(key, None)
        if note is not None:
            check(note.get("sha256") == base["sha256"], "Refresh review for the frozen criteria")
        else:
            note = {}
        core = base["work"]["core"]
        defining = scope_review(note, core)
        aligned = [i for i, v in base.get("development", {}).get("duties", {}).items()
                   if v == "aligned"]
        direct = core["direct"] + base["work"]["important"]["direct"]
        unresolved = pending(data, base)
        changes = reversals(data, base) if base["action"] == "review" else []
        flags = []
        if base["priority"] == "primary":
            if defining["indirect"]:
                flags.append("defining-duty-indirect")
            if defining["unresolved"]:
                flags.append("scope-needs-review")
            if aligned and not set(aligned).intersection(direct):
                flags.append("practice-without-direct-proof")
            if any(c["scenario"] == "core-analogy" for c in changes):
                flags.append("single-claim-dependent")
            if any(c["scenario"] == "authority-unclear" for c in changes):
                flags.append("one-authority-reading")
        rows[key] = dict(action=base["action"], priority=base["priority"], sha256=base["sha256"],
                         history=data["history"], gates=base["gates"], eligibility=base["eligibility"],
                         core=core, defining=defining, aligned=aligned, flags=flags,
                         unresolved=unresolved, hypothetical_changes=changes)

        mapped = {}
        for q in array(note.get("checks", []), "checks"):
            record(q, "check", "check fact ask")
            cid = text(q.get("check"), "check")
            check(base["action"] == "verify" and cid in unresolved and cid not in mapped
                  and cid.startswith(("hard:", "gate:")), "Map an unresolved gate or qualification once")
            fact = key_for(q.get("fact"), "fact")
            ask = text(q.get("ask"), "ask")
            target = facts.setdefault(fact, dict(fact=fact, ask=ask, sole_check=[], other_checks=[]))
            check(target["ask"] == ask, "Same fact needs the same question")
            mapped[cid] = fact
        for fact in sorted(set(mapped.values())):
            alone = all(mapped.get(cid) == fact for cid in unresolved)
            facts[fact]["sole_check" if alone else "other_checks"].append(key)

    check(not notes, "Unknown job in review")
    assessment.check_development_batch(items)
    ordered = sorted(facts.values(), key=lambda q: (-len(q["sole_check"]), -len(q["other_checks"]), q["fact"]))
    return dict(rows=rows, questions=ordered)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assessments", type=Path)
    parser.add_argument("--review", type=Path)
    args = parser.parse_args()

    def read(path):
        return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_fields)

    try:
        notes = array(read(args.review), "review") if args.review else []
        result = analyse(read(args.assessments), notes)
    except (ValueError, OSError, RecursionError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
