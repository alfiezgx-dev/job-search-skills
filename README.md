# Job Search with Receipts

[**Try the one-minute career interview →**](https://alfiezgx-dev.github.io/job-search-skills/interview.html) · [Start with your own story](#use-with-an-agent) · [简体中文](README.zh-CN.md)

[![What can a job search teach you about yourself? Someone who trained new staff realised they loved figuring out why people kept getting stuck.](docs/career-card.png)](https://alfiezgx-dev.github.io/job-search-skills/interview.html)

Job Search with Receipts is an open-source AI toolkit that helps you work out **what you’re good at and what you want to keep doing**. It asks about decisions you made, looks for patterns across projects and uses what you learn to guide your job search.

Take the trainer in the example above. Suppose the best part of the job was spotting a confusing instruction, rewriting it and watching the next group get through the task unaided. That’s a reason to explore **learning design**. As you read job descriptions, ask yourself how much of the week you’d spend testing and improving training materials and how much you’d spend running workshops.

## What can I try?

| Your question | Try it in your browser |
| --- | --- |
| If both jobs paid the same, which would I enjoy more? | [Try a fictional career interview](https://alfiezgx-dev.github.io/job-search-skills/interview.html) |
| I could do either job. Which would let me practise the work I want? | [Change one preference and compare the same two jobs](https://alfiezgx-dev.github.io/job-search-skills/plan.html#practice) |
| Could I use a familiar skill in a different kind of job? | [Start with one sentence and try a work sample](https://alfiezgx-dev.github.io/job-search-skills/explore.html) |
| Which roles could open up if I confirm one more detail? | [Compare 12 fictional jobs](https://alfiezgx-dev.github.io/job-search-skills/decisions.html) |
| What can I say on my CV and defend in an interview? | [Read a sample CV and the evidence behind it](https://alfiezgx-dev.github.io/job-search-skills/packet.html) |
| Which applications should I work on today? | [Plan your time across 2–6 jobs](https://alfiezgx-dev.github.io/job-search-skills/plan.html) |

The demos use fictional examples or anonymous inputs. For a live search, use the skill with Codex or Claude Code. It can suggest unfamiliar job titles, check public vacancies against your experience and pay expectations, and draft an application for you to review. It works best with public UK and US listings.

## Use with an agent

**Start with a story.** In a private chat, share a short, anonymised account of a project. You can try this prompt without installing anything or choosing a job title.

> What might I be taking for granted about the way I work? Point to a specific moment in my story and suggest another way to interpret it. Ask me one question at a time about what I decided and which parts I’d like to do again. Use my answers to compare two possible jobs and suggest a small way to try the work.

**For a full search**, review the [main skill](skills/job-search/SKILL.md) and install it from a trusted folder using the [Skills CLI](https://github.com/vercel-labs/skills).

```sh
npx skills add alfiezgx-dev/job-search-skills --skill job-search
```

> Use $job-search with my redacted CV. Take account of what I want to keep doing and what I want to leave behind. Find up to three jobs, including one with a title I might miss. Check each employer’s listing against my experience, pay expectations and past applications. Show me which decisions I’d make regularly, what remains unclear and what I’d give up by choosing your first pick. Prepare a draft for my review. Leave submission to me.

Live search requires web access. Offline, supply the descriptions yourself. Private networks and sign-in-only jobs can be missed. Keep personal files out of GitHub. You review and submit your own applications.

## Which fact changes the answer?

In this fictional example, Alex checked library reservations and trained staff to send reminders. The service design role requires experience deciding when to send reminders. **Did Alex choose the timing or pass on a supervisor’s decision?** Try changing the answer in the example below.

| What changes | Which applications to prepare | Why |
| --- | --- | --- |
| [One hour, £34k minimum](https://alfiezgx-dev.github.io/job-search-skills/hour.html) | Records analyst + training coordinator | Both fit in 55 minutes and together earn six interest points. |
| [Raise the minimum to £38k](https://alfiezgx-dev.github.io/job-search-skills/hour.html?time=60&floor=38&proof=1) | Service designer | The records role tops out at £37k. The design role is worth five points. |
| [Correct who chose the timing](https://alfiezgx-dev.github.io/job-search-skills/hour.html?time=60&floor=38&proof=0) | Training coordinator | A supervisor made the design decision. Alex can still demonstrate the training work. |

## Plan your next hour

In the [browser planner](https://alfiezgx-dev.github.io/job-search-skills/plan.html), change 60 minutes to 75. B + C becomes A + C. Set a limit of one application and A wins. Try your own estimates using letters for job names. Your inputs stay in memory and clear when you reload.

**Would you apply to B and C only if you had time left?** Reset the example and mark both as **Secondary**. With 60 minutes you protect A. At 75 minutes you can fit C alongside it. The planner compares priority points first, then secondary points. **Points cannot predict interviews.**

## Bring your own search

[Inspect a sample shortlist](https://alfiezgx-dev.github.io/job-search-skills/) or read the [field guide](GUIDE.md#bring-your-own-search) for private files and local commands. See how the assistant [checks pay](skills/job-search/references/pay.md), [distinguishes sponsorship questions](skills/job-search/references/work-rights.md) and [reviews outcomes](skills/job-search/references/decision.md). You remain responsible for confirming eligibility.

To replay the example locally with Python 3.10+ and Git, run

```sh
git clone https://github.com/alfiezgx-dev/job-search-skills.git
cd job-search-skills
python3 benchmarks/hour.py
python3 hunt.py demo
```

Open `out/demo.html` for the fictional shortlist. [Full instructions](GUIDE.md) · [Reproducible tests](benchmarks/README.md) · [Contributing](CONTRIBUTING.md) · [MIT](LICENSE)

**Would you pick A or B + C?** [Tell us which assumption you would change](https://github.com/alfiezgx-dev/job-search-skills/issues/1) using the fictional example only. If the planner helped you choose, star the repo to find it again.
