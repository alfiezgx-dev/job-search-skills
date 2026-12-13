#!/usr/bin/env python3
"""Identify the next review step. No document text, uploads or submission actions."""

import argparse
from datetime import date
import json
from pathlib import Path

import proof
import shortlist


def assess(search, draft, index, today):
    """Use verified claim coverage in the CV separately from notes and answers."""
    shortlist.check(isinstance(draft, dict), "Expected an application packet")
    key = shortlist.key_for(draft.get("key"), "packet key")
    rows = shortlist.evaluate(search, today)["rows"]
    row = next((r for r in rows if r["key"] == key), None)

    def report(step, **details):
        return dict(key=key, step=step, practice=draft.get("fictional") is True, **details)

    if not row:
        return report("reconcile-listing")
    if row["verdict"] in ("tracked", "skip", "verify"):
        return report({"tracked": "check-history", "skip": "redirect",
                       "verify": "verify-requirements"}[row["verdict"]])
    if not isinstance(index, dict) or index.get("key") != key:
        return report("check-destination")
    if any(draft.get(k) != row[k] for k in ("company", "role")) or (
            shortlist.clean_url(draft.get("url"), "url") != row["url"]):
        return report("check-destination")
    checked = shortlist.day(draft.get("checked"), "packet.checked")
    if not 0 <= (today - checked).days <= 7:
        return report("recheck-date")
    review = proof.compare(search, index, draft)
    if review["review"]:
        return report("audit-changes", fields=sorted(review["changes"]))
    # Verify that this index can be recreated, including the original field hashes.
    mapping = {k: list(v["claims"]) for k, v in index["fields"].items()}
    rebuilt = proof.index(search, draft, mapping, index["version"])
    shortlist.check(proof.digest(index) == proof.digest(rebuilt), "Rebuild the proof index after a manual review")
    proof.preflight(search, index, draft, today)
    cv_claims = {ref for part, refs in mapping.items()
                 if part == "summary" or ".bullet." in part or part.startswith("education.")
                 for ref in refs}
    # Avoid silently choosing a convenient copy among conflicting job descriptions.
    copies = [j for j in search["jobs"] if shortlist.key_for(j["key"], "key") == key
              or shortlist.clean_url(j["url"], "url") == row["url"]]
    if len(copies) != 1:
        return report("reconcile-listing")
    job = copies[0]
    if shortlist.day(job.get("checked"), "job.checked") != checked:
        return report("recheck-date")
    missing = [i for i, req in enumerate(job["requirements"])
               if req.get("must") and not cv_claims.intersection(
                   ref.strip() for ref in req.get("evidence", []))]
    if missing:
        return report("review-cv-evidence", requirement_indices=missing)
    return report("practice-review" if draft.get("fictional") else "personal-review")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("search", "packet", "index"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--rehearse-on", metavar="YYYY-MM-DD",
                        help="past date for an indexed fictional example.org packet only")
    args = parser.parse_args()
    try:
        search, draft, index = (proof.read(p) for p in (args.search, args.packet, args.index))
        today = date.today()
        if args.rehearse_on is not None:
            today = shortlist.day(args.rehearse_on, "--rehearse-on")
            proof.packet.render(draft, rehearsal=today)
        result = assess(search, draft, index, today)
    except (ValueError, KeyError, TypeError, OSError, RecursionError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
