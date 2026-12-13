# Which question could change the shortlist?

A useful question can remove a specific obstacle to applying. It can also reveal that several applications depend on the same piece of evidence. Use the existing [screening data](shortlist.md) to check both before spending time on a rewrite.

## Try it offline

In the [fictional search](../examples/search.json), Hatch Studio needs evidence of labour savings. The candidate has a tentative estimate. Save this as `plan.json` in the repository root.

```json
{
  "questions": [
    {
      "id": "Q1",
      "claim": "E5",
      "ask": "What records show the time saved per reminder and the number of reminders?"
    }
  ]
}
```

Run with Python 3.10 or later.

```sh
python3 skills/job-search/scripts/leverage.py examples/search.json plan.json --as-of 2026-04-20
```

| Check | Result | Next step |
| --- | --- | --- |
| Current shortlist | Kite Index and Lumen Desk | Review both roles. |
| If the records support E5 | Hatch Studio could join them. | Check the calculation, period and units before using the figure. |
| If E2 is withdrawn | Both current roles lose required evidence. | Confirm who briefed the director. Correct the account if needed. |

The script reads local inputs and prints the report. It never changes evidence or verifies an answer. Keep an unsupported estimate out of your CV. If you find a defensible figure, update the claim, source and status in your private search file, review which requirements it supports and run the shortlist again.

## Make your own plan

Use up to 32 questions. Give each a unique, case-sensitive `id`, a single-line `ask` and the ID of an existing `unverified` claim in `claim`. A claim can appear once. You can use an empty array to check dependencies alone. A blank or absent source earns no credit in any scenario. Keep private questions outside the repository.

Each scenario changes only the specified evidence status for that calculation. The regular seven-day listing check, hard constraints, exclusions and tracker still apply. Duplicate listings must each qualify on their own. The original decision's job key identifies the group throughout, even if a different ad becomes the least supported copy.

## Read the JSON

Append `--json` to see every comparison. `baseline` lists the actual shortlisted keys as of the given date. The other results are under `hypothetical`.

| Field | Meaning |
| --- | --- |
| `questions` | Each question's `gain` counts distinct additions in `new_jobs` if its claim holds. A higher score for an already eligible job adds zero. |
| `pairs` | Every unordered pair, up to 496 combinations. `joint_only` lists roles that need both answers together. A role helped by either answer counts once. |
| `best` | The single question or pair that adds the most roles. Ties favour fewer questions, then alphabetical ID order. A value of `null` means no addition is possible in one or two questions. |
| `withdrawals` | For each verified claim whose removal would cost a current role, `loss` counts the affected keys in `lost_jobs`. Each removal is tested independently. |

For example, one job might require both a budget and a delivery date. Proving either alone adds zero jobs. Proving both adds one, which appears in `joint_only`. The ranking does not estimate how likely an answer is to check out, how long the research will take or how likely an employer is to respond.

## Replay all twelve roles

[Explore the example](https://alfiezgx-dev.github.io/job-search-skills/decisions.html) or compare the full JSON output locally. The first question alone affects three roles, the second affects one and the pair affects five. A fourth issue, whether the candidate really proposed the design, can put both current options on hold.

```sh
python3 skills/job-search/scripts/leverage.py examples/portfolio.json examples/questions.json --as-of 2026-04-20 --json
```

## Audit a correction without exposing a CV

Run the following commands from the repository root in a fresh private workspace. They use fictional input only. Set `folder` to an empty private directory, or use the temporary directory below on macOS and Linux.

```sh
folder="$(mktemp -d)"
proof=skills/job-search/scripts/proof.py
python3 "$proof" index examples/search.json examples/packet.json examples/support.json \
  --version cv-v1 --out "$folder/first.json"
python3 "$proof" check examples/search.json "$folder/first.json" --packet examples/packet.json
```

Copy `examples/search.json` into that private directory and change E3 to unverified there. Run the check with the edited copy as the first argument. The output flags four places where the pilot results affect the story, including the interview question. The [support map](../examples/support.json) explains each dependency. A review returns exit code 1. A mapping records someone's judgment about which facts support a passage. The tool detects changes but cannot judge the truth of that link. See [the full guide](../skills/job-search/references/proof.md) before using personal files.
