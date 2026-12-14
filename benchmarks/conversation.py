"""Replay a fictional answer, a refusal and a correction without writing files."""

from copy import deepcopy
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/job-search/scripts"))
import interview


def sample():
    return json.loads((ROOT / "examples/interview.json").read_text(encoding="utf-8"))


def observation(state, route, dim, value, note):
    sid = "turn-" + str(len(state["sources"]))
    state["sources"].append(dict(id=sid, kind=interview.EVIDENCE[dim], note=note, dated=state["as_of"]))
    target = next(r for r in state["routes"] if r["id"] == route)
    target[dim] = dict(state=value, ref=sid)


def replay():
    state = sample()
    yield "Before", deepcopy(state)
    observation(state, "visits", "can", "demonstrated", "I could pick a new time myself.")
    state["history"].append(dict(id="responsibility", outcome="answered"))
    yield "After the example", deepcopy(state)
    observation(state, "visits", "want", "no", "I no longer want to spend mornings on calls.")
    observation(state, "records", "want", "yes", "I want to work with records.")
    state["history"].append(dict(id="daily-work", outcome="answered"))
    yield "After the choice", deepcopy(state)
    observation(state, "visits", "can", "gap", "Correction. I only relayed my supervisor's choice.")
    state["mode"] = "finish"
    yield "After the correction", deepcopy(state)


if __name__ == "__main__":
    for label, snapshot in replay():
        answer = interview.plan(snapshot)
        print(label)
        print("  " + (answer["question"] or {}).get("prompt", "Stop asking."))
        for r in answer["brief"]["routes"]:
            print("  ", r["id"], r["can"], r["want"], answer["next_steps"][r["id"]])
