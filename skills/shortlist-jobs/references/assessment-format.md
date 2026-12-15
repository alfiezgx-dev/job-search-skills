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
    {"id":"C2","kind":"core","need":"Lead object-handling sessions","basis":"Duties 2. Guide school groups as they handle objects."},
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
  {"id":"C2","match":"missing","evidence":[],"why":"No object-handling session shown."},
  {"id":"H1","match":"transfer","evidence":["E2"],"why":"Attended a first aid workshop. Certification and validity remain unconfirmed."}
]
```

Use `direct` only when verified facts support the entire criterion. Use `transfer` for a supported analogy with a material difference. Use `missing` with an empty array when evidence is absent or unverified. Reserve `conflict` for a verified fact contradicting a hard condition. Every other nonempty link also requires verified, sourced evidence. Never infer a conflict from silence.

Run `python3 scripts/assessment.py assess assessment.json`. Check the reported hash against the copy kept separately. The script checks structure and references. Review source meaning and gate decisions yourself.

## Keep a secondary option

First ask what the person would spend most of the week doing, what they would personally have to deliver and which decisions they want more practice making. Use `adjacent` when the work is welcome but takes them away from that goal. A strong match on one visible task alone does not establish priority.

Some candidates want to apply despite a specific gap in day-to-day experience. Keep the original criteria and mark the gap `missing`. Do not turn a missing responsibility into proof or contact an employer to fill it. If they welcome the trade-off, record a private `secondary` object alongside `matches`. Use existing preferences or an explicit correction. Never ask the candidate to format it. For example, a coordinator can resolve double bookings but has never led a session handling museum objects.

```json
{
  "anchor": "C1",
  "gaps": ["C2"],
  "reason": "The candidate is open to occasional teaching and has resolved booking conflicts.",
  "revisit": "Prioritise if the museum confirms that educators lead the sessions and the coordinator owns scheduling."
}
```

The example still returns `verify` while the first aid certificate (H1) is unconfirmed. Once a valid certificate is directly supported and all other checks pass, the secondary case above allows `review` with C2 still missing.

- Cite one directly demonstrated **core** outcome as `anchor`. Use the exact IDs of **all missing core duties** in `gaps`. List each once. Use an empty list for a personal downgrade with no missing core work. Cite only the claims needed for that result and include each in the CV. Keep both explanations in private notes. If the evidence changes, reassess the case.
- Honour every mandatory condition, including required experience or the ability to perform a task independently on day one. If the posting is unclear about a prerequisite, verify it. Never recast a prerequisite as routine work to clear a hold. A missing example of applying a method in a particular setting can be acceptable when the employer welcomes other backgrounds.
- Require a defensible application using existing evidence. Testing a simulated failure can establish test design. It cannot establish production integration. If most of the job is implementation and the candidate wants product decisions, retain it as secondary only if they welcome the implementation work. Never count unrelated keywords as an anchor.

## What the person would practise

Use the optional `development` field alongside `matches` when the candidate identifies a responsibility to practise regularly. Derive it from their own words. Leave it out if they have no such goal. Never infer ambition from their strongest skill, a recent rejection or a job title.

```json
{
  "practice": "Handling clashes between school visits",
  "responsibility": "decide",
  "importance": "preference",
  "duties": [
    {"id":"C1","responsibility":"unknown","frequency":"unknown","basis":"Duties 1 mentions rebooking. It leaves authority and frequency open."}
  ],
  "tradeoff": "I would still consider this role for the time spent teaching.",
  "question": "When two groups needed the same room last month, who chose which visit to move?"
}
```

- **Identify the work first.** Pick one specific activity. Search for teams that do it, including teams outside the candidate's last industry. Keep the same `practice`, `responsibility` and `importance` across a batch. When the person changes direction, remap the relevant duties for every role. Keep employer criteria and past evidence fixed unless new facts change them.
- **Check the verb.** Choose `decide` for making the choice, `recommend` for advising someone else, or `deliver` for doing the work hands-on. Treat these as distinct preferences of equal value. Use `required` only for an explicit deal breaker. Use `preference` when the person would consider the trade-off. Keep refusals and unresolved willingness separate.
- **Show the evidence.** Cite each relevant frozen `core` or `important` ID once. Split independent tasks before freezing. Use `regular` for recurring work, `occasional` for occasional involvement, and `unknown` for unclear frequency or responsibility. Mark a different responsibility only when the source establishes the difference. A role using a tool might say nothing about who can change it. With no relevant duty, send `duties: []`. Never cite a prerequisite, attractive title or generic company claim. Record the cost of choosing the job and a concrete question that could change the decision.
- **Read the result.** `development.status` is `aligned` when at least one duty offers the requested responsibility regularly. A confirmed mismatch or occasional exposure limits that duty. If none align and any remain plausible but unconfirmed, or the description is silent, return `unknown`. Otherwise return `limited`. Review the status by ID in `development.duties`. The engine checks the supplied mapping. The assistant must verify its meaning.
- **Make a decision.** For a preference, limited or unknown practice caps an otherwise viable role at secondary. For a requirement, limited gives `skip` and unknown needs verification. No match can lift an existing restriction or supply missing experience. For the example above, a confirmed first aid certificate would still leave authority open. A regular right to choose the new slot would resolve that question.
- **Explain the choice.** Give the strongest past result, the work the person would get to repeat, what they would give up and one fact that could reverse the ranking. Recheck when they learn who actually does the work. Never promise career progression or add a learning goal to CV evidence.

## Read the result

- Read `work` by requirement ID. For core outcomes only, `fit` is `direct` if all have direct evidence, `transfer` if all have support and some rely on analogies, `incomplete` if some lack evidence, and `unsupported` if none have support. `gaps` lists transferable and missing core or important work to investigate. Explain the remaining difference in ordinary language. Keep preferences separate.
- Read `eligibility` solely against explicit employer conditions. Any conflict gives `fail`. A missing or transferable qualification leaves it `unknown` even with excellent work evidence. All directly supported gives `pass`. No listed hard conditions gives `none`.
- Read `action` before assigning time. A failed gate, hard conflict, confirmed conflict with required practice or outside goal gives `skip`. Otherwise existing history gives `tracked`. Unconfirmed required practice, eligibility, goal relevance, history, gates or listing status gives `verify`. Preserve unresolved checks even on tracked rows.
- Missing core work normally gives `verify`. Only a current secondary case can retain it for review, with `fit` still `incomplete`. An unsupported anchor or changed gap list needs verification. If every core outcome relies on analogy and every listed important duty lacks evidence, verify first.
- Only `review` has a `priority`. A target role with direct core evidence and no missing core work defaults to `primary`. Adjacent work, wholly transferable cases and accepted secondary cases are `secondary`. Check the development limit above. Inspect `priority_basis` and the underlying evidence. Review is a prompt for human comparison. Recheck the live posting and all constraints before recommending an application.
