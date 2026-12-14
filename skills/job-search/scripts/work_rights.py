#!/usr/bin/env python3
"""Check a private, human-mapped work-rights form offline. Never fill or submit it."""

import argparse
from datetime import date
import json
from pathlib import Path
import re

from shortlist import array, check, day, key_for, unique_fields

FACTS = ("authorized_now", "sponsor_at_start", "sponsor_future")
BINARY = ("yes", "no")


def fields(obj, allowed):
    # Unknown field names may contain copied form text. Never include them in errors.
    check(isinstance(obj, dict) and obj.keys() <= set(allowed.split()), "Check private form fields")


def conflict(wording, kind, polarity):
    """Common English warning signs can only stop a review. A person maps each question."""
    s = " ".join(wording.casefold().split())
    if re.search(r"\b(permanent\w*|indefinite\w*|unrestricted|unlimited|citizen\w*)\b", s):
        return True
    negatives = re.findall(r"\b(?:without|never|not|no|unable)\b|n['’]t\b", s)
    if negatives and (len(negatives) > 1 or polarity != "inverse"):
        return True
    sponsor = "sponsor" in s
    authorization = re.search(r"\b(authori[sz]\w*|eligible|right to work)\b", s)
    if sponsor and (kind == "authorized_now" or authorization):
        return True
    if authorization and kind != "authorized_now":
        return True
    if re.search(r"\b(have|hold|your|current|existing|type of)\b.*\b(visa|permit|status)\b", s):
        return True
    if not negatives and polarity == "inverse" and (sponsor or authorization):
        return True
    later = re.search(r"\b(future|later|eventually)\b", s)
    now = re.search(r"\b(now|currently|presently|start|today|initially)\b", s)
    if kind == "authorized_now":
        return bool(later or re.search(r"\b(start|ever)\b", s))
    if re.search(r"\bever\b", s):
        return kind != "sponsor_ever"
    if now and later:
        return kind != "sponsor_ever" or " or " not in s or polarity == "inverse"
    if later or now:
        return kind != ("sponsor_future" if later else "sponsor_at_start")
    return sponsor


def review(item, facts):
    fields(item, "question kind polarity selected readback")
    kind, polarity = item.get("kind"), item.get("polarity")
    wording = item.get("question")
    if (not isinstance(wording, str) or not wording.strip() or not isinstance(kind, str)
            or kind not in facts or polarity not in ("direct", "inverse") or conflict(wording, kind, polarity)):
        return ["review-wording"]
    value = facts[kind]
    if value not in BINARY:
        return ["confirm-fact"]
    if polarity == "inverse":
        value = "yes" if value == "no" else "no"
    choice = item.get("selected")
    if choice not in BINARY:
        return ["check-option"]
    if choice != value:
        return ["option-conflict"]
    if item.get("readback") not in BINARY:
        return ["read-back"]
    return [] if item["readback"] == choice else ["readback-conflict"]


def check_form(data, as_of):
    """An opaque job key, review flags and zero-based question positions may leave the input."""
    check(type(as_of) is date and as_of <= date.today(), "Supply a review date through today")
    fields(data, "key market facts questions")
    key = key_for(data.get("key"), "key")
    market = key_for(data.get("market"), "market")
    raw = data.get("facts", {})
    fields(raw, "key market checked confirmed basis " + " ".join(FACTS))
    issues, questions = [], []
    if (not raw.get("key") or not raw.get("market") or key_for(raw["key"], "key") != key
            or key_for(raw["market"], "market") != market):
        issues.append("check-scope")
    if not raw.get("checked") or not 0 <= (as_of - day(raw["checked"], "checked")).days <= 7:
        issues.append("refresh")
    if raw.get("confirmed") is not True or raw.get("basis") != "granted":
        issues.append("confirm-basis")
    facts = {name: raw.get(name, "unknown") for name in FACTS}
    check(all(value in (*BINARY, "unknown") for value in facts.values()), "Use yes, no or unknown")
    if facts["authorized_now"] != "yes" or facts["sponsor_at_start"] == "unknown":
        issues.append("check-access")
    needs = (facts["sponsor_at_start"], facts["sponsor_future"])
    facts["sponsor_ever"] = "yes" if "yes" in needs else "unknown" if "unknown" in needs else "no"
    items = array(data.get("questions", []), "questions")
    if not items:
        issues.append("missing-questions")
    if not issues:
        for i, item in enumerate(items):
            problem = review(item, facts)
            questions.append(dict(index=i, status="hold" if problem else "clear", issues=problem))
        if any(q["issues"] for q in questions):
            issues.append("review-questions")
    return dict(key=key, status="hold" if issues else "clear", review_only=True,
                issues=issues, questions=questions)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("form", type=Path)
    parser.add_argument("--as-of", required=True)
    args = parser.parse_args()
    try:
        data = json.loads(args.form.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_fields)
        print(json.dumps(check_form(data, day(args.as_of, "as_of")), indent=2))
    except (ValueError, OSError, RecursionError, OverflowError):
        parser.error("Check the private form, date and fields against references/work-rights.md")


if __name__ == "__main__":
    main()
