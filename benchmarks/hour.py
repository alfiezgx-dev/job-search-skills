#!/usr/bin/env python3
"""Generate the public exercise from fixed fictional inputs using the real planner."""
import argparse
from datetime import date
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/job-search/scripts"))
import decide

TODAY = date(2026, 4, 20)
ROLES = [
    ("a", "Northbank", "Service Designer", 50, 5, 40, 46, "Choose reminder timing"),
    ("b", "Elm", "Records Analyst", 30, 3, 34, 37, "Reconcile booking records"),
    ("c", "Cobalt", "Training Coordinator", 25, 3, 39, 42, "Teach the revised procedure"),
]


def fixture(floor=34, owns=True):
    search = dict(jobs=[], evidence=[], tracked=[])
    pay = dict(roles=[], observations=[])
    route = dict(id="service", preference="seek", preference_source="Fictional career discussion",
                 problem="Prevent missed appointments", jobs=[], episodes=[],
                 change="Routine reminders are automated.", alternative="A supervisor set the time.",
                 question="Who selected the reminder time?", experiment="Review five exceptions.",
                 reconsider="Check whether the vendor takes over exceptions.",
                 signals=[dict(kind="use", origin="library", at="2026-03-08",
                               source="Fictional library review", detail="Staff check missed reminders."),
                          dict(kind="budget", origin="college", at="2026-03-18",
                               source="Fictional college minutes", detail="Budget for exception handling.")])
    actions = []
    for key, company, role, minutes, points, low, high, need in ROLES:
        url = "https://jobs.example.org/" + key
        eid = "e" + key
        denied = key == "a" and not owns
        search["evidence"].append(dict(id=eid, claim=need, source="Fictional interview",
                                       status="unverified" if denied else "verified"))
        route["episodes"].append(dict(id=key, evidence=[eid]))
        route["jobs"].append(key)
        search["jobs"].append(dict(key=key, role=role, company=company, url=url, open=True,
                                   checked="2026-04-19", gates={"location": "pass", "access": "pass"},
                                   requirements=[dict(need=need, must=True, evidence=[eid])]))
        info = dict(key=key, company=company, function=role, level="mid", market="Brookmere",
                    currency="GBP", basis="annual_gross_base")
        pay["roles"].append(dict(info, floor=floor * 1000))
        pay["observations"].append(dict(info, low=low*1000, high=high*1000, kind="employer",
                                        source=url, checked="2026-04-19"))
        actions.append(dict(key=key, minutes=minutes, points=points, reason=need))
    hypothesis = dict(route="service", shift="Automation leaves exceptions to staff",
                      buyer="Head of service", decision="Decide when a missed reminder needs intervention",
                      displaced_by="The booking vendor might take this over",
                      probe="Check who controls the rules in two public tenders",
                      review_on="2026-05-01", terms=["booking exception handling", "service recovery"])
    apps = []
    for i, invited in enumerate((12, None, 23, 26)):
        events = [dict(stage="confirmed", at="2026-03-01")]
        if invited:
            events.append(dict(stage="interview", at=f"2026-03-{invited+1:02d}"))
        apps.append(dict(key=f"prior{i}", geography="gb", level="mid",
                         family="delivery" if i < 2 else "operations", events=events))
    return dict(search=search, plan=dict(routes=[route]), pay=pay, actions=actions,
                minutes=60, slots=3, hypotheses=[hypothesis], history=dict(applications=apps),
                notes=[dict(key="prior0", at="2026-03-15", source="employer", reason="ownership")])


def scenarios():
    result = {}
    for minutes in (30, 50, 60, 90, 105):
        for floor in (34, 38):
            for owns in (0, 1):
                row = decide.decide(fixture(floor, owns), TODAY, minutes)
                holds = {k: "pay" if "pay-fail" in task["holds"] else "proof"
                         for k, task in row["tasks"].items() if task["holds"]}
                result[f"{minutes}-{floor}-{owns}"] = dict(
                    chosen=row["chosen"]["keys"], minutes=row["chosen"]["minutes"],
                    alternative=(row["alternative"] or {}).get("keys", []), holds=holds)
    return result


def page_data():
    return "window.hourCases = " + json.dumps(scenarios(), indent=2) + ";\n"


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", action="store_true", help="Refresh the static page data")
    cli.add_argument("--inputs", action="store_true", help="Print the fictional session")
    args = cli.parse_args()
    if args.build:
        (ROOT / "docs/hour-data.js").write_text(page_data(), encoding="utf-8")
    elif args.inputs:
        print(json.dumps(fixture(), indent=2))
    else:
        report = decide.decide(fixture(), TODAY)
        companies = {row[0]: row[1] for row in ROLES}
        print("One hour to prepare applications · fictional example")
        for label, key in (("Prepare", "chosen"), ("Runner-up", "alternative")):
            plan = report[key]
            names = " + ".join(companies[k] for k in plan["keys"])
            print(f"{label} {names} ({plan['minutes']} minutes, {plan['points']} points)")
        delta = report["tradeoff"]
        print(f"Spend {delta['extra_minutes']} more minutes for {delta['extra_points']} extra "
              "preference point. Points measure interest, not the odds of an interview.")
        row = report["feedback"]["comparisons"][0]
        print("Interview counts for the same applications")
        for index, family in enumerate(row["families"]):
            print(f"  {family} · {row['interviews_21'][index]} by day 21, "
                  f"{row['interviews_28'][index]} by day 28 (out of {row['mature'][index]})")
        print("The lead changes. This sample is too small to pick a winning field.")
        print("Next test —", report["feedback"]["experiments"][0]["action"])
        print("Research only —", ", ".join(report["horizon"]["service"]["terms"]))
