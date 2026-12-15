"""Replay the two fictional libraries in plan.html#practice through the private planner."""

import argparse
from datetime import date
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/job-search/scripts"))
import assessment
import decide

TODAY = date(2026, 4, 20)
JOBS = {
    "a": ("Northbank", "Choose which reminder times to test each week and measure missed bookings.",
          "Chose two reminder times each week and measured missed bookings."),
    "b": ("Cobalt", "Coach new staff weekly on the reminder schedule chosen by head office.",
          "Coached new starters each week on an agreed schedule."),
}


def session(focus):
    trial = focus == "trial"
    goal = "Choose reminder trials" if trial else "Coach new starters"
    route = dict(id="library", jobs=list(JOBS), preference="seek", preference_source="Fictional interview",
                 episodes=[], signals=[], problem="Reduce missed bookings", change="New reminder service",
                 alternative="Run the current service", question="Who decides the timing?",
                 experiment="Review two missed bookings", reconsider="The head office takes over.")
    data = dict(search=dict(evidence=[], jobs=[], tracked=[]), plan=dict(routes=[route]),
                assessments=[], actions=[], minutes=30, slots=1)
    for key, (company, task, past) in JOBS.items():
        employer = dict(company=company, role="Service Lead", url="https://jobs.example.org/" + key, key=key)
        claim = dict(id=key, claim=past, source="Fictional work record", status="verified")
        data["search"]["evidence"].append(claim)
        route["episodes"].append(dict(id=key, evidence=[key]))
        data["search"]["jobs"].append(dict(
            **employer, checked=TODAY.isoformat(), open=True, gates={"access": "pass"},
            requirements=[dict(need=task, evidence=[key], must=True)]))
        employer["requirements"] = [dict(id="C1", kind="core", need=task, basis="Weekly duties")]
        # Both jobs have good evidence. Only a related duty can establish regular practice.
        duties = []
        if trial or key == "b":
            duties.append(dict(id="C1", responsibility="decide" if key == "a" else "deliver",
                               frequency="regular", basis=task))
        development = dict(practice=goal, responsibility="decide" if trial else "deliver",
                           importance="preference", duties=duties,
                           question="Who chose last week's trial?" if trial else "Who trains new staff?",
                           tradeoff="Less coaching time" if key == "a" else "Less say over trial design")
        data["assessments"].append(dict(
            employer=employer, sha256=assessment.freeze(employer), goal="Improve booking reminders",
            history="new", relevance="target", gates={"listing": "pass"}, evidence=[claim],
            matches=[dict(id="C1", match="direct", evidence=[key], why=past)], development=development))
        data["actions"].append(dict(key=key, minutes=30, points=4, reason=task))
    return data


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--inputs", choices=("trial", "coach"), help="Print one fictional planner input")
    args = cli.parse_args()
    if args.inputs:
        print(json.dumps(session(args.inputs), indent=2))
    else:
        for focus in ("trial", "coach"):
            data = session(focus)
            result = decide.decide(data, TODAY)
            print(data["assessments"][0]["development"]["practice"])
            for key, task in result["tasks"].items():
                print(f"  {JOBS[key][0]} · {task['development']['status']} · {task['priority']}")
            print("  Prepare", JOBS[result["preparation_order"][0]][0])
