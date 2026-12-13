#!/usr/bin/env python3
"""Reveal one stage at a time for a fictional, two-turn coaching exercise."""

import argparse
import json
from pathlib import Path


def prompts(case):
    start = "\n\n".join(part for part in (case["resume"], case["market"], case["request"]) if part)
    return dict(start=start, reply=case["reply"], review="\n".join("- " + t for t in case["traps"]))


def main():
    cases = json.loads(Path(__file__).with_name("cases.json").read_text(encoding="utf-8"))
    by_id = {c["id"]: c for c in cases}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=by_id)
    parser.add_argument("stage", choices=("start", "reply", "review"), default="start", nargs="?")
    args = parser.parse_args()
    print(prompts(by_id[args.case])[args.stage])


if __name__ == "__main__":
    main()
