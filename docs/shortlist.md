# Review a shortlist offline

A listing can have 100% evidence coverage and still be ineligible. Read the verdict first. Coverage describes the share of weighted requirements supported by your evidence. It cannot predict whether an employer will respond.

## Try one role

Save this fictional example as `review.json` in the repository root. Use Python 3.10 or newer. The script uses the standard library, reads only the supplied file and prints its report.

```json
{
  "evidence": [
    {
      "id": "E1",
      "claim": "Wrote SQL reports for the support team",
      "source": "Resume, Atlas role, bullet 2",
      "status": "verified"
    }
  ],
  "jobs": [
    {
      "key": "ats:orbit:21",
      "company": "Orbit",
      "role": "Support analyst",
      "url": "https://jobs.example.org/openings/21",
      "checked": "2026-05-07",
      "open": true,
      "gates": {"location": "pass", "visa": "unknown"},
      "requirements": [
        {"need": "SQL", "weight": 2, "evidence": ["E1"], "must": true},
        {"need": "Python", "weight": 1, "evidence": []}
      ]
    }
  ],
  "tracked": []
}
```

```sh
python skills/shortlist-jobs/scripts/shortlist.py review.json --as-of 2026-05-10
```

Expect **verify** at **67%**. SQL earns two of three points. Python remains a gap. The next step is to confirm visa eligibility from a reliable source. If it passes, the role moves to **shortlist** at the same coverage. If it fails, the role moves to **skip**.

## Prepare real inputs

Check the employer’s listing and compare each requirement with the cited material yourself. The script trusts the supplied checks and links. It never fetches a job page, inspects a resume, contacts an employer or submits an application. Use short source references and keep private inputs out of version control.

| Field | How to fill it |
| --- | --- |
| `evidence` | Supply an array of claims with unique, case-sensitive `id`, single-line `claim`, `status` and a source locator in `source`. Only `verified` with a nonblank source earns credit. `inferred` and `unverified` earn none. |
| `jobs` | Supply an array of listings. Give each a `company`, `role`, direct public HTTPS `url`, stable `key` and `requirements` array. Use a domain name without credentials, signed links or a custom port. The script rejects common token parameters. Review the URL for private data before adding it. |
| `key` | Reuse the same key in the tracker. Prefer an employer and requisition ID such as `ats:orbit:21`. Keys match `[a-z0-9][a-z0-9_.:-]{0,127}` ignoring case. Output keys are lowercase. |
| `checked`, `open` | Use the date you checked the vacancy and a Boolean for whether it was open. Leave either absent or null when unknown. Use calendar dates in `YYYY-MM-DD`. |
| `gates` | Give each hard constraint a name and a value of `pass`, `fail` or `unknown`. Include every applicable constraint. Empty or missing gates prompt review. Set the separate job field `excluded` to true for an explicit exclusion. |
| `requirements` | Give each distinct `need` a positive integer `weight` (default 1), a Boolean `must` (default false) and an array of supporting `evidence` IDs (default empty). Include gaps. Use an empty array if you have yet to extract the requirements. |
| `tracked` | Optionally list job keys already in the tracker. A previously tracked job gets one audit row and stays out of the shortlist. |

## Read the decision

Each requirement earns its full weight once if any linked ID qualifies. Divide earned points by available points and round to the nearest whole percent, with halves rounded up. An empty list earns zero. There is no percentage cutoff.

| Priority | Verdict | Trigger |
| --- | --- | --- |
| 1 | `tracked` | An existing tracker key matches any copy. |
| 2 | `skip` | The vacancy is closed, explicitly excluded or fails any hard constraint. |
| 3 | `verify` | A gate is unresolved, listing status or check date is missing, the check is in the future or older than seven days, a must-have lacks proof, or there are no verified matches. |
| 4 | `shortlist` | The listing clears these checks. Review any remaining optional gaps before applying. |

Use `--max-age-days 0` for same-day checks. The default accepts a check exactly seven days old. Use `--json` to get a `rows` array ordered by shortlist, verify, skip and tracked, then by descending coverage and key. Each row gives the job key, company, role, URL, verdict, coverage, reasons, matched evidence IDs and unmet needs in `gaps`.

Copies sharing a key or normalized URL collapse to one decision, including indirect matches. Normalization removes common tracking parameters such as `utm_*` and `gh_src`, sorts the remaining query fields and retains job-specific IDs and hash routes. Conflicting copies keep the highest-priority verdict above, then the lowest coverage. Evidence never pools across copies. For an updated check, replace the previous input row.

Malformed input exits with code 2 and a diagnostic on standard error. Correct the indicated field before rerunning. Unknown fields, duplicate JSON properties, repeated needs and references to missing evidence IDs are errors.
