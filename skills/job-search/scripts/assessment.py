#!/usr/bin/env python3
"""Check one fixed job description against a private evidence map, offline."""

import argparse
import hashlib
import json
from pathlib import Path

from market import public as clean_url
from shortlist import array, check, evidence_index, key_for, record, text, unique_fields


KINDS = ("core", "important", "hard", "preference")
MATCHES = ("direct", "transfer", "missing")


def freeze(employer):
    """Fingerprint the employer's criteria before considering candidate claims."""
    record(employer, "employer", "key company role url requirements")
    key_for(employer.get("key"), "employer.key")
    clean_url(employer.get("url"), "employer.url")
    for field in ("company", "role"):
        text(employer.get(field), "employer." + field)
    ids, needs = set(), set()
    rows = array(employer.get("requirements"), "employer.requirements")
    for i, row in enumerate(rows):
        path = f"employer.requirements[{i}]"
        record(row, path, "id kind need basis")
        rid = text(row.get("id"), path + ".id")
        check(rid == row["id"] and rid.casefold() not in ids, f"{path} needs a unique, trimmed id")
        ids.add(rid.casefold())
        check(row.get("kind") in KINDS, f"{path}.kind must be one of {KINDS}")
        need = " ".join(text(row.get("need"), path + ".need").casefold().split())
        check(need not in needs, f"{path} repeats a requirement")
        needs.add(need)
        text(row.get("basis"), path + ".basis")
    check(any(row["kind"] == "core" for row in rows), "Identify at least one core outcome")
    payload = json.dumps(employer, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def match_index(rows, kinds, evidence):
    """Require one explicit, justified assessment per criterion, including gaps."""
    results = {}
    for i, row in enumerate(array(rows, "matches")):
        path = f"matches[{i}]"
        record(row, path, "id match evidence why")
        rid = text(row.get("id"), path + ".id")
        check(rid in kinds and rid not in results, f"{path} has unknown or repeated requirement id")
        label = row.get("match")
        check(label in MATCHES or (label == "conflict" and kinds[rid] == "hard"),
              f"{path} needs direct, transfer, missing or (hard only) conflict")
        text(row.get("why"), path + ".why")
        refs = array(row.get("evidence"), path + ".evidence")
        check(bool(refs) == (label != "missing"), f"{path} needs evidence unless missing")
        seen = set()
        for ref in refs:
            eid = text(ref, path + ".evidence ID")
            check(eid not in seen, f"{path} repeats an evidence ID")
            check(evidence.get(eid) == "verified", f"{path} needs verified, sourced evidence IDs")
            seen.add(eid)
        results[rid] = label
    check(results.keys() == kinds.keys(), "Match every requirement, including missing ones")
    return results


def secondary_case(data, kinds, core):
    """Check a deliberately limited case against the *current* direct work and gaps."""
    if "secondary" not in data:
        return False
    case = data["secondary"]
    record(case, "secondary", "anchor gaps reason revisit")
    anchor = text(case.get("anchor"), "secondary.anchor")
    text(case.get("reason"), "secondary.reason")
    text(case.get("revisit"), "secondary.revisit")
    gaps = [text(i, "secondary gap") for i in array(case.get("gaps"), "secondary.gaps")]
    check(len(gaps) == len(set(gaps)), "Repeated secondary gap")
    check(all(kinds.get(i) == "core" for i in [anchor, *gaps]),
          "Only core work can appear in the secondary case")
    # Revisit the decision if a correction changes its basis. Keep every gap visible.
    return anchor in core["direct"] and set(gaps) == set(core["missing"])


RESPONSIBILITIES = ("decide", "recommend", "deliver")


def development_check(item, kinds):
    """Match the requested work to cited duties without changing evidence of past fit."""
    record(item, "development", "practice responsibility importance duties question tradeoff")
    for field in ("practice", "question", "tradeoff"):
        text(item.get(field), "development." + field)
    want, importance = item.get("responsibility"), item.get("importance")
    check(want in RESPONSIBILITIES, "Choose which responsibility to practise")
    check(importance in ("preference", "required"), "Specify how much the work matters")
    by_duty = {}
    for duty in array(item.get("duties"), "development.duties"):
        record(duty, "development duty", "id responsibility frequency basis")
        rid = text(duty.get("id"), "development duty id")
        check(rid not in by_duty and kinds.get(rid) in ("core", "important"),
              "Cite each relevant work duty once, using its frozen ID")
        text(duty.get("basis"), "development duty basis")
        role, freq = duty.get("responsibility"), duty.get("frequency")
        check(role in RESPONSIBILITIES + ("unknown",), "Invalid duty responsibility")
        check(freq in ("regular", "occasional", "unknown"), "Invalid duty frequency")
        # Never combine authority on one task with frequency on another.
        if freq == "occasional" or role not in (want, "unknown"):
            by_duty[rid] = "limited"
        elif role == "unknown" or freq == "unknown":
            by_duty[rid] = "unknown"
        else:
            by_duty[rid] = "aligned"

    # One regular opportunity is enough. Silence cannot establish a mismatch.
    states = by_duty.values()
    if "aligned" in states:
        status = "aligned"
    elif not by_duty or "unknown" in states:
        status = "unknown"
    else:
        status = "limited"
    return dict(status=status, responsibility=want, importance=importance, duties=by_duty)


def check_development_batch(items):
    """Only compare validated assessments made against the same candidate choice."""
    targets = set()
    for item in items:
        goal = item.get("development")
        targets.add((goal["practice"].strip(), goal["responsibility"], goal["importance"])
                    if goal else None)
    check(len(targets) <= 1, "Use the same development goal for every assessment in the batch")


def assess(data):
    """Keep the original order and denominators independent of candidate and history."""
    record(data, "assessment", "employer sha256 goal relevance history gates evidence matches secondary development")
    employer = data.get("employer")
    fingerprint = freeze(employer)
    check(data.get("sha256") == fingerprint, "Employer criteria differ from the frozen fingerprint")
    goal = text(data.get("goal"), "goal")
    relevance, history = data.get("relevance"), data.get("history")
    check(relevance in ("target", "adjacent", "outside", "unknown"), "Invalid relevance")
    check(history in ("new", "tracked", "unknown"), "Invalid history")
    gates = data.get("gates", {})
    check(isinstance(gates, dict), "gates must be an object")
    for name, value in gates.items():
        check(text(name, "gate") == name, "Use trimmed gate names")
        check(value in ("pass", "fail", "unknown"), "Each gate needs pass, fail or unknown")

    kinds = {row["id"]: row["kind"] for row in employer["requirements"]}
    matches = match_index(data.get("matches"), kinds, evidence_index(data.get("evidence")))
    groups = {kind: {label: [] for label in MATCHES} for kind in KINDS}
    hard = groups["hard"]
    hard["conflict"] = []
    gaps = []
    for rid, kind in kinds.items():
        label = matches[rid]
        groups[kind][label].append(rid)
        if kind in ("core", "important") and label != "direct":
            gaps.append(rid)

    if hard["conflict"]:
        eligibility = "fail"
    elif hard["missing"] or hard["transfer"]:
        eligibility = "unknown"
    else:
        eligibility = "pass" if hard["direct"] else "none"

    core = groups["core"]
    important = groups["important"]
    if not (core["direct"] or core["transfer"]):
        fit = "unsupported"
    elif core["missing"]:
        fit = "incomplete"
    elif core["transfer"]:
        fit = "transfer"
    else:
        fit = "direct"
    # Weak analogies warrant a check when no supporting duty has evidence.
    isolated = (not core["direct"] and bool(important["missing"])
                and not (important["direct"] or important["transfer"]))
    limited = secondary_case(data, kinds, core)
    needs_case = bool(core["missing"]) or "secondary" in data
    practice = development_check(data["development"], kinds) if "development" in data else None
    required = practice and practice["importance"] == "required"
    if (eligibility == "fail" or "fail" in gates.values() or relevance == "outside"
            or (required and practice["status"] == "limited")):
        action = "skip"
    elif history == "tracked":
        action = "tracked"
    elif (eligibility == "unknown" or history == "unknown" or relevance == "unknown"
          or gates.get("listing") != "pass" or "unknown" in gates.values()
          or (required and practice["status"] == "unknown")
          or isolated or (needs_case and not limited)):
        action = "verify"
    else:
        action = "review"

    # Priority is about the value of preparing this application, never eligibility.
    priority = basis = None
    if action == "review":
        if limited:
            priority, basis = "secondary", "accepted-gaps" if core["missing"] else "candidate-choice"
        elif relevance == "adjacent":
            priority, basis = "secondary", "adjacent"
        elif not core["direct"]:
            priority, basis = "secondary", "transfer-only"
        elif practice and practice["status"] != "aligned":
            priority, basis = "secondary", "development-" + practice["status"]
        else:
            priority, basis = "primary", "target"

    return dict(key=key_for(employer["key"], "key"), sha256=fingerprint,
                priority=priority, priority_basis=basis,
                goal=goal, relevance=relevance, history=history,
                work=dict(core=core, important=important), fit=fit, gaps=gaps,
                hard=hard, eligibility=eligibility, preference=groups["preference"],
                gates=gates, action=action, **({"development": practice} if practice else {}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("freeze", "assess"))
    parser.add_argument("file", type=Path, help="employer object for freeze, full assessment for assess")
    args = parser.parse_args()
    try:
        data = json.loads(args.file.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_fields)
        print(freeze(data) if args.mode == "freeze" else json.dumps(assess(data), indent=2, ensure_ascii=False))
    except (ValueError, OSError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
