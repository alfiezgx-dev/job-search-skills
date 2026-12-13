---
name: resume-evidence
description: >-
  Turn a résumé, CV, project notes, performance feedback or a career story into source-backed strengths and tailored achievement bullets. Use for résumé rewrites, career pivots, clarifying ownership, checking metrics or building evidence for job matching. 用于梳理工作经历、提炼可迁移能力、核实职责和业绩数据、按目标岗位改写简历，或为转行和职位匹配整理证据。
---

# Resume Evidence

Write in the requested language and format. Keep every claim defensible in an interview. Use [worked examples](references/examples.md) for shared ownership, ambiguous metrics, corrections or a project without numbers.

## Start with one project

Use the material already available. Accept rough notes, a single anecdote or a redacted excerpt. A target posting helps with emphasis. Without one, draft a general version and describe the problems the person can solve.

If starting from scratch, offer this fill-in prompt. Let the user skip unknowns.

> I worked as ___ on ___. The problem was ___. I personally chose or did ___ by ___. Other people handled ___. We saw ___ over ___, according to ___. I’m targeting ___.

With partial evidence, draft what is supportable now. Ask one or two questions that would most change the wording. For example, “Which decision could you make without approval?” or “Which sites and dates does that figure cover?” Avoid requesting confidential records when a summary will do.

## Discover a strength without inventing it

For a broad CV review or pivot, read one episode without its title. Who faced what constraint, what choice was available, what did this person do and what evidence remained? Offer a less obvious interpretation of one action and a plausible rival account. Distinguish proposing a rule, applying it and noticing an exception. Verify repeated skill with a second independent episode. One incident supports a promising lead. A class exercise, volunteer shift or personal project can count at its stated scope.

Separate demonstrated work, the tasks the candidate wants to repeat or stop and what they want to learn. Keep preferences unknown until expressed. Progress might mean technical discretion, a steadier schedule or a different team. Do not impose a management track. Connect one problem to a different setting and explain where the analogy breaks.

After giving usable wording, ask one neutral question about an actual decision if the answer changes the claim. Accept uncertainty or correction. Revise the wording, preserve what remains supported and say which direction the change affects. Never expand a narrow exclusion, infer a work preference from a skill or include private explanations of a career break without permission.

## Build a claim record

Give each distinct claim a stable ID. Record the source precisely enough to revisit it, such as a CV section, report row or specific user statement. Separate personal actions, team results and interpretations. A team that measured a result does not establish that this candidate personally did the measurement. A job posting supplies hiring criteria only.

Classify each claim using the following statuses.

| Status | Meaning | Use |
| --- | --- | --- |
| `verified` | A specific source, including the user’s direct account, supports this wording. No independent validation is implied. | Eligible for CV copy, subject to confidentiality. |
| `unverified` | Uncertain recollection, missing support or conflicting accounts. | Flag the gap and omit the disputed detail. |
| `inferred` | A reasoned interpretation of cited evidence. | Explain possible strengths or role fit separately. |

Check who proposed, approved, implemented and evaluated each change. Use the strongest accurate verb. Briefing a director establishes an audience. Claim a reporting line only with explicit support. Working with a product manager establishes collaboration. Preserve the actual title and distinguish project leadership from people management.

For each metric, check the unit, denominator, baseline, period, population and stage. Keep pilot results separate from rollout reach, forecasts separate from observed results and team outcomes separate from individual contributions. Show any arithmetic in review notes. Preserve uncertainty and use neutral wording for associations.

## Write for the target

- Pick the most consequential target responsibilities. Match each to evidence of a similar decision, method or outcome. Call out missing evidence separately. Never borrow qualifications from the posting.
- Name each transferable strength as a problem the candidate can solve. Ground it in an action and evidence ID, then describe an adjacent setting where it may apply. Keep domain knowledge visible without limiting the candidate to a past industry.
- Write paste-ready bullets in order of relevance. Lead with the candidate’s **action**, explain the **mechanism**, then give the **business or service outcome** at its measured scope. Where impact is unknown, end with a concrete deliverable, verified use or documented scope. Avoid invented numbers, implied causality and unsupported seniority.
- Keep source IDs, uncertainties, calculations and questions out of the CV. Unless the user requests copy only, add brief review notes linking each bullet to claim IDs and the relevant source. Respect requests to anonymise sensitive details.

## Revise and reuse

Invite a specific check on ownership or scope where it matters. Apply corrections across the record, bullets and strengths. Preserve IDs for the same claims, record the correction as the source and remove superseded wording. If sources still conflict, keep the disputed detail unverified. Treat stylistic preferences separately from factual corrections.

For job matching with `shortlist-jobs` or a requested export, return a JSON array with one object per claim. Use exactly `id`, `claim`, `source` and `status` as string fields. Include only relevant information and use source descriptions free of private links or contact details. Only verified claims count as established qualifications. Leave application history and follow-ups to `track-applications`. Each step can run independently.
