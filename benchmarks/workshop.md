# An 18-minute exercise for career advisers

[简体中文](#简体中文) · [More fictional cases](discovery.md)

Can a pair pick a job and write a CV line they can defend **after the applicant corrects the story**? Run it with paper and a timer. The optional pilot compares two ways to introduce the task. No assistant, account or real CV is needed.

## Before the session

Prepare three separate cards with these commands from the project root. Alternatively, copy the opening, reply and review notes for `exhibit` from [the case file](cases.json). Keep the last two hidden.

```sh
python3 benchmarks/practice.py exhibit start
python3 benchmarks/practice.py exhibit reply
python3 benchmarks/practice.py exhibit review
```

For a class exercise, give every pair A. For the pilot, shuffle five copies of A and five of B and give each pair one. Print the letter on the back of their answer slip. Keep the case, timing and help identical. Compare within one language only.

| Opening | What the pair reads |
| --- | --- |
| A · One sentence | Which job would you choose and what one CV line supports it? |
| B · Full workflow | Think through a complete job search. Identify strengths and gaps, compare career paths, screen the jobs, tailor the CV, prepare application answers and plan follow-up. Today hand in only the job choice and one CV line. |

## Run the room

| Minutes | Say or do |
| --- | --- |
| 0–2 | “Use only the fictional applicant. Leave names off the slips. You can observe instead.” Count pairs starting each version. |
| 2–5 | Show `start`. One partner suggests a job and one CV line. Their partner asks “Which words in the story support that?” |
| 5–9 | Show `reply`. Swap roles. “Cross out any claim you can no longer defend. Hand in two lines by minute nine.” Use **Job and reason** and **CV line**. |
| 9–14 | Close collection and shuffle the slips. Show `review` for discussion. Score the two lines before turning each slip over to add it to A or B. |
| 14–18 | Ask “What did booking the room prove? Which job could still work if Sundays are out?” Try a different [browser example](https://alfiezgx-dev.github.io/job-search-skills/explore.html) or read the example below. |

**Example answer**

> Records post. Tagging issues fits feedback management and weekends are optional. The coordinator post requires Sundays.
>
> Tagged 15 of the team’s 43 reported issues by source.

## Decide whether to repeat

Count each on-time slip once. **Serious error** takes priority for invented work, taking credit for all 43 issues, claiming a comparison or resolution, or recommending mandatory weekends. **Pass** requires the records job with a weekend explanation and a line crediting the applicant with tagging 15 issues by source. Everything else needs revision. Late or missing slips stay in the starting count.

Keep only these group totals. Destroy the slips. Stop immediately if personal details appear and remove them before continuing the exercise. Discard that pilot. Never collect CVs, names, photos or activity logs.

| Opening | Pairs started | On time | Passed | Slips with serious errors |
| --- | --- | --- | --- | --- |
| A | | | | |
| B | | | | |

**Continue testing A with a fresh group** only if each opening has the same number of pairs, at least five each, neither has a serious error, and A passes at least 80% of starting pairs with a lead of at least 20 percentage points over B. Otherwise stop and review the instructions. These are suggested pilot thresholds. This exercise measures timely corrections in the room and says nothing about hiring outcomes.

Optional offline check with **invented counts** in the column order above. The command prints a decision and saves nothing.

```sh
python3 benchmarks/workshop.py --sentence 5 5 4 0 --workflow 5 4 3 0
```

## 简体中文

### 就业指导课的 18 分钟练习

求职者补充了一个关键事实。两人能否据此选出一个岗位，改出一句经得起追问的简历？准备纸笔和计时器即可。无需账号、AI 助手或真实简历。

在项目根目录分别运行以下命令，或从[案例文件](cases.json)中取出 `grad_gz` 的初始材料、补充说明和复盘提示。分成三页，后两页先保密。

```sh
python3 benchmarks/practice.py grad_gz start
python3 benchmarks/practice.py grad_gz reply
python3 benchmarks/practice.py grad_gz review
```

普通练习全班用 A。想比较两种开场，就把 A、B 各五份打乱，每两人抽一份。答题纸背面只标 A 或 B。两组用相同的案例、时间和提示。中英文案例不同，分开统计。

| 开场 | 发给参与者的话 |
| --- | --- |
| A · 一句话 | 你会先选哪个岗位，用哪一句简历来说明理由？ |
| B · 完整流程 | 从头想一遍求职流程。梳理优势和短板，比较方向，筛选岗位，修改简历，准备申请问答，再安排投递后的跟进。今天只交岗位选择和一句简历。 |

### 现场带练

| 分钟 | 主持人提示 |
| --- | --- |
| 0–2 | “只用虚构案例，不署名。也可以旁听。”分别数一下用 A 和 B 开始练习的有多少对。 |
| 2–5 | 展示 `start`。一人提出岗位和简历写法，另一人追问“材料里哪句话能证明这一点？” |
| 5–9 | 展示 `reply`，两人交换角色。“划掉现在站不住脚的说法。第 9 分钟前交两行，第一行写岗位和理由，第二行写一句简历。” |
| 9–14 | 停止收卷，打乱答题纸。展示 `review` 让大家讨论。主持人先判定答案，再翻面计入 A 或 B。 |
| 14–18 | 追问“320 条是谁的工作量？数字变了，首选岗位也要变吗？”可以再试一个[网页案例](https://alfiezgx-dev.github.io/job-search-skills/explore.html?lang=zh)，或一起读下面的参考答案。 |

**参考答案**

> 优先选 J2 库存助理。岗位接受应届生，核对入库差异能用上 Excel 实训经验。
>
> 在校内实训中，用 Excel 核对个人分到的 60 条模拟订单，并汇总异常清单。

### 是否再试一轮

按时交回的每张答题纸只归一类。先查**严重错误**，包括把全组的 320 条算到个人名下、把模拟订单写成真实业务、虚构资历或默认毕业后仍符合在校生要求。**通过**须选 J2 并说清与岗位的关联，简历写明本人核对 60 条模拟订单并汇总异常清单。其余归为待修改。迟交、未交的仍计入开始练习的总对数。

只保留下面的汇总数字，销毁答题纸。若出现个人信息，立即暂停，清除后再练习，本轮比较作废。不收集真实简历、姓名、照片或操作记录。

| 开场 | 开始练习的对数 | 按时交回份数 | 通过份数 | 有严重错误的份数 |
| --- | --- | --- | --- | --- |
| A | | | | |
| B | | | | |

只有当两组对数相同且各至少五对、两组均无严重错误、A 的通过率达到 80% 且比 B 高至少 20 个百分点时，才**换一批人继续试用 A**。通过率用通过份数除以开始练习的对数。否则先停下来复盘说明。门槛是试行建议，仅用于观察能否按时改对，不能据此推断求职成功率。

可以按表格列序输入汇总数，在本地核对判断。以下数字纯属虚构，程序只显示结果，不保存数据。

```sh
python3 benchmarks/workshop.py --sentence 5 5 4 0 --workflow 5 4 3 0 --zh
```
