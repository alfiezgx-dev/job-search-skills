#!/usr/bin/env python3
"""Replay a fictional search from an interview to an assessment, with no network or private files."""
from copy import deepcopy
from datetime import date
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/job-search/scripts"))
import boards
import market
import pay
import reach
from review_pool import review

TODAY = date(2026, 4, 20)


def load(name):
    return json.loads((ROOT / "examples" / (name + ".json")).read_text(encoding="utf-8"))


def replay():
    session, spec = load("interview"), load("reach")
    trace, stats = boards.import_board("career-ops", load("scan"), "supplement")
    # Read a fictional employer description for a role whose title says little.
    first, second = trace["queries"][0]["hits"]
    before = reach.run(spec, session, TODAY, trace, budget=4)
    second["duties"] = "Resolve overlapping bookings for visiting classes."
    after = reach.run(spec, session, TODAY, trace, budget=4)

    no = deepcopy(session)
    no["sources"].append(dict(id="choice", kind="preference", note="Avoid class visits."))
    no["routes"][0]["want"] = dict(state="no", ref="choice")
    revised = reach.run(spec, no, TODAY, trace, budget=4)

    # A separate employer check confirms the first listing for this scenario.
    # The second still needs a full assessment. The preference change was hypothetical.
    first["employer_url"] = first["url"]
    report = pay.assess(load("pay"), TODAY)
    checked = pay.attach(load("assessment"), report)
    row = review(trace, [checked])["rows"][0]
    return dict(areas_and_routes_planned=sum(bool(c["planned"]) for c in before["coverage"]),
                imported=stats["imported"], blocked=stats["nonpublic"], coverage=stats["status"],
                headings=before["total"], with_duties=after["total"], after_refusal=revised["total"],
                confirmed=market.audit(trace)["counts"]["confirmed"],
                pay=[dict(position=r["employer"]["target_position"], gate=r["floor_gate"])
                     for r in report["roles"]],
                first_role=dict(action=row["action"], qualification=row["eligibility"],
                                pay=checked["gates"]["pay"], fit=row["fit"]))


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))
