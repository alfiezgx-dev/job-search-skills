# Worked examples

Treat all people, organisations and figures below as fictional. Never import these details into a candidate’s record.

## One project, two target roles

**Candidate’s account**

> I was a service coordinator at Paper Comet Library. I reviewed expired holds, proposed sending a reminder one day before expiry and worked with our product manager on the two-branch pilot. The product manager approved the change. I briefed the director on the results. The team later rolled it out to all 12 branches. I think we saved 500 hours.

**Pilot log**

| Same two branches | Holds due | Uncollected at expiry |
| --- | ---: | ---: |
| Four weeks before pilot | 200 | 44 |
| Four weeks during pilot | 200 | 26 |

**Evidence for reuse**

```json
[
  {"id":"E1","claim":"As service coordinator, reviewed expired holds and proposed sending reminders one day before expiry in a two-branch pilot.","source":"Candidate account, pilot proposal","status":"verified"},
  {"id":"E2","claim":"Worked with the product manager on the pilot and briefed the director on results.","source":"Candidate account, collaboration and briefing","status":"verified"},
  {"id":"E3","claim":"At the two pilot branches, the share of holds expiring uncollected fell from 22% to 13% across two four-week periods.","source":"Pilot log, both rows, 44/200 and 26/200","status":"verified"},
  {"id":"E4","claim":"The team later expanded the reminders to 12 branches.","source":"Candidate account, rollout","status":"verified"},
  {"id":"E5","claim":"The team saved 500 hours.","source":"Candidate's tentative estimate, calculation unknown","status":"unverified"},
  {"id":"E6","claim":"Experience relevant to customer retention experiments.","source":"Interpretation of E1 and E3","status":"inferred"},
  {"id":"E7","claim":"The product manager approved the change.","source":"Candidate account, approval","status":"verified"}
]
```

**Service operations bullet**

- Proposed a reminder one day before pickup deadlines after reviewing expired library holds. At two pilot branches, the share of holds expiring uncollected fell from 22% to 13% over comparable four-week periods.

**Product operations bullet**

- Worked with the product manager on a two-branch reminder pilot and briefed the director on results. The team later expanded reminders to all 12 branches.

**Review notes**

- Link the first bullet to E1 and E3, and the second to E1, E2 and E4. Keep the title “Service Coordinator” in both versions.
- Highlight the ability to spot a missed customer action and propose a timed intervention. Treat customer retention as an adjacent problem. The pilot measured uncollected holds.
- The change is nine percentage points at two branches. A before-and-after comparison alone cannot establish causation. Leave out the savings estimate.

**After feedback**

> I actually picked the timing after comparing two options. The product manager approved whether the pilot went live.

Update the timing decision in E1 and clarify launch authority in E7. Revise the first sentence to “Compared two reminder schedules and chose a one-day notice for a two-branch library pilot.” Keep the rollout and its scope separate.

## No measured result

> I made a checklist for volunteer shift changes at the Moonseed Costume Swap. It showed which borrowed costumes still needed cleaning. Nobody tracked how much time it saved.

- **CV bullet** — Created a shift handover checklist showing volunteers which returned costumes still needed cleaning.
- **Transferable strength** — Making unfinished work visible across shifts. A rotation coordinator could apply this to equipment returns.
- **Useful follow-up** — “Who used the checklist, and what did they do differently once they had it?”
