# Which choices survive a closer reading?

After checking vacancy identity and prior attempts, run this private diagnostic on the same list of [frozen assessments](assessment-format.md) used for the batch review. Compare the most promising choices before allocating preparation time. Use only the parts needed for the request.

```sh
python3 scripts/stress.py assessments.json
python3 scripts/stress.py assessments.json --review review.json
```

## Read the automatic checks

Keep each job's original action and priority. Keep every hold from the rest of the workflow too. This tool cannot see a pay floor, deadline or access constraint omitted from the assessments. Resolve duplicates and include the latest checks before running it.

- Compare the IDs in `core.direct` with the work that would dominate a typical week. When the desired recurring duty has no direct example, `practice-without-direct-proof` identifies a potential learning opportunity. Find a credible analogy and its limit.
- Read `hypothetical_changes` only as independent challenges. Each starts from the original data and reruns the assessment. The output lists changes to the action or priority. A held, excluded or tracked role has no simulated reversals.
- For `core-analogy`, treat all direct core matches citing one statement as transferable. IDs here refer to evidence. Repeated statements differing only in case or spacing are grouped. The test assumes each part of a bundle could matter. Check whether another example independently proves the outcome. Paraphrases of one episode can conceal dependence.
- For `authority-unclear`, treat responsibility for one regularly aligned duty as unknown. For `qualification-unconfirmed`, challenge one directly supported mandatory condition. IDs here refer to requirements. An essential credential naturally changes the decision under this test. Inspect disputed thresholds first. A reversal alone says nothing about whether the fact is true.

## Add judgement where it matters

Optionally prepare a second private array for some or all jobs. Copy the current key and full SHA-256 from each assessment. Both lists in each entry are optional. Here is one fictional entry.

```json
[
  {
    "key": "museum:visits:42",
    "sha256": "REPLACE_WITH_FROZEN_DIGEST",
    "defining": [
      {"id": "C1", "scope": "wider", "basis": "Duty 1 gives final responsibility for three sites. The log shows one site."}
    ],
    "checks": [
      {"check": "hard:H1", "fact": "certificate", "ask": "Is the same first aid certificate current for the required start date?"}
    ]
  }
]
```

Identify the defining outcomes from the posting before comparing evidence. Use only frozen core IDs. Compare decision rights, scale, consequences and ownership using both sources. Use `comparable`, `wider` for greater employer scope, `different` or `unknown`. Titles alone cannot establish seniority. A missing scope review appears as null. Refresh the comparison after any change to the evidence or conditions, even when the posting digest stays the same.

For roles awaiting verification, map only unresolved `hard:ID` or `gate:name` entries from the first run. Share a fact ID and identical question only if a single answer really resolves the same check across jobs. Keep employer-specific permissions and distinct dates separate. Inspect `questions` in order of jobs where that fact is the sole recorded check, then jobs with other checks remaining. No answer is assumed. Reassess after actual confirmation.

Report one material reversal or shared check, its source and what would change the plan. Compare alternatives on the same terms. Do not count flags as penalties or treat these tests as a prediction of employer response.
