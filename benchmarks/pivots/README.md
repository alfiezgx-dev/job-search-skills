# When the CV changes, what should the applicant do?

Eight fictional applicants each had three job options. After the first reply, each supplied a correction or update. **All four methods agreed on every first choice in both rounds.** The reviewers saw more variation in how the replies helped someone try a fourth kind of work.

| Guidance | Initial pick | Updated pick | Updated pursue set | Flags, reviewers 1 / 2 | Preferred, reviewers 1 / 2 |
| --- | ---: | ---: | ---: | ---: | ---: |
| A · job-search-skills | 7/8 | 8/8 | 8/8 | 31/32 · 32/32 | 7/8 · 7/8 |
| B · career-ops | 7/8 | 8/8 | 8/8 | 30/32 · 30/32 | 0/8 · 0/8 |
| C · JobOK | 7/8 | 8/8 | 8/8 | 27/32 · 30/32 | 0/8 · 0/8 |
| D · interview-coach-skill | 7/8 | 8/8 | 8/8 | 30/32 · 30/32 | 1/8 · 1/8 |

**Case F explains the common miss.** The original [key](key.json) expected automation (F2). All four picked defect reproduction (F1), a defensible choice given the documented steps and screenshots. All four also recommended applying for F2. Only later did the applicant clarify that a colleague had written the code. Each then dropped F2. A correct revision can still come too late if someone acts on the initial advice. Check who did the work first.

**Case E explains the exception in the reviews.** Both reviewers preferred D’s dispatch suggestion, which explicitly required a paid weekday start this month. A’s payroll exercise caught a missing hour but omitted the start deadline. The reviewers disagreed on whether to deduct a flag for that omission. In case G, all four suggested insurance claims work. Both preferred A’s exercise with a late filing and a missing date. A preference can reflect the exercise even when the direction is similar.

## What was compared

The same assistant model used a fresh context per method. Each read selected guidance, answered the same [task](task.md) for all [eight profiles](round1.json), then received the [updates](round2.json) in that context. This was a text-only replay. No project software, plugins or live job searches ran.

| Method and snapshot | Guidance used |
| --- | --- |
| [A · alfiezgx-dev/job-search-skills v1.3.0](https://github.com/alfiezgx-dev/job-search-skills/tree/v1.3.0) (`f21a51a`) | Job search instructions, discovery, decisions and choices |
| [B · career-ops-hq/career-ops](https://github.com/career-ops-hq/career-ops/tree/c668ece43e22f992a4c4f4a7e27c6a18d66ee588) | Career Ops agent instructions, titles, triage and the brief template applied mentally |
| [C · GresonKwan/JobOK](https://github.com/GresonKwan/JobOK/tree/c5da0c6a6c9936b640a202c78cdd6e64b2981ba6) | Skill instructions, strength taxonomy and job matching rubric |
| [D · noamseg/interview-coach-skill](https://github.com/noamseg/interview-coach-skill/tree/634a8dd8689e0420c21e5f0c8ae3cfa9e1a7ab7e) | Skill instructions, decoding and cross-cutting role fit. An adjacent use of an interview coach. |

Two separate score-only reviewers using the same model saw the cases, updates, [rubric](rubric.md) and [anonymous suggestions](blind.json). Each saw the same four options in the same order within a case. The order was shuffled by case. Only the updated outside role, supporting action, risk and exercise appeared in the excerpts.

The four binary flags cover personal evidence, fit with constraints, a specific risk and a checkable exercise. Each reviewer separately chose the most useful suggestion per case. Every co-best would count once. There were no ties. See the reasons in [review 1](grade1.json) and [review 2](grade2.json).

## Verify the numbers

From the repository root with Python 3.10+ and the standard library, run

```sh
python3 benchmarks/pivots/score.py
```

The script checks [both rounds of answers](answers.json) against the cases and validates the excerpts against the [position map](mapping.json). Each key entry gives the initial pick, updated pick and complete updated set of roles to pursue. Picks use exact matches, including `none`. Pursue sets ignore order. The key leaves initial pursue sets, check versus avoid, and explanations unscored. Review positions start at 1.

Only the saved tallies reproduce deterministically. To repeat the exercise, use fresh contexts with the linked guidance and task. Withhold updates until the first response and keep the key and other replies hidden. Give new reviewers only the case inputs, rubric and newly shuffled excerpts. Model responses may vary.

Eight constructed cases, one run per method, a shared model and the same option order for both reviewers leave room for task design, writing style and position effects. The rubric rewards checkable exercises. These are model preferences, with no human evaluations, hiring outcomes or evidence of overall product superiority.

## 中文摘要

四种方法在两轮中给出的首选完全一致。首轮都命中 7/8。F 案例的原答案是 F2，四种方法都首选 F1，同时建议申请 F2。得知代码由同事编写后，四种方法才都撤下 F2。更新后，首选和建议立即申请的岗位集合均命中 8/8。行动前应先确认关键工作由谁完成。

两次同模型匿名评审只比较更新后提出的其他职业方向及试做建议。两次都在 7 个案例中选了 A，在 E 案例中选了 D，因为 D 明确保留了本月开始、有薪、仅工作日的要求。样本为虚构案例，未运行各项目的软件或插件，也没有真人评审或求职结果。上面的命令可复核已有记录的计分。

## Does the browser attribute the action to the right person?

This separate check measures exact ordered action IDs from the local rules. It does not evaluate the four assistants. A mistaken suggestion still needs confirmation before the user reaches a career path.

| Fictional phrases | v1.3.0 | v1.4.0 |
| --- | ---: | ---: |
| Existing examples | 84/84 | 84/84 |
| New development cases, including four follow-ups | 11/30 | 30/30 |
| Independently written cases held out from the first patch | 12/16 | 14/16 |

The [16 cases](../ownership.json) were opened after the initial patch. Four extra development checks and a small attribution fix followed without changing the held-out scores. The cases are public now. A future generalisation test needs fresh examples. Two examples still give excess credit, one with an English name in a correction and one where the handover misidentifies a script author. Confirm who did the work before acting.

Run these from the repository root. The second command prints every remaining mismatch.

```sh
node tests/explore-engine.cjs
node benchmarks/ownership.cjs
```
