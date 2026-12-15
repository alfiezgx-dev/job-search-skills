#!/usr/bin/env python3
"""Reconcile frozen discoveries with private history and dated employer checks offline."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import market
from shortlist import array, check, day, record, unique_fields


SMART_HOST = "jobs.smartrecruiters.com"
STATES = ("rejected", "submitted", "uncertain", "login", "hold", "seen")


def requisition(parts):
    if parts.hostname == SMART_HOST:
        return re.fullmatch(r"/([a-zA-Z0-9_.-]+)/([0-9]+)(?:-[^/]+)?", parts.path)
    return None


def identity(url):
    """Use tenant and posting number for known slug variants. Preserve other selectors."""
    url = market.public(url, "listing")
    parts = urlsplit(url)
    match = requisition(parts)
    if not match:
        return url
    params = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True) if k != "trid"]
    return urlunsplit(parts._replace(path="/%s/%s" % match.groups(), query=urlencode(params)))


def conflicts(urls):
    return len({u for u in urls if requisition(urlsplit(u))}) > 1


def components(items):
    """Use the trace's transitive link grouping on each side of the join separately."""
    pairs = []
    for urls, item in items:
        keys = {identity(u) for u in urls}
        pairs.append((keys, dict(url=min(keys), employer_url=None, candidate=None,
                                 disposition="not_assessed", item=item)))
    for group in market.group_rows(pairs):
        yield group["urls"], [p["item"] for p in group["paths"]]


def observations(data, today, employers):
    current = defaultdict(list)
    for item in array(data, "checks"):
        record(item, "check", "url checked state posted")
        url = market.public(item.get("url"), "check.url")
        check(url in employers, "Check only an exact employer_url in the audited trace")
        checked = day(item.get("checked"), "checked")
        check(checked <= today, "Check date is in the future")
        state = item.get("state")
        check(state in ("open", "closed", "unknown"), "Use open, closed or unknown")
        posted = day(item["posted"], "posted") if "posted" in item else None
        check(not posted or posted <= checked, "Posting date follows the check")
        current[identity(url)].append((url, checked, state, posted))
    return current


def prior(data, blocked):
    for row in array(data, "history"):
        record(row, "history entry", "url aliases status proof")
        _, urls = market.links(row, "history entry")
        check(not any(market.fingerprint(u) in blocked for u in urls),
              "Reconcile a suppressed listing before matching history")
        state = row.get("status")
        check(state in STATES, "Unknown history status")
        proof = row.get("proof")
        check(proof in (None, "receipt", "candidate", "portal"), "Unknown proof type")
        if state in ("submitted", "rejected") and proof is None:
            state = "uncertain"
        yield urls, state


def reconcile(trace, data):
    report = market.audit(trace)
    record(data, "records", "as_of since history_checked history checks")
    today, since = day(data.get("as_of"), "as_of"), day(data.get("since"), "since")
    check(since <= today, "since follows as_of")
    complete = data.get("history_checked")
    check(type(complete) is bool, "Set history_checked true or false")
    blocked = set(trace.get("suppressed", []))
    groups = report["groups"]
    verified = observations(data.get("checks"), today, {u for g in groups for u in g["employer_urls"]})
    pool = list(components((g["urls"], g) for g in groups))
    index = {u: i for i, (urls, _) in enumerate(pool) for u in urls}
    check(not any(market.fingerprint(u) in blocked for u in index),
          "Reconcile a suppressed listing before matching history")
    statuses, ambiguous = defaultdict(set), set()
    linked_ids = defaultdict(set)
    for urls, states in components(prior(data.get("history"), blocked)):
        check(not any(market.fingerprint(u) in blocked for u in urls),
              "Reconcile a suppressed listing before matching history")
        matches = {index[u] for u in urls if u in index}
        if len(matches) > 1 or conflicts(urls):
            ambiguous.update(matches)
        elif matches:
            i = next(iter(matches))
            statuses[i].update(states)
            linked_ids[i].update(urls)

    rows = []
    for i, (urls, members) in enumerate(pool):
        ids = [g["id"] for g in members]
        official = sorted({u for g in members for u in g["employer_urls"]})
        keys = {identity(u) for u in official}
        decisions = {g["disposition"] for g in members}
        states = statuses[i]
        problem = i in ambiguous or len(keys) > 1 or conflicts(set(urls) | linked_ids[i])
        status = next((s for s in STATES if s in states), "unseen" if complete else "unchecked")
        if problem:
            status = "ambiguous"
        if status in ("submitted", "rejected") or "tracked" in decisions:
            history = "tracked"
        elif complete and status in ("unseen", "seen"):
            history = "new"
        else:
            history = "unknown"

        observations_here = [row for key in keys for row in verified[key]]
        fresh = [r for r in observations_here if r[1] == today]
        signals = {r[2] for r in fresh}
        dates = {r[3] for r in observations_here if r[3]}
        if problem:
            availability = "ambiguous"
        elif len(signals) > 1 or len(dates) > 1:
            availability = "conflict"
        elif signals:
            availability = next(iter(signals))
        else:
            availability = "stale" if observations_here else "unverified"

        listing = {"open": "pass", "closed": "fail"}.get(availability, "unknown")
        if "skip" in decisions or any(g["candidate"] is False for g in members):
            review = "fail"
        elif "verify" in decisions or problem:
            review = "unknown"
        else:
            review = "pass"

        if "fail" in (listing, review):
            action = "skip"
        elif history == "tracked":
            action = "tracked"
        elif "unknown" in (listing, review, history):
            action = "verify"
        else:
            action = "assess"
        recency = "unknown"
        if history == "tracked" or status in STATES:
            recency = "rediscovered"
        elif status == "unseen" and listing == "pass" and action == "assess":
            recency = "new-posting" if dates and min(dates) > since else "new-discovery"

        url = fresh[0][0] if fresh else (official or members[0]["urls"])[0]
        rows.append(dict(groups=ids, url=url, status=status, history=history,
                         gates=dict(listing=listing, rescan=review), availability=availability,
                         recency=recency, action=action))
    return dict(as_of=today.isoformat(), since=since.isoformat(), history_checked=complete,
                actions=dict(Counter(r["action"] for r in rows)), rows=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    parser.add_argument("records", type=Path)
    args = parser.parse_args()

    def read(path):
        return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_fields)

    try:
        summary = reconcile(read(args.trace), read(args.records))
    except (ValueError, OSError, RecursionError) as exc:
        parser.error(str(exc))
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
