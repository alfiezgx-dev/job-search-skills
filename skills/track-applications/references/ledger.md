# A private application ledger

Run the following from this skill directory using Python 3.10+. Choose a private local path outside the repository. Use synthetic inputs only when trying the example. The database is ordinary SQLite, unencrypted. Pass neutral source labels. Omit private URLs, personal details and full messages.

```sh
DB="$HOME/.job-hunt/example.sqlite3"
python3 scripts/ledger.py --db "$DB" add demo:orchid:17 prepared --company "Orchid" --role "Service Lead" --material cv-v1
python3 scripts/ledger.py --db "$DB" add demo:orchid:17 uncertain --proof "portal: timeout"
python3 scripts/ledger.py --db "$DB" add demo:orchid:17 confirmed --proof "email: receipt"
python3 scripts/ledger.py --db "$DB" history demo:orchid:17
python3 scripts/ledger.py --db "$DB" report --json
```

For a first observation, supply company and role even if the first stage is a later milestone. Keep keys stable, e.g. `ats:company:123`. Use `--at YYYY-MM-DD` for a past observation and `--due YYYY-MM-DD` for an agreed next action. New events replace the current due date. The evidence label describes an observation you checked. The command cannot authenticate it.

| Stage | Example proof | Meaning |
| --- | --- | --- |
| prepared | optional | A reviewable packet exists |
| uncertain | `portal: timeout` | Check before retrying |
| sent | `sent folder: application sent` | Actual outgoing application only |
| confirmed | `portal: application received` or `email: receipt` | Success page or employer receipt |
| interview | `recruiter: interview invitation` | Explicit interview step |
| offer | `email: offer` | Explicit offer |
| rejected | `email: rejected` | Decision on this exact job |
| withdrawn | `portal: withdrawn` | Confirmed withdrawal |

Observe actual events. Never backfill invented intermediate stages. Count distinct keys. A role that received both a portal confirmation and an email receipt counts once. A later rejection changes its current stage without erasing historic confirmation. Review ambiguous matches privately instead of guessing.

For a minimal manual fallback, keep one private row per observation with key, company, role, event date, stage, redacted proof, material version and next action date. Use the latest event for the current stage. Count distinct keys per milestone, never the number of rows.
