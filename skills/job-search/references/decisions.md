# Find a question worth asking across several jobs

Start with the candidate's actual goals. Compare only roles they would seriously consider. First test the desired work and the demand hypothesis with [the discovery conversation](discovery.md). Do not mix employers they ruled out into a target count. A large number of similar jobs can otherwise make a weak direction look attractive.

## See the decision behind the title

For each promising team, write a three-line case.

1. **The bottleneck.** Which constraint is expensive right now? Use one dated source such as a deployment, user case, hiring brief or annual report. Label marketing claims. Funding and buzzwords cannot establish adoption.
2. **The hire's decision.** Which trade-off would this individual own? Cite the job description. Look for an output with consequences, such as a launch criterion, schedule, allocation or exception rule. Flag advisory, account-management and engineering requirements separately.
3. **The candidate's proof.** Name an analogous decision from a verified claim, the method and its measured scope. Name the strongest counterexample. Predict a specific interview objection and how the person can answer honestly. If only a keyword matches, look elsewhere.

Write at least one search query about the underlying problem without the current job title and one using an adjacent title. Prefer a relevant problem in an unfamiliar industry over a familiar title that lacks the desired decision. Surface a promising team with no verified vacancy separately.

## Check what would change

In a private workspace create the [screening input](format.md) yourself. Record both current and future constraints as supplied by the candidate, including unknowns. Keep uncertain personal contributions distinct from known team results. Mark a plausible but unresolved statement as unverified, citing the exact context that raised the question. Do not create claims from an employer's wish list. Keep hypothetical statements out of all application copy.

Build a small plan like the following. E8 must already be an unverified claim in the search file. Supply one question for each distinct unresolved claim, up to 32. A question may have a negative answer.

```json
{"questions":[{"id":"Q1","claim":"E8","ask":"Who delivered the training, and what did you personally do?"}]}
```

From this skill folder run the checks with the actual review date.

```sh
python3 scripts/shortlist.py SEARCH.json --as-of YYYY-MM-DD --json
python3 scripts/leverage.py SEARCH.json PLAN.json --as-of YYYY-MM-DD --json
```

The baseline contains the actual shortlist. The hypothetical block reports additional distinct jobs for each supported answer and for each pair. A pair's joint_only keys require both. The withdrawals list tests which current jobs would lose essential support if one claim were retracted. Other constraints remain fixed. A missing source stays missing. The tool cannot estimate which questions a person can answer, whether the links are valid or whether a recruiter will respond.

- Show one short decision before asking anything. Give the candidate their current options, the highest-value question and why it matters. Ask at most two questions at once, neutrally, including “none” as an acceptable answer. Resolve a serious contradiction first even if it affects fewer roles.
- Choose a pair when a priority role requires both facts. If one question alone changes the same jobs, ask only that one. If nothing changes, avoid unnecessary prompts. Check employer-side constraints independently where possible.
- Name all counts as conditional. Do not show the potential gain as pressure to agree. Do not edit the evidence bank based on a scenario. When someone answers, update the claim to the exact facts given, including corrections and sources. Revisit every requirement that cites it and rescreen.
- Run the same reasoning in prose if tools are unavailable. State what was checked, and avoid an exhaustive claim for a partial comparison.

## Rehearse the fragile part

Take the most consequential claim from withdrawals. Build a three-turn interview drill. Start with a question on personal ownership, then ask for the baseline, denominator or alternative explanation. Finish with a transfer question about the target employer. Give a defensible 45-second outline and a clear statement of the limit. Do not generate details to fill gaps or imply an employer asked these questions.

If the story does not survive the drill, narrow the claim. Use the packet indexes to locate the exact passages to revisit. Preserve sent versions. Keep other accomplishments intact.
