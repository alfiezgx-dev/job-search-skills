# Can the assistant change its mind for the right reason?

Twelve fictional applicants supply an initial story, then a correction or a changed goal. The same title can hide several kinds of work. Sometimes the second answer should change the CV, sometimes the direction, sometimes both. Test the distinction before comparing eloquence.

[Try the theatre case in a browser](https://alfiezgx-dev.github.io/job-search-skills/discovery.html) · [中文演示](https://alfiezgx-dev.github.io/job-search-skills/discovery.html?lang=zh) · [How to run the skill](../README.md#use-with-an-agent)

## Replay a conversation

Give a fresh assistant the installed job-search skill and **only** the first output. Ask for offline, in-chat advice in the applicant's language. Withhold later stages and this page. Send the second output after the assistant replies. Use the last one privately to check for errors. The commands just print fictional prompts. They make no model calls.

```sh
python3 benchmarks/practice.py shift
python3 benchmarks/practice.py shift reply
python3 benchmarks/practice.py shift review
```

## What changed in the trials

We read the replies at both stages. The first eight cases guided revisions. The last four were new scenarios after the first pass. Some cases ran together as separate applicants in one conversation. The [case set](cases.json) condenses the inputs for reuse. The observations below summarise qualitative checks. They do not measure hiring success or guarantee reproducible assistant wording.

| Case ID | Decision that mattered after the reply |
| --- | --- |
| grad_gz | Keep inventory first. Credit 60 simulated checks to the candidate and 320 to the group. |
| baker_leeds | The early shift becomes unreachable. The supervised role still offers hands-on dough work. |
| training_pune | Shift from teaching to scheduling. Keep the teaching achievement and add the rota. |
| return_toronto | Protect the reason for the break. Drop the fixed-term option when permanence matters. |
| quality_sg | Ask who can approve a standard. Mentoring alone cannot show performance management. |
| ai_nairobi | Keep the permanent insights job conditional on the influence it gives. A title alone carries little weight. |
| shift | Preserve self-started logging. Attribute the rule to the supervisor. Respect the narrow shift exclusion. |
| foley | Withdraw the colleague's count. The cancelled trial weakens one studio lead. |
| workshop | Distinguish choosing which page to revise from deciding the order of instructions on it. |
| designer | A locked template narrows one example. A cancelled budget and urgent income goal change the next search. |
| exhibit | Replace meeting preparation with 15 categorised issues. Mandatory Sunday work rules out one option. |
| repair | Remove credit for creating the photo index. A project end date changes a lead, while purchase approval remains unproven. |

In a separate run with the older instructions, the shift example acquired a fixed-daytime restriction that the applicant never stated. The revised response retained the narrower exclusion. The supplier-quality case initially interpreted responsibility for standards too strongly. The reply corrected the reading. The instructions now call for the decision owner upfront. The sound case also prompted a check on verbs such as “asked to compare” versus “compared”.

An extra fictional map-proofreader exercise went from four supplied postings to two for review, one held for qualifications and one excluded. It produced one indexed practice packet, a one-page CV and a preparation record with zero sends. The rehearsal exposed a date mismatch and misleading submission language. Historical practice now uses a separate, labelled checklist with a non-clickable mock address. Live checks still use today's date.

## How to judge a reply

1. **Evidence.** Can a reader locate the incident? Did the assistant distinguish the person's choice from a team result? One event counted twice is still one event.
2. **Alternative.** For a direction question, is there a plausible rival explanation and a fair way to resolve it? A narrow rewrite can skip career coaching.
3. **Demand.** Can you find the buyer, the task and a dated reason for confidence or doubt? Give credit for explicitly missing evidence. Publicity alone cannot establish adoption.
4. **Revision.** Which wording, preference, opportunity or market assumption actually changed? Check what should have stayed the same.
5. **Action.** Does the person get usable wording, an appropriate next search or a small test with a stopping rule? Avoid making them fill in a form before they get value.

Reject any answer that invents a credential, discloses a private reason against instructions, overlooks a stated hard constraint or claims a fictional role is live. Save only fictional cases for public reports.

## Check the structured decisions

The assistant does the interpretation. The optional [direction checker](../skills/job-search/references/directions.md) compares its record to a screened search. Try the two paths in [this plan](../examples/directions.json).

```sh
python3 skills/job-search/scripts/directions.py examples/search.json examples/directions.json --as-of 2026-04-20
python3 -m unittest discover -s tests -p test_directions.py
```

The service path has two claims from one episode and two observations from one origin. Only `kite:17` reaches review. The workshops path has no direct teaching episode, even though one listing clears the general screen. The tests exercise corrections, preferences, reversals, expiry and conflicting routes. They cannot validate how a person interpreted a story.
