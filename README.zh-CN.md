# 求职有据 · Job Search with Receipts

[**用 ChatGPT 开始 →**](https://alfiezgx-dev.github.io/job-search-skills/chatgpt.html?lang=zh) · [体验一分钟职业访谈](https://alfiezgx-dev.github.io/job-search-skills/interview.html?lang=zh) · [安装技能](#开始使用) · [English](README.md)

**找工作的过程，能帮你更了解自己吗？**

假设你在简历上写了“负责培训新员工”。你很会讲课，最期待的却是课后看新人实际操作，弄清大家为什么总在同一步卡住。你改了操作手册，又找下一批新人试用。如果你还想继续琢磨怎样让新人更快上手，可以看看**学习设计**岗。读招聘要求时，不妨多问一句，一周里有多少时间能用来测试和改进教材，又有多少时间需要站在台上讲课？

求职有据是一套开源 AI 求职工具。它从这样的细节问起，帮你回顾自己做过的决定，在不同经历中发现习以为常的长处，想清楚哪些事还愿意继续做。带着这些认识，再去看招聘信息里每天要做的工作，判断哪些岗位值得尝试。

**再找一轮时，哪些岗位值得花时间？** 按职责和不同职称搜索，核对雇主招聘编号和已有记录，再看岗位最关键的决定有没有做过、规模是否相当。[查看如何复查](GUIDE.zh-CN.md#重新搜索与核验)

## 用 ChatGPT 开始

[复制中文口令](https://alfiezgx-dev.github.io/job-search-skills/chatgpt.html?lang=zh)，粘贴到 ChatGPT 新对话里，再讲一件你亲自做过决定的事。还没准备简历、没想好目标职位也能开始，无需安装。

想用详细流程，可以[下载中英文指南（TXT）](https://alfiezgx-dev.github.io/job-search-skills/Job-Search-with-Receipts-ChatGPT-v3.3.0.txt)，在 ChatGPT 里作为附件上传。如果浏览器直接显示了文字，请先保存文件。指南收录 v3.3.0 主流程及配套参考文档，供本次对话阅读，不会安装技能或运行 Python 脚本。

> 请参考附件《求职有据》，从我的经历找出一个我可能低估的能力，说清依据。每次只问一个问题，帮我想清楚哪些工作还愿意再做。再按我的目标地区比较最多三个在招岗位，附上雇主官网的招聘链接。

<details>
<summary>想让 ChatGPT 直接读取 GitHub？</summary>

如果当前对话可以读取公开 GitHub 文件，复制下面这段即可。读不到时，改用上面的 TXT 附件。

```text
请阅读 https://github.com/alfiezgx-dev/job-search-skills/blob/main/skills/job-search/SKILL.md 和相关参考文档。无法读取时请直接告诉我。请用中文从我的一段项目经历出发，每次只问一个问题，了解我做过哪些决定、今后还想做哪些决定。给我一个熟悉的职业方向和一个容易忽略的方向。能联网时请到雇主官网核实在招岗位。搜索时不要使用我的个人信息，投递由我本人完成。
```

</details>

不要把简历或联系方式上传到 GitHub。分享经历前请先隐去个人信息。无法联网时，可以贴出职位描述进行比较。

## 在线体验

| 你关心的问题 | 可以先试试 |
| --- | --- |
| 如果薪水一样，我还愿意做哪件事？ | [试试模拟职业访谈](https://alfiezgx-dev.github.io/job-search-skills/interview.html?lang=zh) |
| 两份工作都能做，哪份能让我常做想做的事？ | [只改一个偏好，看看首选怎么变](https://alfiezgx-dev.github.io/job-search-skills/plan.html?lang=zh#practice) |
| 换个行业，我擅长的事还能派上用场吗？ | [写一句经历，试做一项任务](https://alfiezgx-dev.github.io/job-search-skills/explore.html?lang=zh) |
| 多确认一条经历，哪些岗位就值得考虑？ | [对比 12 个虚构岗位](https://alfiezgx-dev.github.io/job-search-skills/decisions.html?lang=zh) |
| 哪些经历写进简历，经得起面试追问？ | [查看英文简历样例和依据](https://alfiezgx-dev.github.io/job-search-skills/packet.html) |
| 今天先准备哪几份申请？ | [为 2–6 个岗位分配时间](https://alfiezgx-dev.github.io/job-search-skills/plan.html?lang=zh) |

在线演示使用虚构案例或匿名输入。完整求职流程尤其适合英国、美国的公开招聘机会。

## 开始使用

**先讲一件具体的事。** 在私人对话中分享一段隐去个人信息的项目经历，试试下面这段提示词。无需安装，也不用先选定职位。

> 从这段经历看，我有哪些自己习以为常的长处？请指出一个具体细节，也说说它还可能有哪些解释。每次只问我一个问题，弄清哪些决定是我做的、哪些事我还愿意再做。根据我的回答，比较两个可能的岗位，给我一个可以亲手试试的小任务。

**要在 Codex 或 Claude Code 里运行完整流程**，先查看[主流程](skills/job-search/SKILL.md)，再从可信的项目目录运行[安装工具](https://github.com/vercel-labs/skills)。

```sh
npx skills add alfiezgx-dev/job-search-skills --skill job-search
```

在 Codex 里安装后，可以用下面的口令。若你的 ChatGPT 账号已启用这个技能，可输入 `@` 并选中 **Job Search with Receipts**。[查看官方调用说明](https://learn.chatgpt.com/docs/skills-and-plugins)

> 请用 $job-search 看我的脱敏简历，结合我想继续做和想少做的事，找最多三个值得争取的岗位，包括一个我可能想不到的职称。核对招聘原文、我的经历、薪资和历史申请。说清楚我能经常做哪些决定，哪些还不确定，选了第一份会放弃什么。准备一份英文草稿给我审核，由我本人提交。

核验在招岗位需要联网。离线时可以提供职位描述。登录后才能查看的招聘、私域机会和内推容易遗漏。请勿把个人材料发到 GitHub。公开工具不会代投。

## 哪条事实会改变建议？

在这个虚构案例里，图书馆职员小林查过预约记录，也培训过同事发送提醒。一个服务设计岗要求应聘者有决定何时联系用户的经验。**发送提醒的时间，是小林定的，还是主管定的？** 试着改一下答案，看看推荐会怎么变。

| 条件变化 | 优先准备 | 为什么 |
| --- | --- | --- |
| [一小时，年薪底线 £34k](https://alfiezgx-dev.github.io/job-search-skills/hour.html?lang=zh) | 记录分析师 + 培训协调员 | 两份合计 55 分钟，意愿共 6 分。 |
| [底线提高到 £38k](https://alfiezgx-dev.github.io/job-search-skills/hour.html?lang=zh&time=60&floor=38&proof=1) | 服务设计师 | 记录分析师最高只给 £37k。设计师单份的意愿有 5 分。 |
| [更正由谁决定提醒时间](https://alfiezgx-dev.github.io/job-search-skills/hour.html?lang=zh&time=60&floor=38&proof=0) | 培训协调员 | 做设计决策的是主管。小林依然能证明自己做过培训。 |

## 安排下一小时

**花 30 秒试一次。** 打开[在线规划](https://alfiezgx-dev.github.io/job-search-skills/plan.html?lang=zh)，把 60 分钟改成 75 分钟，首选从 B + C 变成 A + C。再把份数限制为一份，首选就变成 A。你也可以用字母代替自己的 2–6 个岗位。页面只在内存中计算，不会上传这些输入。

**B 和 C 都愿意投，但更想把时间留给 A？** 重置示例，将 B 和 C 设为「备选可投」。有 60 分钟时先准备 A，有 75 分钟时再加上 C。规划器先比较优先岗位的意愿总分，同分时再看备选。**分数无法预测面试概率。**

## 在本地运行

可以先看[英文岗位看板样例](https://alfiezgx-dev.github.io/job-search-skills/)，或阅读[中文手册](GUIDE.zh-CN.md)，了解怎样保护隐私、[检查薪资](skills/job-search/references/pay.md)、[区分不同的担保问题](skills/job-search/references/work-rights.md)和[复盘申请](skills/job-search/references/decision.md)。工作资格和实际提交都需要本人确认。

安装 Git 和 Python 3.10 或更新版本后，运行以下命令复现示例。

```sh
git clone https://github.com/alfiezgx-dev/job-search-skills.git
cd job-search-skills
python3 benchmarks/hour.py
python3 hunt.py demo
```

打开 `out/demo.html` 查看虚构岗位看板。[完整手册](GUIDE.zh-CN.md) · [可复现测试](benchmarks/README.md) · [贡献指南](CONTRIBUTING.md) · [MIT 许可](LICENSE)

**你会选 A，还是 B + C？** 欢迎[用虚构案例告诉我们，你会改哪条假设](https://github.com/alfiezgx-dev/job-search-skills/issues/1)。如果它帮你做了一次选择，点个 Star，方便下次回来。
