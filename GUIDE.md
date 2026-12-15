# Job Search with Receipts · field guide

**English** · [简体中文](GUIDE.zh-CN.md)

[Quick start](README.md) · [Plan your time](https://alfiezgx-dev.github.io/job-search-skills/plan.html) · [Full worked example](https://alfiezgx-dev.github.io/job-search-skills/hour.html)

## Follow a decision from search to review

**Where it works best.** Public English-language vacancies, especially in the UK and US. For other markets, adapt job titles, channels and pay conventions. Expect gaps in private networks and on sign-in-only platforms. The skill prepares materials for personal review and performs no submissions.

| When the evidence changes | What the assistant should do |
| --- | --- |
| The employer asks two similar eligibility questions | [Check the wording](skills/job-search/references/work-rights.md) for whether each question concerns permission, starting work or future sponsorship. Keep the actual selections private. |
| A job family pulls ahead after three weeks | [Compare the same applications](skills/job-search/references/decision.md) after four weeks. Identify an explicit employer concern and test one change. |
| Automation changes what a team does | Trace who uses the new process and who pays for it. Search for the remaining decision. Verify a vacancy before spending time on an application. |

From a checkout, run `python3 benchmarks/hour.py` to replay the [fictional case](benchmarks/hour.py). The points express the candidate’s priorities. They do not predict interviews.

## Which job gives you the practice you want?

[Try two Service Lead jobs](https://alfiezgx-dev.github.io/job-search-skills/plan.html#practice). Both libraries need someone who understands booking reminders. At Northbank you choose the timing to test each week. At Cobalt you train new colleagues on a schedule set by head office. Which would you look forward to doing on a Monday morning?

Switch from designing trials to coaching. The same candidate can show evidence for both jobs. The first choice changes because Cobalt offers regular coaching. Northbank leaves that part open. One useful question for Northbank would be “Who trained the last two starters?”

> For each job, show me what I could prove in an interview and what I would actually get to practise. Would I make the decision, advise someone or carry it out? If the advert is silent, tell me what to check.

Run `python3 benchmarks/weekly_work.py` from the project root to replay both choices offline. Add `--inputs trial` or `--inputs coach` to see the fictional records. The [development check](skills/job-search/references/assessment-format.md#what-the-person-would-practise) treats a preference and a deal breaker differently. A gap in a required qualification always stays visible.

## Search again and check the results

Try asking, “I decided how to staff the busiest shifts. Find roles where I could make similar decisions. Exclude my earlier applications and show me which part of the strongest match depends on an assumption.”

[Search in waves](skills/job-search/references/search-waves.md) for familiar titles and other teams solving the same problem. Set aside some queries for employers you discover. [Check posting IDs and dates](skills/job-search/references/rescan.md) to separate recent openings, first discoveries, earlier holds and completed applications. [Challenge the evidence](skills/job-search/references/stress.md) for each defining duty. Choosing staffing levels across several sites may demand more than coordinating one shift.

Keep all private files outside the project. The first command plans queries offline. The host searches and checks postings. The second command uses a completed trace, assessments and dated checks. The third compares gains and losses against independent labels.

```sh
python3 skills/job-search/scripts/discover.py lenses.json --budget 16
python3 skills/job-search/scripts/review_pool.py trace.json assessments.json --records checks.json --stress
python3 skills/job-search/scripts/compare_search.py before.json after.json labels.json --depth 5
```

## Would you apply if you had time left?

Imagine you built a tool to test appointment reminders. One job would let you decide when to send them. Another requires both designing release tests and installing the system at client sites. You want to own service decisions, but you would consider installation work. The employer accepts a test project and teaches installation.

Keep the second job as a [secondary application](skills/job-search/references/assessment-format.md#keep-a-secondary-option). Lead with the failures your tests caught. Say which installation work you still need to learn. If an employer explicitly requires previous installations, check that qualification before making a plan.

> Which roles would I regret missing, and which would I still apply for with spare time? For each backup, name one result I can defend, the gap and what would change your recommendation. Show me what fits in an hour.

The [planner](https://alfiezgx-dev.github.io/job-search-skills/plan.html) uses your choices. Set jobs B and C to **Secondary**. Compare 60 and 75 minutes with no application cap. If you have only 25 minutes, C can still earn the slot. Use **Check first** for unresolved requirements.

## Try it with your own experience

[Try a fictional career interview](https://alfiezgx-dev.github.io/job-search-skills/interview.html) · [Explore a career change](https://alfiezgx-dev.github.io/job-search-skills/explore.html)

For a conversation about your own work, [install the main skill](#use-with-an-agent) and attach a redacted CV in a private chat. You can ask in English or Chinese.

> Read my CV privately. Check the actual work and industry evidence first. Show me a strength I may have overlooked and one other explanation. Ask one question at a time, only when my answer could change the advice. Revise as we go. Finish with one direction, the strongest objection and a small way to try the work. Do not apply.

In a hurry? Say “Skip the interview and give me the result.” For a full search, ask for current openings, a first application draft and a tracker. You can get useful work on the first turn.

| Decision | What to check |
| --- | --- |
| Can I show the work? | Personal decisions, methods, results and missing proof |
| Do I want to repeat it? | Daily activities, trade-offs and explicit boundaries |
| Does it have a future? | Dated industry signals, counterexamples and what could disappear |
| Can I pursue it now? | Original posting, mandatory qualifications, personal constraints and history |

[How the interview works](skills/career-interview/references/interview.md) · [See different replies](skills/career-interview/references/interview-examples.md) · [Run a workshop](benchmarks/workshop.md)

## Could the same salary target work for two different jobs?

> Find work where I would own the decisions I liked making. Look beyond my old job title. Check my salary range against each employer’s budget and tell me what I would need to prove. Keep my minimum private. Do not apply.

In a fictional search, someone who resolved booking conflicts wants £37,000 in annual base pay. The same evidence leads to two different conversations.

| Public listing | Annual base | What changes the decision |
| --- | --- | --- |
| School Visits Coordinator | £34,000–38,000 | The target fits. A workshop still leaves the required first aid certificate unverified. |
| Learning Host | £30,000–33,000 | The duties include resolving booking clashes. The ceiling falls £4,000 short of the target and misses a separate hard minimum. |

[Check an expected salary](skills/job-search/references/pay.md) · [Plan a wider search](skills/job-search/references/reach.md) · [Replay this example](benchmarks/search_and_pay.py)

The main skill can read saved **Greenhouse, Lever and Ashby** public listings and two [Career-Ops](https://github.com/career-ops-hq/career-ops) JSON exports. A web-enabled assistant checks the actual work, hiring location, pay and qualifications. Local scripts run offline. Career-Ops is optional. Its filtered results stay separate so they cannot inflate an independent search result.

Run the example with Python 3.10+ from the repository root. Read how a second job surfaces through its duties, how declining that work changes the queue and why one pay check still leaves a qualification to verify.

```sh
python3 benchmarks/search_and_pay.py
python3 skills/job-search/scripts/pay.py examples/pay.json --as-of 2026-04-20
```

## Can a fresh search find the jobs you'd want again?

[**Try the museum hiring desk →**](https://alfiezgx-dev.github.io/job-search-skills/field.html) · [Run the offline experiment](benchmarks/field.py)

Change two examples of past work, a certificate or a previous application. See what changes the hiring decision and what only changes your next step.

> Read my CV privately. Identify decisions I owned and search for the problems they solve, without my previous target companies. Save the raw results first. Check each serious lead against the original description and my constraints. Then compare with my history. Show a missed opportunity, a tempting mismatch and a new direction, with evidence for each. Do not apply.

A web-enabled assistant searches and interprets the evidence. The [local scripts](skills/job-search/references/market-format.md) validate the inputs, group repeated listings and measure what was found, assessed and retained. They run offline. Try a fictional comparison including a role the search missed.

**Where did a promising job disappear?** The [second pass](skills/job-search/references/market-format.md#find-leads-dropped-before-review) scans overlooked headings beyond the first page and rotates through different search routes. A role you never saw needs a different search. A role you saw but never read needs another look. The audit tells those apart before you change your CV.

With a [query budget](skills/job-search/references/market-format.md#split-a-limited-search-across-regions-and-sites), the planner rotates regions and hiring sites, mixing familiar titles with searches for the underlying work.

```sh
python3 benchmarks/field.py
python3 skills/job-search/scripts/market.py audit examples/market.json
python3 skills/job-search/scripts/market.py sweep examples/market.json --limit 10
python3 skills/job-search/scripts/assessment.py assess examples/assessment.json
```

## What if a colleague wrote the script?

“I wrote a Python check” becomes “I ran a colleague’s check and documented how to reproduce the bug.” Software testing may still fit. Independent automation work needs different proof. Repeating the same story in three places can make one weak assumption look like three solid facts.

[See all 8 fictional CVs, 24 jobs and 2 rounds](benchmarks/pivots/README.md) · [Challenge a fictional example](https://github.com/alfiezgx-dev/job-search-skills/issues/1)

All four methods suggested the automation job before the correction. All four withdrew it afterwards. You can now [test linked claims together](skills/job-search/references/decisions.md#test-a-shared-assumption) to see which options survive. Check pay, start date, hours and location for the fallback too.

## One line. Three possible careers.

> “Tracked lighting faults between shows.”

[**Try the 60-second conversation →**](https://alfiezgx-dev.github.io/job-search-skills/discovery.html) · [Replay 12 career changes](benchmarks/discovery.md)

A theatre assistant wants a change. What happened the last time a light failed?

| What the person actually did | An option outside theatre | What still needs proof |
| --- | --- | --- |
| Spotted the same fixture ID on two reports | Maintenance records | Diagnosing the fault |
| Routed the ticket and checked receipt | Repair coordination | Setting repair priorities |
| Corrected the CV. They counted spare bulbs | Parts inventory | Ordering stock |

Now change the employer's plans. If repairs move to a contractor, the next company to research changes. The CV stays intact. A funded workshop still needs a verified opening. If the person dislikes this kind of work, keep the evidence and change the search.

The [conversation guide](skills/job-search/references/discovery.md) compares two paths, checks who benefits and who pays, and proposes a small experiment. The [direction check](skills/job-search/references/directions.md) tracks what changed after a correction. With only a job title, expect a tentative reading and a question.

## Three questions. Only two change the shortlist.

Alex's team rolled out library reminders to 12 branches. Two branches measured the result. Alex wants to move into a different industry. Across [12 fictional openings](https://alfiezgx-dev.github.io/job-search-skills/decisions.html), two qualify today.

| What could Alex substantiate? | Additional eligible roles | Why it matters |
| --- | ---: | --- |
| Personally trained staff | +3 | Three roles need a training example |
| Compared schedules and chose the timing | +1 | One role requires a planning decision |
| Both of the above | **+5** | One more employer needs both |
| A large time saving | 0 | A location restriction still applies |

**No answer changes the facts automatically.** Each scenario reruns the same checks. A candidate who did neither should say so. If Alex only observed the pilot, withdrawing the design claim reopens both original decisions for review.

- **[Choose a question](docs/leverage.md)** by comparing single answers and pairs across all the jobs worth considering.
- **[Correct one fact](skills/job-search/references/proof.md)** and find the affected passages in indexed CVs, application answers and interview prompts. Keep the original sent copies intact.
- **[Compare interview results](docs/outcomes.md)** after equal follow-up. In the example, one job family looks worse on day 21. A day later the two are tied.

[Reproduce the benchmark](benchmarks/README.md) · 400 synthetic roles, 143 scenarios, the same decisions as a full rescreen. Local computation took 72 ms versus 1,520 ms in one five-run comparison. Smaller examples saw smaller gains. No claim about interview rates.

[![Interactive job review showing five full matches and why a 75 percent match still qualifies](assets/preview.jpg)](https://alfiezgx-dev.github.io/job-search-skills/)

Try **Mossline** to see a full match put on hold. Select **Lumen Desk** to find the missing qualification. Then open the [Kite Index packet](https://alfiezgx-dev.github.io/job-search-skills/packet.html) and try print preview. Only the CV prints. Every example is fictional.

## Use with an agent

**Start here.** Install [job-search](skills/job-search/SKILL.md) with the [Skills CLI](https://github.com/vercel-labs/skills) from a trusted project folder. Review the files first. The CLI currently requires Node.js 22.20+. Choose your agent when prompted.

```sh
npx skills add alfiezgx-dev/job-search-skills --skill job-search
```

Attach a redacted CV **in your private assistant**, never on GitHub. Give it this prompt.

> Use job-search with my attached CV. Find a strength I may have overlooked. Challenge your own interpretation. What would change your mind? Compare a close role and an unexpected path by the daily work and evidence of demand. Find up to three live roles where I could defend my experience in an interview. Prepare the strongest application, give me the official link and start a tracker. Keep my information private. I will submit it myself.

Location and hard exclusions help if you know them. The assistant can start with just a CV and flag unresolved details. With web access it can check official listings. Offline it works from supplied descriptions and labels live availability unknown. It never needs a mailbox password or access to a hiring account.

**No CLI?** Try the [one-message exercise](README.md#use-with-an-agent) in a private chat. For the full workflow, share the [main instructions](skills/job-search/SKILL.md) with an assistant that can read the referenced files. For a specific decision, add the relevant guides for [planning](skills/job-search/references/decision.md), [pay](skills/job-search/references/pay.md) or [work rights](skills/job-search/references/work-rights.md). Browsing and local files depend on the host. The public planner only compares your estimates. It cannot review a CV or search live listings.

## From first draft to interview

| Your input | What you get |
| --- | --- |
| An attachment or a project story | Positioning, evidence-backed strengths, rewritten bullets, one weakness and an adjacent role family |
| Optional location, hard constraints and preferences | Employer links with check dates, priority, strongest evidence, recruiter objection and one next action per role |
| A viable listing | A role-specific CV, copyable answers where permitted, a printable view and an interview question |
| A short observation such as “the form timed out” | An updated history, duplicate protection and a concrete check before any retry |

**When should I stop editing?** If the missing evidence is only in your interview notes, it will never reach the CV reader. The [review guide](skills/job-search/references/choices.md) and [local check](skills/job-search/scripts/next_move.py) compare required claims with the indexed CV. Verify the wording and employer instructions yourself. When another edit would change no decision, move on to personal review.

**The candidate controls submission.** Open the official listing, review the attachment and imported fields, complete the form and submit yourself. Personal declarations and questions requiring independent authorship stay with you. The software never submits a form. A click is insufficient proof of delivery.

## Pick the part you need

The main skill works on its own. For specialised steps, run `npx skills add alfiezgx-dev/job-search-skills` and select any of the following with your preferred client, such as Codex or Claude Code.

| Skill | Useful when | Example request |
| --- | --- | --- |
| [career-interview](skills/career-interview/SKILL.md) | You only want the conversation | “Find a real trade-off in my CV and let me correct it.” |
| [resume-evidence](skills/resume-evidence/SKILL.md) | Your title hides your contribution | “I proposed it, someone else approved it and the team scaled it. Write two defensible bullets.” |
| [shortlist-jobs](skills/shortlist-jobs/SKILL.md) | You want to change sectors | “Find a different team solving the same problem. Show one job to skip even though it matches.” |
| [track-applications](skills/track-applications/SKILL.md) | You have drafts, duplicate receipts or interviews | “One portal receipt, two emails and a timeout across two jobs. What actually got through?” |

Claim IDs link a fact to its source. Job keys connect a listing to its application history. See the [worked example](examples/story.md) and [sample records](examples/search.json).

## Try it offline

Run `python3 benchmarks/conversation.py` to see an answer, a refusal and a correction change different parts of the advice. A web-enabled assistant handles research and interpretation. The [optional local check](skills/job-search/references/interview-format.md) operates on structured evidence only.

Python 3.10+ and Git are enough. No package install, account or API key.

```sh
git clone https://github.com/alfiezgx-dev/job-search-skills.git
cd job-search-skills
python3 hunt.py demo
```

Open `out/demo.html`. On Windows, use `py -3` in place of `python3`. Run again with `--replace` to overwrite a generated board.

```text
shortlist=2  verify=2  skip=2  tracked=1
```

Eight inputs become seven distinct roles. The demo runs real scoring and builds a temporary SQLite history from six fictional events. A portal receipt plus an email receipt count once. You can [follow the example](examples/story.md) from the original notes to the CV and change a single condition to see the result move.

To generate the printable example too, run the following command and open `out/packet.html`.

```sh
python3 skills/job-search/scripts/packet.py examples/packet.json --out out/packet.html
```

## Bring your own search

The assistant does the interpretation and can prepare the structured data. The optional Python commands below are for people who want to inspect or rerun each step. The bundled reader accepts UTF-8 TXT, Markdown and DOCX body text. Text PDFs require local `pdftotext` or `pypdf`. Scans need OCR. The reader returns unredacted, numbered source lines.

```sh
python3 skills/job-search/scripts/intake.py ~/job-hunt/cv.docx --out ~/job-hunt/lines.txt
```


1. Ask the assistant to extract evidence and create a private JSON file matching [the screening format](docs/shortlist.md). Confirm the roles, the evidence linked to each requirement, and the hard constraints. Keep the file outside this checkout.
2. Build the board. Review the strongest fit, the biggest gap and each reason to hold back.
3. Record a job with a stable key and a dated observation. Rebuild to avoid putting tracked roles back on the shortlist.

```sh
# Replace these example paths, key and role with your own. The first command needs your JSON file.
python3 hunt.py board ~/job-hunt/search.json --out ~/job-hunt/board.html

python3 skills/track-applications/scripts/ledger.py --db ~/job-hunt/jobs.db \
  add kite:17 prepared --company "Kite Index" --role "Service Design Lead" --material cv-v1

python3 hunt.py board ~/job-hunt/search.json --db ~/job-hunt/jobs.db \
  --out ~/job-hunt/board.html --replace
```

[Screening reference](docs/shortlist.md) · [Ledger commands and proof labels](docs/ledger.md) · [Candidate checklist](skills/track-applications/references/submission.md)

## What a score means

Coverage is the share of requirement weight supported by a sourced, verified claim. Give three points to the core outcome and one to a preference. If you can prove only the first, coverage is 75%. Each requirement counts once. An unresolved must-have still requires a check.

A candidate's own account can be a source. The tool validates the supplied structure, not the underlying facts. It cannot infer that a CV claim proves a responsibility. A person or agent must make that connection. Coverage says nothing about the probability of an interview.

**Privacy.** The Python tools make no network calls. Opening an external link visits its website. An external AI assistant has its own data handling policies. Your local database and HTML report are unencrypted. Anyone with the report can read the embedded data. Keep personal input, outputs and real receipts outside Git and out of public issues. Never write your own board into `docs/`.

## Help improve the decisions

```sh
python3 -m unittest discover -s tests -v
```

If the tool caught a misleading match, [share a fictional version of the case](https://github.com/alfiezgx-dev/job-search-skills/issues/new?template=example.md). A clear counterexample makes a great regression test. Star the repository if you want to find it again.

[Contributing](CONTRIBUTING.md) · [MIT license](LICENSE)
