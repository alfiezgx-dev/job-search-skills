# 从一份简历开始求职

[**试用岗位看板**](https://alfiezgx-dev.github.io/job-search-skills/) · [**查看一份申请材料**](https://alfiezgx-dev.github.io/job-search-skills/packet.html) · [English](README.md) · [MIT 许可](LICENSE)

**把简历发给自己的 AI 助手。它会解释你擅长解决什么问题，找出值得争取面试的岗位，准备好第一份申请，并陪你跟进结果。**

不用先想好职位名称。例如，一位图书馆服务协调员想转行。他发现读者常常错过取书期限，提出提前一天提醒。这个经历可以证明他能识别服务流程中的问题、设计改善方案。换个行业，这些经验也有价值。

[![岗位看板展示匹配证据、待核实条件、岗位筛选结果和证据缺口](assets/preview.jpg)](https://alfiezgx-dev.github.io/job-search-skills/)

**五个岗位的要求都有证据支持，为什么只有一个值得优先申请？** 一个已关闭，一个属于明确排除的行业，一个还要核实担保条件，另一个已经投过。反而有个覆盖率只有 75% 的岗位，缺的仅是加分项。

在示例里点 **Mossline** 查看卡在哪一项，点 **Lumen Desk** 看缺了哪段经验。再打开 [Kite Index 申请包](https://alfiezgx-dev.github.io/job-search-skills/packet.html) 试试打印预览。只有简历会进入打印版，申请问答和面试笔记会自动隐藏。演示中的候选人、公司和岗位均为虚构。

## 开始使用

在自己的项目目录运行以下命令，按提示选择 Codex、Claude Code 等支持的客户端。[安装工具](https://github.com/vercel-labs/skills) 当前需要 Node.js 22.20 及以上。安装前请先查看代码。

```sh
npx skills add alfiezgx-dev/job-search-skills --skill job-search
```

在**自己的助手会话**里上传一份脱敏简历，发这句话就可以开始。

> 请用 job-search 分析我的简历，告诉我最有说服力的三个优势和一个容易被误解的地方。找出最多三个值得争取面试的在招岗位，解释招聘方可能担心什么。为首选岗位准备简历、申请问答、官方投递入口和进度表。个人信息保密，由我本人提交。

如果知道目标地区、明确不去的行业或其他硬性要求，可以一起写上。只给简历也能开始，缺失条件会标为待核实。联网助手会核对公司招聘页面。没有联网能力时，可以对给定岗位做分析，实时招聘状态会保留为未知。

不用命令行也可以把[主流程](skills/job-search/SKILL.md)、[筛选说明](skills/job-search/references/review.md)和[申请材料说明](skills/job-search/references/application.md)一起交给能读附件的助手，要求它在对话里返回结果。能否联网、创建文件和长期保存进度取决于所用客户端。**不要把真实简历上传到 GitHub、公开演示或 Issue。**

## 每一步能拿到什么

| 你提供的内容 | 返回结果 |
| --- | --- |
| 一份简历或一段项目经历 | 一句话定位、具体优势及出处、简历弱点、改写文案、相邻职业方向 |
| 地区偏好和限制条件，可选 | 岗位原文、核验日期、优先级、进入面试的理由、可能被质疑之处 |
| 一个满足关键条件的岗位 | 定制简历、可复制的申请回答、打印版、面试追问和官方入口 |
| 一条简短的进度反馈 | 记录材料版本、投递结果、面试阶段、待核实项和下一步 |

申请时由本人打开官方页面，核对资料、上传合适的简历、处理声明并点击提交。要求独立撰写的问题留给本人。系统不会自动群投或读取邮箱。把“某岗位提交后页面超时”这类简短反馈交给助手即可。确认页面和两封确认邮件如果对应同一岗位，只算一份。页面超时会标为待核实，避免重复投递。

## 为什么用证据筛选机会

示例中，两个试点分馆的未取书比例从 44/200 降到 26/200，即从 22% 降至 13%，下降 9 个百分点。后来团队推广到 12 家分馆。简历分别写清楚试点效果与推广规模，并暂时删掉缺少计算依据的节省工时估计。

同样的原则用于筛选岗位。核心职责权重为 3，加分项权重为 1，只有前者有证据，覆盖率就是 75%。**覆盖率衡量简历证据支持了多少岗位要求，不能换算成面试概率。** 用户亲述也可以作为来源。程序能检查字段与引用，事实仍需本人核实。

[完整虚构案例](examples/story.md) · [结构化筛选示例](examples/search.json) · [申请包示例](examples/packet.json)

## 也可以分开使用

运行 `npx skills add alfiezgx-dev/job-search-skills`，选择所需的模块。只安装主入口也可以完整走一遍。

| 模块 | 可以直接这样问 |
| --- | --- |
| [job-search](skills/job-search/SKILL.md) | 这是我的简历，帮我从优势分析走到第一份申请。 |
| [resume-evidence](skills/resume-evidence/SKILL.md) | 方案是我提的，负责人批准，团队推广。怎样准确写出我的个人贡献？ |
| [shortlist-jobs](skills/shortlist-jobs/SKILL.md) | 我想转行。哪些其他团队也在解决类似问题？找一个看起来匹配、实际应当跳过的岗位。 |
| [track-applications](skills/track-applications/SKILL.md) | 哪几份有回执，哪几份还没确认？下一场面试最可能追问哪件事？ |

## 在本地运行虚构示例

只需 Git 和 Python 3.10 以上，无需 API 密钥。Windows 可把 `python3` 换为 `py -3`。

```sh
git clone https://github.com/alfiezgx-dev/job-search-skills.git
cd job-search-skills
python3 hunt.py demo
python3 skills/job-search/scripts/packet.py examples/packet.json --out out/packet.html
```

打开 `out/demo.html` 和 `out/packet.html`。8 条信息去重后得到 7 个岗位，2 个优先、2 个待核实、2 个跳过、1 个已跟踪。再次生成看板时可加 `--replace`。申请包需使用新的文件名。

## 隐私和数据管理

助手负责理解简历和判断岗位。可选的本地 Python 工具负责读取文本、检查数据、生成文件和维护记录。读取器支持 UTF-8 文本、Markdown 和 DOCX 正文，文字型 PDF 需要本地 `pdftotext` 或 `pypdf`，扫描件另需 OCR。读取结果会保留原始信息，不会自动脱敏。

工具本身不联网。你使用的 AI 助手有自己的数据处理规则，点击外部链接会访问对应网站。简历、申请包、数据库和看板均未加密，请保存在私人目录，**只向雇主提供核对后的简历，不要发送整个 HTML 文件**。仓库的 `docs/` 会公开发布，禁止在其中生成个人报告。

[本地操作示例](README.md#bring-your-own-search) · [岗位筛选格式](docs/shortlist.md) · [进度记录命令](docs/ledger.md) · [申请前检查](skills/track-applications/references/submission.md)

如果碰到容易误判的情况，欢迎用[虚构案例](https://github.com/alfiezgx-dev/job-search-skills/issues/new?template=example.md)说明你期待的判断。觉得有帮助，可以点 Star 收藏。
