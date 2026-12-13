# Keep an application ledger

Use the same job key from shortlist through outcome. The ledger runs locally with Python 3.10+ and its standard library. It records observations you supply. It never submits applications, reads an inbox, verifies the original source or schedules reminders.

## Try a fictional application

From the repository root, run this example in a fresh temporary directory. For real records, set `db` to a private file outside the repository and reuse that path.

```sh
ledger=skills/track-applications/scripts/ledger.py
db="$(mktemp -d)/demo.sqlite3"

python3 "$ledger" --db "$db" add demo-17 prepared \
  --company Example --role Analyst --material cv-v2 --at 2024-03-04
python3 "$ledger" --db "$db" add demo-17 sent \
  --proof "sent folder: application sent" --at 2024-03-05
python3 "$ledger" --db "$db" add demo-17 confirmed \
  --proof "email: receipt" --at 2024-03-06 --due 2024-03-13

python3 "$ledger" --db "$db" report
python3 "$ledger" --db "$db" report --json
python3 "$ledger" --db "$db" history demo-17
```

The report shows one application, one observed send and one confirmation. The private history shows all three events.

## Choose the stage from evidence

A click alone cannot establish a send or receipt. After a timeout, log `uncertain` and check the employer portal or inbox before retrying. After an outbound message, wait for an explicit acknowledgment before adding `confirmed`. Silence alone cannot establish a rejection.

Use a short `source: observation` label. For example, use `email: receipt` only after reading a receipt tied to that role. The script checks the source and label against the stage. It cannot tell whether a claim is true.

| Stage | Example `--proof` | What to check |
| --- | --- | --- |
| `prepared` | Optional, e.g. `local: draft ready` | Materials are ready. |
| `uncertain` | `portal: timeout after submit` | The outcome of an attempt is unclear. |
| `sent` | `sent folder: application sent` | There is a record of an outbound submission. |
| `confirmed` | `portal: application received` | The employer or its system acknowledges receipt. |
| `interview` | `recruiter: interview invitation` | There is an invitation or a scheduled or completed interview. |
| `offer` | `email: offer` | The employer extended an offer. |
| `rejected` | `email: rejected` | The employer communicated a rejection. |
| `withdrawn` | `user: withdrawn` | The applicant actually withdrew. |

Use the examples as written or follow the accepted values printed on a validation error. A distinct observation of the same type can take a short, non-sensitive suffix such as `recruiter: interview invitation #round2`. Use a local label in place of any real receipt code.

## How updates work

- **Identity.** Supply `--company` and `--role` on first use. Each key is case insensitive and starts with an ASCII letter or digit. The remaining characters may also include `.`, `_`, `:` and `-`. Maximum length is 128. Different requisitions at the same company need different keys. The ledger cannot detect a duplicate saved under a different key.
- **Dates.** `--at` defaults to the local calendar date and cannot be in the future. For the next action, use `--due YYYY-MM-DD` on or after the event date. The newest event sets the follow-up date. Omitting it clears any previous date. Closed applications cannot have follow-ups.
- **History.** Start at any evidenced stage. Skip unobserved stages. Older evidence can be added if the full timeline still moves forward in the table above. Same-day events follow entry order. Rejection and withdrawal close the application.
- **Retries.** Replaying a stage and the same normalized proof for a key leaves history unchanged, even with a different date. For prepared drafts, the material label also distinguishes versions. Retrying an event cannot edit its date, material or follow-up. New evidence creates a new event. The CLI has no edit or delete command.
- **Materials.** Use a short version label such as `cv-v2`. The report carries forward the latest supplied label. History preserves each original entry.

## Read the dashboard

`report` lists the nearest follow-ups first. An asterisk marks a date due today or earlier. `report --json` returns `rows` and `stats`. Each row gives the current stage, event date, due date, latest material label and milestone flags. `history KEY` returns the dated observations for one key, including proof.

| Count | Meaning |
| --- | --- |
| `applications` | All distinct keys, including drafts. |
| `prepared`, `uncertain` | Current stage only. |
| `submitted` | Distinct keys with a send, a confirmation or both. |
| `sent`, `confirmed`, `interview`, `offer`, `rejected`, `withdrawn` | Distinct keys with that observation anywhere in history. |
| `due_now` | Keys with a current follow-up due today or earlier. |

Milestones overlap. An interview followed by a rejection counts once in each column. A receipt without an observed outbound send counts under `confirmed` and `submitted`. An interview alone contributes only to the interview milestone.

## Privacy

The SQLite file is unencrypted. Keep the file, backups and reports private. On POSIX systems new database files use owner-only permissions. Existing file permissions stay unchanged. The command line can appear in shell history and process listings. Omit names of contacts, email addresses, phone numbers, personal file paths, links, secrets, message bodies and real receipt identifiers. The input checks catch only some common patterns. Review each label before recording it.
