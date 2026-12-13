# Compare applications with equal follow-up

Did one role family actually receive more interview invitations by day 21? Run the [fictional example](../examples/outcomes.json) from the repository root with Python 3.10+.

```sh
python3 skills/job-search/scripts/outcomes.py examples/outcomes.json --as-of 2024-04-01
```

Five applications have a recorded send or receipt. Four have had 21 days to receive an invitation. One draft and one uncertain attempt stay outside the submission count.

| Mid-level roles in GB | Interviews by day 21 | Pending at day 21 | Explicit rejections by day 21 | First interviews after day 21 |
| --- | --- | --- | --- | --- |
| Delivery | 1/2 | 1 | 0 | 0 |
| Operations | 0/2 | 1 | 1 | 1 |

**One day changes the story.** Operations received its first invitation on day 22. Rerun with `--window-days 22` and both families have one interview in two applications. The delivery interview was followed by an explicit rejection on day 27. The report preserves both facts. Neither comparison explains the employer's decision.

## Prepare private records

Keep real data outside the repository. Use a UTF-8 JSON object with one `applications` array. Use the same key across observations of a single opening.

```json
{
  "applications": [
    {
      "key": "demo-17", "family": "operations", "geography": "gb", "level": "mid",
      "events": [
        {"stage": "sent", "at": "2024-03-05"},
        {"stage": "confirmed", "at": "2024-03-06"}
      ]
    }
  ]
}
```

- **Key** follows the [ledger format](ledger.md). Keys are case insensitive. Duplicate keys fail validation. Merge observations and resolve aliases for reposted jobs before running the report.
- **Family, geography and level** each use 1–32 ASCII letters, hyphens or underscores, starting with a letter. The report displays these codes in lowercase. Choose public category names and label roles consistently before reviewing outcomes. Compare families only where geography and level match. Leave unclassified jobs aside and disclose gaps.
- **Events** contain only `stage` and `at` (YYYY-MM-DD). Record observations in the [ledger stage order](ledger.md), preserving entry order for ties. Use `prepared`, `uncertain`, `sent`, `confirmed`, `interview`, `offer`, `rejected` or `withdrawn`. Use the first concrete invitation date for an interview. A receipt must refer to this application. Classify a rejection only from explicit evidence. The script cannot verify these judgments.

### Use an existing ledger

For `--db`, omit the entire `events` field from every row in the JSON file. Keep the four other fields. Use an existing local ledger with matching keys.

```sh
python3 skills/job-search/scripts/outcomes.py ~/job-hunt/tags.json \
  --db ~/job-hunt/jobs.db --as-of 2024-04-01 --window-days 21 --json
```

The script opens the database read-only and selects only key, stage and date. A missing key in the database raises an error. The `untagged` count shows how many observed ledger keys were left out. Tag all relevant applications, including unanswered ones. The report omits keys and individual histories. Rare categories and small counts may still identify someone. Keep inputs and output private.

## Read the results

Use `--json` for structured output. The required `--as-of` date cannot be in the future. Observations after it are ignored. The window defaults to 21 days and must be a positive integer.

- **Stats** cover all tagged keys observed by the review date. Drafts and uncertain attempts are separate. A later milestone with no observed send or receipt counts under `missing_start` and its own milestone. It cannot establish an application date.
- **Groups** split submissions by geography and level. A matched group needs at least two families with mature submissions. Each submission starts on the first observed send or employer receipt, whichever came first. If only the receipt is known, the true wait may be longer. Further receipts never restart the clock.
- **Maturity** requires the full window to elapse, even for early successes and rejections. Day zero and the last day both count. Each family reports interviews divided by all mature submissions, including pending and withdrawn applications. No mature submissions gives a null rate. A second interview round never counts as a new application.
- **Pending** means no interview, offer, rejection or withdrawal recorded by the relevant cutoff. In stats the cutoff is the review date. In family rows it is the window end. A late first invitation stays pending at the window end and also counts in `later_interview`. That separate count has unequal extra follow-up. Avoid comparing it as a rate. Milestone counts can overlap.
- **Uncertainty** appears as a 95% Wilson interval in each nonempty family. The small-sample warning below ten is a reminder, never a reliability threshold. Intervals assume independent observations and do not correct for employer clustering, referrals, missing replies or changes in hiring conditions.

## Choose a next test

Write down one question before the next batch. For example, does leading with a verified delivery outcome change responses compared with leading with a verified process improvement? Alternate the two truthful openings across similar roles in one geography, level and family. Keep the application channel consistent. Record the version actually sent in the private ledger. Never send duplicate applications for a test.

Review the same window and account for every submission, including silence. This report groups by role family only. Review version labels separately. Treat observed differences as questions to investigate. Never infer a rejection reason, forecast interview odds or embellish a contribution.
