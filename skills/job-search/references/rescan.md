# Check the opening and earlier attempts

Use this after freezing a [search trace](market-format.md). Keep both inputs private. Compare public vacancy links and redacted observations. The helper reads local files only. It never checks a page, accesses an account or submits an application. Separate a fresh search from a watchlist search and run each against the same history snapshot.

## Prepare two inputs

Keep the original trace unchanged. On a working copy, mark the verified employer or authorised recruiter page for each specific vacancy as “employer_url”. Confirm the employer, posting number, location and duties before adding an alias. Keep an old closed number and a new open number separate even when the title matches. A listing directory, shared application form, sign-in screen and general company page cannot establish identity.

A fictional trace and corresponding checks follow.

```json
{"queries":[{"id":"q1","query":"bread jobs","lens":"work","hits":[
  {"url":"https://board.example.org/early","title":"Bread baker",
   "employer_url":"https://jobs.example.org/bread?ref=42"},
  {"url":"https://jobs.example.org/bread?ref=43","title":"Bread baker",
   "employer_url":"https://jobs.example.org/bread?ref=43"}
]}]}
```

```json
{"as_of":"2026-06-09","since":"2026-06-07","history_checked":true,
 "history":[{"url":"https://board.example.org/early","status":"submitted","proof":"receipt"}],
 "checks":[
   {"url":"https://jobs.example.org/bread?ref=42","checked":"2026-06-09","state":"open"},
   {"url":"https://jobs.example.org/bread?ref=43","checked":"2026-06-09","state":"open","posted":"2026-06-08"}
 ]}
```

```sh
python3 scripts/rescan.py trace.json checks.json
```

- Set `as_of` to the review date and `since` to the previous cutoff, exclusive. Use calendar dates on a consistent local basis. Set `history_checked` to true only after comparing available prior leads, attempted applications and receipts. Disclose gaps. With false, unmatched roles stay on hold. Absence of a record cannot prove the person never applied.
- Use `history` entries with a public listing `url`, optional verified `aliases` and `status`. Use `seen` for an earlier lead without an attempt, `login` for a blocked account, `hold` for other blockers and `uncertain` for unresolved outcomes. Mark `submitted` or `rejected` only with a matching `proof` category of `receipt`, `portal` or `candidate`. Omitted proof downgrades these claims to uncertain. Keep messages, application identifiers and contact details out. Title-only observations need manual reconciliation. If several openings might match, hold each as uncertain. Supply a current status snapshot, keeping earlier attempts in private history. Clear a login hold only after verifying both access and submission status.
- For each official page, record its exact `url`, `checked` date and `state` of `open`, `closed` or `unknown`. Record `posted` only when the original publication date is supported by the employer. A crawl date, refresh or mirror date cannot establish a new posting. Unavailable pages stay unknown. Keep separate, contradictory observations until resolved. Only checks dated `as_of` can pass. Keep source notes privately.

## Interpret the result

The example returns `tracked` for 42 and `assess` for 43. Each row links to frozen `groups`. Repeated SmartRecruiters vacancy URLs on its jobs host may differ by decorative title or `trid`. Match the same tenant and numeric posting, retaining other selectors. Other sites use normalised full URLs and verified aliases. An alias bridging several frozen openings, different official identities or conflicting SmartRecruiters numbers requires manual review. The helper cannot detect every reused URL or bad alias. Never use this joined output to inflate frozen retrieval metrics.

- `recency` separates `new-posting` with a verified date after the cutoff from `new-discovery` with no prior match and no such proof. `rediscovered` includes known leads and tracked applications. Leave unresolved cases unknown.
- `assess` means continue to the [work and eligibility review](assessment-format.md). `history: new` means no known prior attempt in the checked record, even for a previously seen lead. Carry the row's `history` and both `gates` into the matching assessment, preserving all existing constraints and the stricter decision on conflicts. Assess once per identity.
- Keep `verify` separate from new recommendations. Check `availability` for stale, conflicting or missing evidence and `status` for access or attempt uncertainty. Retain earlier `verify` decisions until the underlying check is resolved in a new snapshot. Keep `skip` and `tracked` out of both recommendation queues. Review open-status evidence again if conditions change.
