# Compare the work and the qualifications separately

Use this optional check for one posting at a time. Prepare the UTF-8 files privately. Keep the existing [screening input](format.md) separate. Run the commands from this skill directory. If working in prose, use the same two passes.

## 1. Fix the criteria from the posting

Before matching the CV, read the official description and save the employer object alone in `employer.json`. If you already know the CV, use a fresh reading of the posting alone and disclose the limits of independence. Include every material criterion, its source section or a short excerpt, and at least one core outcome. The example is fictional.

```json
{
  "key":"museum:visits:42", "company":"Fictional Orchard Museum",
  "role":"School Visits Coordinator", "url":"https://jobs.example.org/museum/42",
  "requirements":[
    {"id":"C1","kind":"core","need":"Resolve group booking clashes","basis":"Duties 1. Rebook visiting classes when rooms clash."},
    {"id":"H1","kind":"hard","need":"Hold a current first aid certificate","basis":"Essential qualifications. Certificate valid at start."}
  ]
}
```

- Use `core` for the outcomes the hire owns and `important` for other substantive work. Use `hard` for explicit mandatory conditions and `preference` for desirable extras. Distinguish doing the work from a separately required credential.
- Keep independent conditions separate. Keep employer-accepted alternatives together as a single test. Record exact thresholds, dates, locations and exceptions. Avoid inflating the count with repeated wording. Flag ambiguous wording for verification.
- Run `python3 scripts/assessment.py freeze employer.json`. Save the printed SHA-256 separately with the posting and review date. Reuse it across candidates or corrections. If the posting changes, preserve both versions and identify the change. The hash detects edits against the saved value. It cannot prove chronology, completeness or an independent reading.

## 2. Compare the candidate evidence

Build `assessment.json` with `employer` set to the saved object and `sha256` set to its original digest. Add these fields at the same level.

| Field | How to record it |
| --- | --- |
| `goal`, `relevance` | Describe the person's desired work and classify the role in that market as `target`, `adjacent`, `outside` or `unknown`. Use “Unspecified” and `unknown` if necessary. |
| `history` | Use `new`, `tracked` or `unknown` after reconciling prior attempts and reposts. |
| `gates` | Map each personal constraint and the reserved `listing` check to `pass`, `unknown` or `fail`. Set `listing` to `pass` only after a current official open-status and date check. Mark stale or unavailable listings `unknown` and closed listings `fail`. Keep dated sources privately. |
| `evidence` | Reuse the [screening evidence](format.md) array. Cite a specific sourced claim for each link. |
| `matches` | Supply one object per requirement, including gaps. Use the same `id`, a `match`, an array of `evidence` IDs and a short `why` describing ownership, scope and limits. |

```json
[
  {"id":"C1","match":"direct","evidence":["E1"],"why":"Rescheduled overlapping class bookings at the library."},
  {"id":"H1","match":"transfer","evidence":["E2"],"why":"Attended a first aid workshop. Certification and validity remain unconfirmed."}
]
```

Use `direct` only when verified facts support the entire criterion. Use `transfer` for a supported analogy with a material difference. Use `missing` with an empty array when evidence is absent or unverified. Reserve `conflict` for a verified fact contradicting a hard condition. Every other nonempty link also requires verified, sourced evidence. Never infer a conflict from silence.

Run `python3 scripts/assessment.py assess assessment.json`. Check the reported hash against the copy kept separately. The script checks structure and references. Review source meaning and gate decisions yourself.

## Read the result

- Read `work` by requirement ID. For core outcomes only, `fit` is `direct` if all have direct evidence, `transfer` if all have support and some rely on analogies, `incomplete` if some lack evidence, and `unsupported` if none have support. `gaps` lists transferable and missing core or important work to investigate. Explain the remaining difference in ordinary language. Keep preferences separate.
- Read `eligibility` solely against explicit employer conditions. Any conflict gives `fail`. A missing or transferable qualification leaves it `unknown` even with excellent work evidence. All directly supported gives `pass`. No listed hard conditions gives `none`.
- Read `action` last. A failed gate, hard conflict or outside goal gives `skip`. Otherwise existing history gives `tracked`. Unknown eligibility, goal relevance, history or gates, an absent listing check, or any missing core outcome gives `verify`. Preserve unresolved checks even on tracked rows.
- Treat `review` as a prompt for human comparison. If every core outcome relies on analogy and every listed important duty lacks evidence, keep the role in `verify` and ask for an example. Review requires direct or transferable support for every core outcome, all listed hard conditions met, a current listing check, all supplied constraints passing, a relevant goal and new history. Check for omitted constraints and weak analogies. Recheck the live posting and follow the posting review steps in the main skill before recommending an application.
