#!/usr/bin/env python3
"""Plan generic searches or audit recorded public results locally. Never fetch URLs."""

import argparse
import json
import re
from collections import Counter
from itertools import product
from pathlib import Path
from urllib.parse import parse_qsl, unquote, urlencode, urlsplit

from shortlist import array, check, clean_url, key_for, record, text, unique_fields


SOURCES = ("employer", "ats", "board", "other", "unknown")
DECISIONS = ("shortlist", "verify", "skip", "tracked")
LABELS = ("positive", "control", "unknown")


def phrase(value, path):
    value = text(value, path)
    check("@" not in value and "://" not in value, f"{path} must omit links and contact details")
    return value


def plan(data):
    record(data, "input", "capabilities sectors geographies")

    def terms(name):
        return [phrase(value, f"{name}[{i}]")
                for i, value in enumerate(array(data.get(name, []), name))]

    capabilities = terms("capabilities")
    check(capabilities, "Supply at least one capability")
    queries = []
    seen = set()
    for area, work, sector in product(terms("geographies") or [""], capabilities, [""] + terms("sectors")):
        query = " ".join(filter(None, (work, sector, area, "jobs")))
        if query.casefold() not in seen:
            queries.append(dict(id=f"q{len(queries) + 1}", query=query,
                                lens="sector" if sector else "capability"))
            seen.add(query.casefold())
    return {"queries": queries}


def public(value, path):
    url = clean_url(value, path)
    # Check fragments and encoded redirects too, even if a tracker would be removed.
    decoded = unquote(unquote(value))
    check(not re.search(r"(?i)(?:token|signature|secret|password|passwd|api.key|apikey|sessionid|"
                        r"[?&#;/](?:key|sig|auth|code|session|pwd|email))\s*=|://[^/\s]*@", decoded),
          f"{path} looks private. Supply a public listing URL")
    # Some careers sites use ?ref= as the only vacancy identifier.
    refs = [(k, v) for k, v in parse_qsl(urlsplit(value.strip()).query, keep_blank_values=True)
            if k.lower() == "ref"]
    if refs:
        parts = urlsplit(url)
        params = parse_qsl(parts.query, keep_blank_values=True) + refs
        return parts._replace(query=urlencode(sorted(params))).geturl()
    return url


def links(item, path):
    url = public(item.get("url"), path + ".url")
    urls = {url}
    for i, value in enumerate(array(item.get("aliases", []), path + ".aliases")):
        urls.add(public(value, f"{path}.aliases[{i}]"))
    return url, urls


def parse_hit(hit, path, query_id, rank):
    record(hit, path, "url source aliases candidate employer_url disposition")
    source = hit.get("source", "unknown")
    check(source in SOURCES, f"{path}.source must be one of {SOURCES}")
    url, urls = links(hit, path)
    employer = None
    if "employer_url" in hit:
        employer = public(hit["employer_url"], path + ".employer_url")
        urls.add(employer)
    decision = hit.get("disposition", "not_assessed")
    check(decision in (*DECISIONS, "not_assessed"), f"{path}.disposition is invalid")
    candidate = hit.get("candidate")
    check(candidate is None or type(candidate) is bool, f"{path}.candidate must be boolean or null")
    return urls, dict(query_id=query_id, rank=rank, url=url,
                      source=source, candidate=candidate, employer_url=employer, disposition=decision)


def group_rows(hits):
    # Connect alternate links transitively before interpreting any decisions.
    parent = {}

    def root(link):
        while parent[link] != link:
            parent[link] = parent[parent[link]]
            link = parent[link]
        return link

    for urls, hit in hits:
        for url in urls:
            parent.setdefault(url, url)
        first = root(hit["url"])
        for url in urls:
            parent[root(url)] = first

    groups = {}
    for urls, hit in hits:
        key = root(hit["url"])
        if key not in groups:
            groups[key] = dict(id=f"g{len(groups) + 1}", urls=set(), paths=[])
        groups[key]["urls"].update(urls)
        groups[key]["paths"].append(hit)
    for group in groups.values():
        paths = group["paths"]
        decisions = {p["disposition"] for p in paths} - {"not_assessed"}
        candidates = {p["candidate"] for p in paths} - {None}
        employers = {p["employer_url"] for p in paths} - {None}
        if employers or decisions.intersection(("shortlist", "verify", "tracked")):
            candidates.add(True)
        check(len(candidates) <= 1 and len(decisions) <= 1,
              f"{group['id']} has conflicting assessments. Reconcile duplicate hits")
        check("shortlist" not in decisions or employers,
              f"{group['id']} needs a confirmed employer_url to shortlist")
        group.update(urls=sorted(group["urls"]), employer_urls=sorted(employers),
                     candidate=next(iter(candidates), None),
                     disposition=next(iter(decisions), "not_assessed"))
    return list(groups.values())


def evaluate(groups, labels):
    """Match only after grouping. Held-out aliases cannot join or relabel results."""
    record(labels, "labels", "roles")
    index = {url: g["id"] for g in groups for url in g["urls"]}
    by_id = {g["id"]: g for g in groups}
    totals = {label: dict(total=0, hits=0, candidates=0, confirmed=0, shortlisted=0)
              for label in LABELS}
    rows, seen, ids, used = [], set(), set(), set()
    for i, role in enumerate(array(labels.get("roles"), "roles")):
        path = f"roles[{i}]"
        record(role, path, "id label url aliases")
        rid = key_for(role.get("id"), path + ".id")
        label = role.get("label")
        check(label in (*LABELS, "submitted"), f"{path}.label is invalid")
        if label == "submitted":
            label = "unknown"
        _, urls = links(role, path)
        matches = {index[url] for url in urls if url in index}
        check(len(matches) <= 1, f"{path} matches multiple groups. Check identities")
        check(rid not in ids and not seen.intersection(urls) and not used.intersection(matches),
              f"{path} repeats a role")
        seen.update(urls)
        ids.add(rid)
        used.update(matches)
        group = by_id.get(next(iter(matches), None))
        count = totals[label]
        count["total"] += 1
        if group:
            count["hits"] += 1
            count["candidates"] += group["candidate"] is True
            count["confirmed"] += bool(group["employer_urls"])
            count["shortlisted"] += group["disposition"] == "shortlist"
        rows.append(dict(id=rid, label=label, group=group and group["id"]))
    return dict(**totals, roles=rows)


def audit(trace, labels=None):
    record(trace, "input", "queries")
    queries, hits, ids = [], [], set()
    for i, query in enumerate(array(trace.get("queries"), "queries")):
        path = f"queries[{i}]"
        record(query, path, "id lens query hits")
        qid = key_for(query.get("id"), path + ".id")
        check(qid not in ids, f"{path}.id repeats a query ID")
        ids.add(qid)
        results = array(query.get("hits", []), path + ".hits")
        queries.append(dict(id=qid, lens=phrase(query.get("lens"), path + ".lens"),
                            query=phrase(query.get("query"), path + ".query"),
                            hits=len(results) if "hits" in query else None))
        for j, hit in enumerate(results):
            hits.append(parse_hit(hit, f"{path}.hits[{j}]", qid, j + 1))
    groups = group_rows(hits)
    counts = dict(queries=len(queries), run=sum(q["hits"] is not None for q in queries),
                  zero=sum(q["hits"] == 0 for q in queries), raw=len(hits), unique=len(groups),
                  candidates=sum(g["candidate"] is True for g in groups),
                  confirmed=sum(bool(g["employer_urls"]) for g in groups),
                  dispositions=dict(Counter(g["disposition"] for g in groups)))
    report = dict(counts=counts, queries=queries, groups=groups)
    if labels is not None:
        report["evaluation"] = evaluate(groups, labels)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("plan", "audit"))
    parser.add_argument("file", type=Path)
    parser.add_argument("--labels", type=Path, help="Held-out labels for audit only")
    parser.add_argument("--json", action="store_true", help="JSON is the default")

    def read(path):
        data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)
        check(isinstance(data, dict), "Supply a JSON object")
        return data

    args = parser.parse_args()
    if args.action == "plan" and args.labels:
        parser.error("--labels is available only after discovery")
    try:
        data = read(args.file)
        report = plan(data) if args.action == "plan" else audit(data)
        if args.labels:
            report["evaluation"] = evaluate(report["groups"], read(args.labels))
    except (ValueError, OSError, RecursionError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
