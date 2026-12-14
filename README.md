# Job Search with Receipts

**Find jobs you can make a case for. Decide which ones deserve your next hour.**

[**Try the planner →**](https://alfiezgx-dev.github.io/job-search-skills/plan.html) · [Watch a CV correction change the shortlist](https://alfiezgx-dev.github.io/job-search-skills/hour.html) · [Install](#use-with-an-agent) · [简体中文](README.zh-CN.md)

Start with one project or a redacted CV. This skill for Codex and Claude Code looks beyond job titles, checks each claim against what you did and prepares a tailored application for your review. English and Chinese. Best for public UK and US vacancies.

[![One hour, three jobs. Compare A with B and C, then change the time limit.](docs/plan-card.png)](https://alfiezgx-dev.github.io/job-search-skills/plan.html)

**Try it in 30 seconds.** In the [browser planner](https://alfiezgx-dev.github.io/job-search-skills/plan.html), change 60 minutes to 75. B + C becomes A + C. Set a limit of one application and A wins. Replace the examples with 2–6 anonymous jobs. The page keeps inputs in memory and sends none of them to a server.

The planner adds up your interest points. If your favourite is worth more to you than every other job combined, choose one slot. **Points cannot predict interviews.**

## Use with an agent

**No install needed to try the question.** Copy this into a private chat with a short, anonymised project story and two job descriptions.

> Which job can I make a stronger case for? Show one sentence I can defend in an interview, one claim to leave out and the single question most likely to change your advice. I have an hour. What should I prepare first?

**For a full search**, review the [main skill](skills/job-search/SKILL.md) and install it from a trusted folder using the [Skills CLI](https://github.com/vercel-labs/skills).

```sh
npx skills add alfiezgx-dev/job-search-skills --skill job-search
```

> Use $job-search with my redacted CV. Find up to three jobs, including one with a title I might miss. Verify the employer pages, my evidence, pay and past attempts. Show the strongest plan, what I give up and one fact that could change it. Prepare a draft for me to review. Leave submission to me.

Live search requires web access. Offline, supply the descriptions yourself. Private networks and sign-in-only jobs can be missed. Keep personal files out of GitHub. The public tools do not apply for jobs.

## Which fact changes the answer?

Alex checked reservation records at a library and trained staff to send reminders. Try the three versions of this fictional case.

| What changes | Which applications to prepare | Why |
| --- | --- | --- |
| [One hour, £34k minimum](https://alfiezgx-dev.github.io/job-search-skills/hour.html) | Records analyst + training coordinator | Both fit in 55 minutes and together earn six interest points. |
| [Raise the minimum to £38k](https://alfiezgx-dev.github.io/job-search-skills/hour.html?time=60&floor=38&proof=1) | Service designer | The records role tops out at £37k. The design role is worth five points. |
| [Correct who chose the timing](https://alfiezgx-dev.github.io/job-search-skills/hour.html?time=60&floor=38&proof=0) | Training coordinator | A supervisor made the design decision. Alex can still prove the training work. |

[Try the career interview](https://alfiezgx-dev.github.io/job-search-skills/interview.html) · [Inspect a shortlist](https://alfiezgx-dev.github.io/job-search-skills/) · [Preview a printable CV](https://alfiezgx-dev.github.io/job-search-skills/packet.html)

## Bring your own search

The [field guide](GUIDE.md#bring-your-own-search) covers private files and local commands. See how the assistant [checks pay](skills/job-search/references/pay.md), [distinguishes sponsorship questions](skills/job-search/references/work-rights.md) and [reviews outcomes](skills/job-search/references/decision.md). You remain responsible for confirming eligibility and submitting any application.

To replay the example locally with Python 3.10+ and Git, run

```sh
git clone https://github.com/alfiezgx-dev/job-search-skills.git
cd job-search-skills
python3 benchmarks/hour.py
python3 hunt.py demo
```

Open `out/demo.html` for the fictional shortlist. [Full instructions](GUIDE.md) · [Reproducible tests](benchmarks/README.md) · [Contributing](CONTRIBUTING.md) · [MIT](LICENSE)

**Would you pick A or B + C?** [Tell us which assumption you would change](https://github.com/alfiezgx-dev/job-search-skills/issues/1) using the fictional example only. If the planner helped you choose, star the repo to find it again.
