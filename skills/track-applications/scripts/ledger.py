#!/usr/bin/env python3
"""Record local application evidence. No network, mail or submission operations."""

import argparse
from contextlib import closing
from datetime import date
import json
import os
from pathlib import Path
import re
import sqlite3


STAGES = ("prepared", "uncertain", "sent", "confirmed", "interview", "offer",
          "rejected", "withdrawn")
CLOSED = {"rejected", "withdrawn"}
EMPLOYER = {"portal", "ats", "email", "inbox", "employer", "recruiter"}
SOURCES = {
    "prepared": {"local", "user"},
    "uncertain": EMPLOYER | {"user", "browser", "sent folder"},
    "sent": {"sent folder", "email", "portal", "ats"},
    "confirmed": EMPLOYER | {"receipt"},
    "interview": EMPLOYER | {"call", "calendar"},
    "offer": EMPLOYER | {"call"},
    "rejected": EMPLOYER | {"call"},
    "withdrawn": EMPLOYER | {"user", "sent folder"},
}
# Use controlled observations for milestones. A mention of a receipt in free
# text (for example "no receipt yet") cannot establish a confirmation.
OBSERVATIONS = {
    "sent": ("sent", "application sent", "message sent", "submission sent"),
    "confirmed": ("receipt", "application receipt", "application received",
                  "received", "application submitted", "submitted", "application confirmed",
                  "confirmation", "thanks for applying"),
    "interview": ("interview", "interview invitation", "interview scheduled",
                  "interview completed"),
    "offer": ("offer", "offer received", "job offer"),
    "rejected": ("rejected", "rejection", "application rejected", "not selected"),
    "withdrawn": ("withdrawn", "withdrawal", "application withdrawn"),
}
SECRET = re.compile(
    r"@|://|\bwww\.|\b(?:password|passwd|secret|token|cookie|authorization|bearer|"
    r"api[ _-]?key|session[ _-]?id)\b|\b(?:sk-|ghp_|AKIA)[A-Za-z0-9_-]{12,}", re.I,
)
PHONE = re.compile(r"(?<!\d)(?:\+?\d[\s().-]*){9,15}(?!\d)")
SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
    key TEXT PRIMARY KEY, company TEXT NOT NULL, role TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY, key TEXT NOT NULL REFERENCES jobs(key),
    stage TEXT NOT NULL, proof TEXT NOT NULL, at TEXT NOT NULL, due TEXT, material TEXT
);
CREATE INDEX IF NOT EXISTS timeline ON events(key, at, id);
"""


def clean(text, label, limit=120):
    if not text.strip() or len(text) > limit or not text.isprintable():
        raise ValueError(f"{label} must be 1–{limit} printable characters")
    if SECRET.search(text) or PHONE.search(text):
        raise ValueError(f"Remove contact details, links and secrets from {label}")
    return " ".join(text.split())


def job_key(value):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.:-]{0,127}", value):
        raise ValueError("Use a stable alphanumeric key with optional . _ : -")
    if SECRET.search(value) or re.fullmatch(r"\d{3}[-.]\d{3}[-.]\d{4}", value):
        raise ValueError("Use a public requisition key without secrets or contact details")
    return value.lower()


def iso_day(value):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("Dates must use YYYY-MM-DD")
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError:
        raise ValueError("Invalid calendar date") from None


def evidence(stage, proof):
    if proof is None and stage == "prepared":
        return ""
    if not proof:
        raise ValueError(f"{stage} requires --proof 'source: observation'")
    source, _, detail = clean(proof, "proof", 160).lower().partition(":")
    source, detail = source.strip(), detail.strip()
    if source not in SOURCES[stage] or not detail:
        raise ValueError("Use 'source: observation' with one of these sources for "
                         f"{stage}: " + ", ".join(sorted(SOURCES[stage])))
    if stage in OBSERVATIONS:
        observation, marker, label = detail.partition(" #")
        if observation not in OBSERVATIONS[stage]:
            raise ValueError(f"Use one of these observations for {stage}: "
                             + ", ".join(OBSERVATIONS[stage]))
        if marker and not re.fullmatch(r"[a-z0-9_.-]{1,32}", label):
            raise ValueError("Use a short non-sensitive #label")
    return f"{source}: {detail}"


def timeline(db, key):
    return [dict(row) for row in db.execute(
        "SELECT stage, at, due, proof, material FROM events WHERE key=? ORDER BY at, id",
        (key,),
    )]


def add(db, args):
    key = job_key(args.key)
    at = iso_day(args.at) if args.at else date.today().isoformat()
    due = iso_day(args.due) if args.due else None
    stage = args.stage
    proof = evidence(stage, args.proof)
    material = clean(args.material, "material label", 80) if args.material else None
    if material and ("/" in material or "\\" in material):
        raise ValueError("Use a material version label, without a file path")
    if due and (due < at or stage in CLOSED):
        raise ValueError("Follow-up dates must be on or after an active event")
    if at > date.today().isoformat():
        raise ValueError("Use the date of an observed event, with --due for future actions")

    # Serialize the identity and duplicate checks with the append.
    db.execute("BEGIN IMMEDIATE")
    job = db.execute("SELECT * FROM jobs WHERE key=?", (key,)).fetchone()
    if job is None:
        if not args.company or not args.role:
            raise ValueError("A new key requires --company and --role")
        db.execute("INSERT INTO jobs VALUES (?,?,?)",
                   (key, clean(args.company, "company"), clean(args.role, "role")))
    else:
        for name in ("company", "role"):
            supplied = getattr(args, name)
            if supplied is not None and clean(supplied, name).casefold() != job[name].casefold():
                raise ValueError(f"That key already belongs to a different {name}")

    events = timeline(db, key)
    for event in events:
        if event["stage"] == stage and event["proof"] == proof:
            if stage != "prepared" or material == event["material"]:
                return f"{key} already recorded {stage}"
    # Check both neighbors so backfilling old evidence cannot reverse a later
    # milestone. Same-day evidence follows insertion order.
    sequence = sorted(events + [{"stage": stage, "at": at}], key=lambda e: e["at"])
    for prev, nxt in zip(sequence, sequence[1:]):
        a, b = prev["stage"], nxt["stage"]
        if a != b and (a in CLOSED or STAGES.index(a) > STAGES.index(b)):
            raise ValueError(f"Conflicting timeline ({a} to {b}). Check the key and dates")
    db.execute("INSERT INTO events(key,stage,proof,at,due,material) VALUES (?,?,?,?,?,?)",
               (key, stage, proof, at, due, material))
    return f"{key} recorded {stage}"


def report(db):
    rows = []
    today = date.today().isoformat()
    for job in db.execute("SELECT * FROM jobs"):
        events = timeline(db, job["key"])
        latest = events[-1]
        seen = {event["stage"] for event in events}
        row = dict(job)
        row.update({name: latest[name] for name in ("stage", "at", "due")})
        row["material"] = next((e["material"] for e in reversed(events) if e["material"]), None)
        row.update({stage: stage in seen for stage in STAGES[2:]})
        row["submitted"] = row["sent"] or row["confirmed"]
        row["due_now"] = bool(row["due"] and row["due"] <= today)
        rows.append(row)
    rows.sort(key=lambda r: (r["due"] is None, r["due"], r["key"]))
    stats = {"applications": len(rows)}
    for stage in STAGES[:2]:
        stats[stage] = sum(r["stage"] == stage for r in rows)
    for name in ("submitted", *STAGES[2:], "due_now"):
        stats[name] = sum(r[name] for r in rows)
    return {"rows": rows, "stats": stats}


def display(data):
    print("  ".join(f"{name}={count}" for name, count in data["stats"].items()))
    for row in data["rows"]:
        due = row["due"] or "—"
        flag = "*" if row["due_now"] else " "
        print(f"{flag} due {due:10}  {row['stage']:10}  {row['key']}  "
              f"{row['company']} / {row['role']}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, type=Path, help="private SQLite file")
    commands = parser.add_subparsers(dest="command", required=True)
    entry = commands.add_parser("add", help="append a dated observation")
    entry.add_argument("key")
    entry.add_argument("stage", choices=STAGES)
    entry.add_argument("--company", help="required on first observation")
    entry.add_argument("--role", help="required on first observation")
    entry.add_argument("--proof", help="redacted source: observation [#label]")
    entry.add_argument("--at", help="event date YYYY-MM-DD, defaults to today")
    entry.add_argument("--due", help="next action date YYYY-MM-DD")
    entry.add_argument("--material", help="short version label, e.g. cv-v2")
    dashboard = commands.add_parser("report", help="show current stages and milestone counts")
    dashboard.add_argument("--json", action="store_true")
    history = commands.add_parser("history", help="show one timeline with evidence")
    history.add_argument("key")
    args = parser.parse_args(argv)
    try:
        path = args.db.expanduser().resolve()
        if args.command == "add":
            path.parent.mkdir(mode=0o700, exist_ok=True, parents=True)
            os.close(os.open(path, os.O_WRONLY | os.O_CREAT, 0o600))
        elif not path.is_file():
            raise ValueError("Unknown database. Add an observation first")
        mode = "rw" if args.command == "add" else "ro"
        with closing(sqlite3.connect(f"{path.as_uri()}?mode={mode}", uri=True)) as db:
            db.row_factory = sqlite3.Row
            if args.command == "add":
                db.execute("PRAGMA foreign_keys=ON")
                db.executescript(SCHEMA)
                with db:
                    message = add(db, args)
                print(message)
            else:
                db.execute("BEGIN")
                if args.command == "report":
                    data = report(db)
                    if args.json:
                        print(json.dumps(data, ensure_ascii=False, indent=2))
                    else:
                        display(data)
                else:
                    events = timeline(db, job_key(args.key))
                    if not events:
                        raise ValueError("Unknown application key")
                    print(json.dumps(events, ensure_ascii=False, indent=2))
    except (OSError, sqlite3.Error, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
