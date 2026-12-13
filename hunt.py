#!/usr/bin/env python3
"""Build an offline, self-contained job search board from explicit, local data."""

import argparse
from collections import Counter
from datetime import date
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
EXAMPLES = ROOT / "examples"
LEDGER = ROOT / "skills" / "track-applications" / "scripts" / "ledger.py"
sys.path.insert(0, str(ROOT / "skills" / "shortlist-jobs" / "scripts"))
import shortlist


def ledger(db, *args):
    result = subprocess.run(
        [sys.executable, "-X", "utf8", str(LEDGER), "--db", str(db), *args],
        capture_output=True, text=True, encoding="utf-8",
    )
    if result.returncode:
        raise ValueError(result.stderr.strip())
    return result.stdout


def load(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=shortlist.unique_fields)


def build(data, report, as_of, demo=False):
    """Attach activity without exporting proof text, file names or full correspondence."""
    shortlist.check(isinstance(data, dict), "The search file must contain a JSON object")
    history = [{k: row[k] for k in ("key", "company", "role", "stage", "due")}
               for row in report["rows"]]
    tracked = shortlist.array(data.get("tracked", []), "tracked")
    merged = dict(data, tracked=tracked + [r["key"] for r in history])
    decision = shortlist.evaluate(merged, as_of)
    return dict(decision, demo=demo, as_of=as_of.isoformat(), evidence=data["evidence"],
                ledger=history)


def render(model):
    template = (ROOT / "assets" / "board.html").read_text(encoding="utf-8")
    # A claim containing a closing script tag must stay inside the JSON data block.
    payload = json.dumps(model, ensure_ascii=True).replace("<", r"\u003c")
    return template.replace("__DATA__", payload)


def demo_data():
    with TemporaryDirectory() as work:
        db = Path(work) / "fictional.sqlite3"
        for args in load(EXAMPLES / "events.json"):
            ledger(db, "add", *args)
        report = json.loads(ledger(db, "report", "--json"))
    return build(load(EXAMPLES / "search.json"), report, date(2026, 4, 20), demo=True)


def write_board(path, body, replace):
    path = path.expanduser()
    if path.suffix.lower() != ".html" or path.is_symlink():
        raise ValueError("Use an HTML output file, not a symbolic link")
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    # Build next to the destination. Avoid overwriting files without consent.
    with TemporaryDirectory(dir=path.parent) as work:
        temp = Path(work) / "board.html"
        temp.write_text(body, encoding="utf-8")
        temp.chmod(0o600)
        if replace:
            temp.replace(path)
        else:
            try:
                os.link(temp, path)
            except FileExistsError:
                raise ValueError(f"{path} exists. Choose another --out or pass --replace") from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    demo = commands.add_parser("demo", help="try the fictional example offline")
    board = commands.add_parser("board", help="combine a search file with a private ledger")
    board.add_argument("search", type=Path, help="screening JSON")
    board.add_argument("--db", type=Path, help="optional existing application ledger")
    board.add_argument("--as-of", default=date.today().isoformat(), help="listing check date")
    for cmd in (demo, board):
        cmd.add_argument("--out", type=Path)
        cmd.add_argument("--replace", action="store_true", help="replace existing HTML output")
    args = parser.parse_args()
    try:
        if args.command == "demo":
            model = demo_data()
            target = args.out or Path("out/demo.html")
        else:
            report = json.loads(ledger(args.db, "report", "--json")) if args.db else {"rows":[]}
            model = build(load(args.search), report, shortlist.day(args.as_of, "--as-of"))
            target = args.out or Path("private/board.html")
            for source in (args.db, args.search):
                if source and target.expanduser().resolve() == source.expanduser().resolve():
                    raise ValueError("Output must differ from inputs")
        write_board(target, render(model), args.replace)
    except (ValueError, OSError, RecursionError) as exc:
        parser.error(str(exc))
    counts = Counter(row["verdict"] for row in model["rows"])
    print("  ".join(f"{name}={counts[name]}" for name in shortlist.ORDER))
    print(f"Open {target.expanduser().resolve()} in a browser.")
    if not model["demo"]:
        print("Contains private evidence. Keep this file offline and out of version control.")


if __name__ == "__main__":
    main()
