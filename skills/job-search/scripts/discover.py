#!/usr/bin/env python3
"""Build the next public search queries offline. Never copy text from hits into queries."""

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

import market
from rescan import identity
from shortlist import array, check, unique_fields


def clean(item):
    word = " ".join(market.phrase(item, "public term").split())
    check(len(word) <= 90 and not re.search(
        r'(?i)www\.|[<>":=/\\]|(?:\d[ ().+-]*){5}|\b\w+\.\w{2,}\b', word),
          "Use short public terms without identifiers, links or operators")
    check(not re.search(r'(?<!\S)(?:(?:AND|OR|NOT)(?:\s|$)|-|\+)|[()|*]', word),
          "Use plain work terms without search operators")
    return word


def words(values):
    found = {}
    for value in array(values, "terms"):
        word = clean(value)
        found.setdefault(word.casefold(), word)
    return list(found.values())


def sources(report, hosts):
    """Measure newly found groups. Unknown, incomplete and non-job are different states."""
    stats = {host: Counter(attempts=0, new=0, dry=0, unresolved=0) for host in hosts}
    paths = {q["id"]: [] for q in report["queries"]}
    for g in report["groups"]:
        for qid in dict.fromkeys(p["query_id"] for p in g["paths"]):
            paths[qid].append(g)
    seen = set()
    for q in report["queries"]:
        if q["status"] != "complete":
            continue
        groups = paths[q["id"]]
        kept = 0
        for group in groups:
            keys = {identity(url) for url in group["urls"]}
            if (group["candidate"] is True and keys.isdisjoint(seen)
                    and group["disposition"] not in ("skip", "tracked")):
                kept += 1
            seen.update(keys)
        host = re.match(r"site:([a-z0-9.-]+) ", q["query"], re.I)
        if host and host[1].lower() in stats:
            counts = stats[host[1].lower()]
            pending = any(g["candidate"] is None for g in groups)
            counts.update(attempts=1, new=kept, unresolved=int(pending),
                          dry=int(not kept and not pending))
    return stats


def routes(area, offset, spec, stats, employers):
    families, work = spec["families"], spec["capabilities"]
    context = spec.get("context", "")
    sectors = spec["sectors"]
    hosts = spec["hosts"]

    def lane(kind, rows, suffix="jobs"):
        for row in rows:
            yield kind, " ".join(filter(None, (*row, area, suffix)))

    def site_pairs(sites):
        # Cover both short and long lists before repeating any pairing.
        for shift in range(len(sites)):
            for i, family in enumerate(families):
                yield sites[(i + shift + offset) % len(sites)], family

    def order(host):
        c = stats[host]
        # Defer a repeatedly exhausted source. Keep untried sites in rotation.
        return (bool(c["dry"] and not c["new"]), c["attempts"] > 0,
                -c["new"] / max(1, c["attempts"]), c["dry"])

    def board():
        pairs = list(site_pairs(hosts))
        # Take a pass through every family before retrying site combinations.
        for start in range(0, len(pairs), max(1, len(families))):
            batch = pairs[start:start+len(families)]
            for site, name in sorted(batch, key=lambda pair: order(pair[0])):
                yield "site:" + site, '"' + name + '"', context

    # Seek the language of individual postings as well as directory headings.
    cues = ('"apply" "about the role"', '"about the team" "apply"')
    # Focus the most promising sources on work as well as titles. Other
    # employers remain reachable through the general-web lanes. A new plan
    # recomputes this order after a completed, reviewed wave.
    selected = sorted(hosts, key=lambda h: (not stats[h]["new"], order(h)))[:2]
    selected = [h for h in selected if not stats[h]["dry"] or stats[h]["new"]]
    place = ('"' + area + '"') if area else ""

    def detail(kind, pairs, shift=0):
        for i, (topic, field) in enumerate(pairs):
            if selected:
                host = selected[(i + shift + offset) % len(selected)]
                parts = ("site:" + host, '"' + topic + '"', place, field or '"apply"')
            else:
                parts = ('"' + topic + '"', area, field, cues[i % len(cues)])
            yield kind, " ".join(filter(None, parts))

    wide = (("wide", " ".join(filter(None, ('"' + f + '"', context, area,
                                            cues[(i+offset) % len(cues)]))))
            for i, f in enumerate(families))
    focused = lane("board", board())
    # An approved employer must have appeared on this run. Avoid overfitting to one title.
    follow = lane("employer", (("site:" + h, f) for h, f in site_pairs(employers)))
    task = detail("work", ((c, context) for c in work))
    outcomes = detail("outcome", ((c, context) for c in spec["outcomes"]))
    adjacent = lane("adjacent", ((c,) for c in spec["adjacent"]), cues[1])
    field = detail("sector", product(work, sectors), 1)
    # Broad, cross-field variants can reach companies with their own careers pages.
    anchor = list(market.rotate([sectors, work, spec["outcomes"], spec["adjacent"]]))
    bridge = detail("bridge", ((f, anchor[(i+shift) % len(anchor)])
                               for shift in range(len(anchor)) for i, f in enumerate(families)), 1)
    local = detail("local", ((f, context) for f in families))
    # Repeated iterators allocate additional slots without replaying any of their items.
    plain = lane("plain", ((t,) for t in work))
    if not families:
        return market.rotate([plain, outcomes, adjacent, field])
    return market.rotate([follow, wide, focused, outcomes, bridge, local, wide,
                          adjacent, focused, task, follow, field, local, bridge, focused])


def plan(data, budget, prior=None, domains=None, report=False):
    """Return only new queries. Optional private diagnostics are never sent to a search engine."""
    check(type(budget) is int and budget > 0, "Use a positive query budget")
    market.plan(data, 1)  # Preserve the public schema and host checks.
    spec = {k: words(data.get(k, [])) for k in
            ("geographies", "families", "capabilities", "sectors", "adjacent", "outcomes")}
    if "context" in data:
        spec["context"] = clean(data["context"])
    raw = market.audit(prior if prior is not None else dict(queries=[]))
    seen_hosts = {urlsplit(p["url"]).hostname for g in raw["groups"] for p in g["paths"]}
    hosts = spec["hosts"] = list(dict.fromkeys(h.strip().lower() for h in data.get("hosts", [])))
    employers = []
    for h in array([] if domains is None else domains, "employer domains"):
        check(isinstance(h, str) and re.fullmatch("[a-z0-9.-]+", h)
              and h in seen_hosts and h not in hosts and spec["families"],
              "Approve a distinct employer host observed in this trace and supply job families")
        if h not in employers:
            employers.append(h)
    stats = sources(raw, hosts + employers)
    previous = {q["query"].casefold(): q["status"] for q in raw["queries"]}
    reserved = {q["id"] for q in raw["queries"]}
    areas = spec["geographies"] or [""]
    # Count earlier work independently of the routes offered now. Dry or
    # reordered sources must not erase completed searches. For old traces
    # accept only unambiguous place names, never a location from a result.
    used, unassigned = Counter(), []
    for q in raw["queries"]:
        if q["status"] != "complete":
            continue
        if "area" in q:
            matches = [a for a in areas if a.casefold() == q["area"].casefold()]
        else:
            matches = [a for a in areas if not a or re.search(
                r"(?<!\w)" + re.escape(a) + r"(?!\w)", q["query"], re.I)]
        if len(matches) == 1:
            used[matches[0]] += 1
        else:
            unassigned.append(q["id"])
    lanes = {}
    for index, area in enumerate(areas):
        choices, queued = [], set()
        for lens, query in routes(area, index, spec, stats, employers):
            key = query.casefold()
            if key in queued:
                continue
            queued.add(key)
            if key not in previous:
                choices.append((lens, query))
        lanes[area] = iter(choices)
    # Equalise coverage across resumes too, including one-query increments.
    issued, number = [], 1
    planned = Counter()
    while lanes and len(issued) < budget:
        area = min(lanes, key=lambda a: used[a]+planned[a])
        pick = next(lanes[area], None)
        if pick is None:
            del lanes[area]
            continue
        lens, query = pick
        if query.casefold() in previous:
            continue
        while "d" + str(number) in reserved:
            number += 1
        issued.append(dict(id="d"+str(number), lens=lens, query=query))
        if area:
            issued[-1]["area"] = area
        number += 1
        planned[area] += 1
        previous[query.casefold()] = "unrun"
    if not report:
        trace = dict(queries=issued)
        if prior and prior.get("suppressed"):
            trace["suppressed"] = list(prior["suppressed"])
        return trace
    return dict(queries=issued, unfinished=raw["unfinished"], unassigned=unassigned,
                coverage=[dict(area=a, completed=used[a], planned=planned[a]) for a in areas],
                sources=[dict(host=h, **c) for h, c in stats.items()])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lenses", type=Path)
    parser.add_argument("--budget", type=int, required=True)
    parser.add_argument("--prior", type=Path)
    parser.add_argument("--domains", type=Path)
    parser.add_argument("--report", action="store_true")
    args = parser.parse_args()

    def read(p):
        return json.loads(p.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_fields)

    try:
        prior = read(args.prior) if args.prior else None
        domains = read(args.domains) if args.domains else []
        if args.prior:
            check(isinstance(prior, dict), "Supply a prior trace")
        result = plan(read(args.lenses), args.budget, prior, array(domains, "domains"), args.report)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ValueError, OSError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
