# Find more useful vacancies within a search budget

Start with one decision the person can defend. Ask which other team pays for the same failure, who changes the rule, and how they know the change worked. Extract responsibilities and common language from that answer. Keep one search free of the person's old title. The searcher supplies simple words, the employer supplies the duties, the candidate supplies evidence. Never let a favourable match rewrite the duties.

## First wave

Agree internally on markets, prior exclusions, query count, depth per query and how many pages can be verified. Allocate time for reading vacancies. Limit displayed choices separately. For public English searches, use the [lenses format](market-format.md) with short, reviewed terms. Put broad, relevant recruiting sites first and include common titles from different departments. If an [interview map](reach.md) is available, use only active routes and their permitted areas. Keep different market restrictions in separate plans. Do not send an interview record, candidate data, pasted snippets or a prior application list to search.

Example with invented public terms and reserved sites

```json
{"geographies":["North Quay","Brookmere"],"capabilities":["schedule group visits","staff planning"],"outcomes":["reduce waiting times"],"adjacent":["venue coordination"],"sectors":["education"],"families":["Visits Coordinator","Duty Manager","Programme Officer"],"hosts":["jobs.example.org","board.example.org"]}
```

```sh
python3 scripts/discover.py lenses.json --budget 16 > first.json
```

The helper prepares queries offline. Use the host to run them. For a 24-query search, start with 16 and reserve eight for what you learn. Adjust to the request. Use the original planner for exact replays. For a non-English market adapt the hiring cues to local wording before running the queries and preserve the wording actually used.

- Alternate unrestricted searches for individual job descriptions with recruiting sites, related job families and duty searches. Broad hiring phrases can find custom employer sites. They can also find directories. Do not count a directory as a vacancy.
- Look for a combination of the problem and a role family. In the visits example, a manager who sets staffing levels may do more scheduling than a visits coordinator. Verify who changes staffing and who simply updates a calendar.
- Capture ranks, URLs, failures and truncation in the [trace](market-format.md). Label plausible individual vacancies as candidates. Record unrelated links as noise and leave uncertain ones unclassified. Check visible geography and expiry before counting usable results. Preserve original traces privately. Review a sample of unresolved headings with the sweep tool.

## Follow up

Use a working copy of the first trace. Check original employer pages. When a directory or mirror is the only clue, resolve the employer separately and log that search within the same budget. For a large employer, inspect the [public board](reach.md) and other openings before spending more queries on the same title. Keep a separate count of pages, imports and follow-ups.

```sh
python3 scripts/discover.py lenses.json --prior first.json --budget 8 --report
python3 scripts/discover.py lenses.json --prior first.json --budget 8 --domains domains.json > next.json
```

The first command is a preview. The second emits only the additional queries. Use an optional array of manually approved public employer hostnames observed in the first trace, such as `["museum.example.org"]`. Never approve an arbitrary search result automatically. Omit the option if none qualify. A new employer host must have appeared as an actual hit. Merge the two query arrays in order and preserve suppressed fingerprints. Never send a diagnostic report to a search service.

- Use the report to check areas, previous misses and uncompleted searches. The planner balances areas and avoids duplicate wording. Keep its optional query-level `area` field. Check `unassigned` for older queries that could not be tied to one region. It attributes new candidate identities to the first complete path. For site-restricted queries it counts reviewed searches with no new plausible roles as dry. An unresolved result, failure or partial page cannot establish a dry source. The detail searches favour two sites with fresh candidates when available. General routes and other sites stay in rotation.
- If matching titles have closed, search the same employer by the problem and a neighbouring title. Check fresh posting numbers separately. If a route finds only junior or senior positions, change the scope wording. If broad results are directories, change to duties and specific sites. If site searches go quiet, try other sources. Record the changes. Check [history and listing status](rescan.md) after freezing the search.
- Keep a separate watchlist. Retain earlier eligible openings even when a new search misses them. Recheck their official status before recommendation. Keep newly discovered listings and verified recent postings distinct.

## Compare two methods

Choose the comparison before looking at outcomes. Keep reference examples independent of the search, use the same public terms, regions, time window, search provider, query count, result cap and verification budget. Include known poor matches and unclear examples. Do not give the searcher URLs, company names, exact titles or labels from the test. Freeze both raw traces before applying [reference labels](market-format.md). Reuse identical query results when feasible. Report any extra research and separate trials used to develop a method.

```sh
python3 scripts/compare_search.py before.json after.json labels.json --depth 5
```

The comparison requires complete traces with equal query counts and measures original links up to the same rank. A result added later as an employer link cannot turn a retrieval miss into a hit. Use independently verified reference aliases. Count a vacancy once, even if found on several routes. Preserve gains and losses, unmatched roles, overlaps and controls. A submitted role alone is ungraded. A retrieved control becomes an error only if recommended. Use batch review to check that separately.

The CLI cannot establish equal markets, time, coverage, depth settings, independent labels or quality of human review. Check those conditions separately. Report raw denominators and disagreements. Use no multiplier for a zero baseline. For a small sample describe this run only. A gain in recovery says nothing about interview chances. When a result is used for tuning, reserve another set for evaluation.
