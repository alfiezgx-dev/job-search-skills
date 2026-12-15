# 求职有据 · 使用手册

[English](GUIDE.md) · **简体中文**

[快速开始](README.zh-CN.md) · [规划申请时间](https://alfiezgx-dev.github.io/job-search-skills/plan.html?lang=zh) · [完整决策示例](https://alfiezgx-dev.github.io/job-search-skills/hour.html?lang=zh)

## 从搜索到复盘

**更适合海外工作机会探索，尤其是英美公开英文招聘市场。** 支持中英文交流。其他市场需要调整职称、渠道和薪酬口径。登录后才能查看的岗位、私域招聘与内推容易遗漏。公开版只准备材料，由求职者本人审核并投递。

| 遇到的情况 | 助手会如何处理 |
| --- | --- |
| 两道工作资格题看起来很像 | [核对原题和选项](skills/job-search/references/work-rights.md)，分清当前工作权、入职担保和未来担保。答案只留在私人记录里。 |
| 三周后某类工作面试更多 | [对照同一批申请](skills/job-search/references/decision.md)四周后的结果。找出雇主明确提过的问题，每次只改一个因素。 |
| 自动化改变了团队分工 | 分别找谁已在使用、谁愿意出钱，再查剩下的决策由谁负责。确认在招后才分配申请时间。 |

在仓库目录运行 `python3 benchmarks/hour.py` 可复现[虚构案例](benchmarks/hour.py)。分值代表个人偏好，无法预测面试概率。

## 同样能胜任，选哪份工作更有机会练到想练的本事？

[试试这两份服务主管的工作](https://alfiezgx-dev.github.io/job-search-skills/plan.html?lang=zh#practice)。两家图书馆都希望减少读者预约后未到场的情况。在 Northbank，你每周都能决定测试哪个提醒时段。在 Cobalt，总部定好时间，你负责教会新同事。周一早晨，你更期待哪件事？

把偏好从「设计实验」切换到「培训同事」。两份岗位都能用过去的经历证明胜任，但 Cobalt 明确给你每周带新人的机会，所以排到了前面。Northbank 没写这一点。最有用的追问是「最近两位新同事是谁带的？」

> 请分别告诉我，面试时我能拿出哪些成果，入职后又能经常练习什么。是我做决定、向别人提建议，还是亲手执行？招聘信息没说清楚的地方，请告诉我怎么核实。

在项目根目录运行 `python3 benchmarks/weekly_work.py` 可离线复现两种选择。加上 `--inputs trial` 或 `--inputs coach` 可查看虚构输入。[职责与目标对照](skills/job-search/references/assessment-format.md#what-the-person-would-practise)会区分个人偏好和必要条件，保留尚未核实的任职要求。

## 重新搜索与核验

从一句话开始，比如“我经常要决定高峰期怎样安排人员，想找一份还能做这种决策的工作。请查找我没投过的岗位，说明哪一项经历最能证明我能胜任，哪一个假设可能改变排序。”

先按决策内容、常见职称和相邻领域[分两轮找岗位](skills/job-search/references/search-waves.md)，给新发现的雇主留出搜索次数。通过[招聘编号和日期](skills/job-search/references/rescan.md)区分新发布、刚发现、以前卡住和已经投过的机会。再用[证据检查](skills/job-search/references/stress.md)区分直接做过和需要跨场景迁移的岗位。没有可信的发布日期就保留未知。

使用脚本时，把求职资料留在项目之外。第一条命令只生成公开查询，联网检索和岗位核验由助手执行。第二条需要已经记录的搜索结果、岗位评估和核实记录，第三条用独立样本对比两次搜索各自找到与遗漏的岗位。

```sh
python3 skills/job-search/scripts/discover.py lenses.json --budget 16
python3 skills/job-search/scripts/review_pool.py trace.json assessments.json --records checks.json --stress
python3 skills/job-search/scripts/compare_search.py before.json after.json labels.json --depth 5
```

## 有时间就投，和最想争取的工作怎么分？

假设你做过预约提醒的自动化测试。一份工作让你决定何时提醒用户，另一份要求设计上线测试，还要花大部分时间去客户现场安装系统。你更希望负责服务设计，也愿意尝试实施工作。第二家接受测试作品，并提供安装培训。

可以把第二份列为[备选可投](skills/job-search/references/assessment-format.md#keep-a-secondary-option)。申请时讲清楚你的测试发现过哪些问题，以及还需要学习哪些安装工作。如果雇主明示必须有独立安装经验，就先核实这项要求。

> 根据我想继续做的决策，分出优先准备和有余力就投的岗位。每个备选写清一条能证明的成果、一个缺口，以及什么变化会让它值得优先投入。我今天有一小时。

试试[在线规划](https://alfiezgx-dev.github.io/job-search-skills/plan.html?lang=zh)。份数选不限，把 B 和 C 都设为「备选可投」。60 分钟时先准备 A，75 分钟可以再加 C。若只有 25 分钟，C 也能单独入选。还没核实的硬条件请选「待核实」。

## 把自己的经历交给助手

[用虚构案例体验职业访谈](https://alfiezgx-dev.github.io/job-search-skills/interview.html?lang=zh) · [探索转行方向](https://alfiezgx-dev.github.io/job-search-skills/explore.html?lang=zh)

想分析自己的经历，可以在私人会话里附上脱敏简历，用中文提问。主流程已包含职业访谈，只装一个入口就够了。[安装方法](#开始使用)

> 先私下读我的简历，再查相关岗位和行业证据。说出一个我可能低估的能力，也给出另一种解释。每次只问一个会改变建议的问题。根据回答修正，最后帮我选一个方向、指出最大的疑点，并给我一个能试出来的小任务。不要投递。

赶时间可以直接说“跳过访谈，先给结果”。想从头到尾找工作，可以直接要求筛选在招岗位、准备申请并记录进度。首次回答就会给出可用结果。

| 你想知道什么 | 助手会核对什么 |
| --- | --- |
| 我做得来吗？ | 本人做过的决策、方法、结果与证据缺口 |
| 我还想做吗？ | 愿意重复的工作、明确不接受的条件与尚未确定的取舍 |
| 值得长期投入吗？ | 有日期的行业证据、反例、需求减弱的可能性 |
| 现在能争取吗？ | 招聘原文、硬性要求、个人限制和申请历史 |

[查看访谈方法](skills/career-interview/references/interview.md) · [看回答如何改变建议](skills/career-interview/references/interview-examples.md) · [带一场工作坊](benchmarks/workshop.md#简体中文)

## 同一个期望薪资，换个岗位还合适吗？

> 从我亲自做过、也愿意继续做的决策出发，找几种不同职称的工作。逐岗评估我的期望薪资，说明哪段经历能支持这个报价、哪里还缺证据。保密我的薪资底线，先不投递。

举个虚构的例子。求职者处理过班级预约冲突，期望税前年底薪为 £37,000。

| 岗位 | 税前年底薪 | 哪条证据影响决定 |
| --- | --- | --- |
| School Visits Coordinator（学校参访协调员） | £34,000–38,000 | 期望在预算内。参加过急救培训，仍需确认有没有岗位要求的有效证书。 |
| Learning Host（活动接待员） | £30,000–33,000 | 职称看不出需要协调预约，读职责后才发现经验相关。预算上限比期望少 £4,000，也低于求职者另设的底线。 |

[查看薪资判断方法](skills/job-search/references/pay.md) · [查看搜索与导入方法](skills/job-search/references/reach.md) · [复现这个案例](benchmarks/search_and_pay.py)

主技能可读取 **Greenhouse、Lever、Ashby** 的公开岗位快照，也能导入 [Career-Ops](https://github.com/career-ops-hq/career-ops) 的两种 JSON 导出。无需安装 Career-Ops。已过滤的外部线索单独统计。联网助手负责查原始招聘页、读职责、核实工作地点和薪资，本地脚本负责整理与复核。

在仓库根目录用 Python 3.10 或更新版本运行下面的例子，观察职责如何补回漏看的岗位、明确拒绝某类工作后复核队列如何调整，以及薪资合适时为什么还要核实资格。

```sh
python3 benchmarks/search_and_pay.py
python3 skills/job-search/scripts/pay.py examples/pay.json --as-of 2026-04-20
```

## 不给旧公司名单，能重新找到值得投的工作吗？

[**试试博物馆招聘案例 →**](https://alfiezgx-dev.github.io/job-search-skills/field.html?lang=zh) · [查看离线实验](benchmarks/field.py)

改变两段工作经历、一张资格证或一次申请记录，观察哪些会改变岗位匹配，哪些只会改变下一步行动。

> 请私下读我的简历，提取我亲自做过的决策，按这些决策解决的问题去找工作。第一轮不参考我过去的目标公司，先保存搜索结果。核对值得细看的原始招聘要求和我的限制，再对照投递记录。各举一个可能错过的机会、一个容易误判的岗位和一个新方向，说明证据。先不投递。

联网助手负责搜索和判断语义。[本地脚本](skills/job-search/references/market-format.md)负责检查输入、合并重复链接，逐步统计找到、审核过和保留的职位。可用以下命令离线运行虚构案例，其中故意保留了一个漏掉的好岗位。

**一个好岗位是在哪一步漏掉的？** [第二轮检查](skills/job-search/references/market-format.md#find-leads-dropped-before-review)会把散落在不同结果页里的相关标题集中起来，再从每条检索路径抽查陌生标题。没搜到的岗位需要换搜索方式，已出现却被跳过的岗位需要重新读职责。先分清两种情况，再决定是否改简历。

[限定搜索次数](skills/job-search/references/market-format.md#split-a-limited-search-across-regions-and-sites)后，助手可以轮换地区和招聘网站，同时查常见职位名称和实际要解决的问题。

```sh
python3 benchmarks/field.py
python3 skills/job-search/scripts/market.py audit examples/market.json
python3 skills/job-search/scripts/market.py sweep examples/market.json --limit 10
python3 skills/job-search/scripts/assessment.py assess examples/assessment.json
```

## 如果关键工作实际由同事完成，还能投什么？

“我写了自动检查脚本。” 换成“同事写脚本，我复现了错误并整理重现步骤”之后，测试岗位仍然值得看，独立开发脚本的岗位就需要其他证据。同一件事在简历里写了三次，也只有一个事实来源。

[查看 8 份虚构简历、24 个岗位与两轮对照结果](benchmarks/pivots/README.md#中文摘要) · [用虚构案例挑错](https://github.com/alfiezgx-dev/job-search-skills/issues/1)

四种方法都及时撤回了错误推荐，也都曾在更正前建议投递需要写代码的岗位。新版可以[一起撤下依赖同一件事的多条证据](skills/job-search/references/decisions.md#test-a-shared-assumption)，找出仍有独立依据的备选。两条路都要核对收入、入职时间、工时和地点。

## 一句简历，三种可能

> “在演出间隙跟进灯具故障。”

[**体验一分钟转行对话 →**](https://alfiezgx-dev.github.io/job-search-skills/discovery.html?lang=zh) · [查看 12 个双轮案例和复测方法](benchmarks/discovery.md)

一位剧院灯光助理想转行。回想上一次故障，这个人究竟做了什么？

| 回答 | 可以探索的其他工作 | 仍然缺少的证据 |
| --- | --- | --- |
| 核对两场演出的报修单，发现同一盏灯反复出错 | 设备维修档案 | 是否会判断故障原因 |
| 把工单交给值班技师，确认收到 | 维修服务协调 | 是否决定过维修优先级 |
| 更正简历，实际只清点过备用灯泡 | 备件库存管理 | 是否负责订货 |

再改变雇主的经营计划。维修业务外包后，值得研究的雇主变了，简历仍然成立。即便有预算，也需要核实是否真的在招人。若求职者不想继续做这类工作，就保留能力证据，换一个方向。

[对话方法](skills/job-search/references/discovery.md)会把两条路放在一起比较，追问谁受益、谁愿意付钱、岗位能做什么决定，再设计一个低成本的小实验。[方向核查](skills/job-search/references/directions.md)用来说明一次纠正改变了哪些判断。只有职位名称时，先给出有保留的解读，再请你回忆一个具体场景。

## 试试这三个问题

虚构求职者 Alex 想从图书馆转行。团队把取书提醒推广到 12 家分馆，只有两家测量了试点结果。在 [12 个候选岗位](https://alfiezgx-dev.github.io/job-search-skills/decisions.html?lang=zh)中，现有证据支持优先考虑 2 个。

| 还需要核实什么 | 如果属实，新增几个岗位 | 原因 |
| --- | ---: | --- |
| Alex 是否亲自培训了员工 | 3 | 三个岗位需要培训实例 |
| Alex 是否比较并决定了提醒时间 | 1 | 一个岗位要求有选择方案的经历 |
| 以上两项都能证实 | **5** | 还有一个岗位要求两项同时成立 |
| 能否证实节省了大量工时 | 0 | 仍有工作地点冲突 |

模拟不会改写真实经历。没有做过就直接排除。如果 Alex 只观察过试点，从未提出方案，原先优先考虑的两个岗位也要重新评估。

- **[决定先追问什么](docs/leverage.md)**。逐项、成对试算。排除过期、已跟踪和硬性条件冲突的岗位。
- **[一条事实改动，核对多份材料](skills/job-search/references/proof.md)**。用证据索引找到受影响的简历段落、表单答案和面试追问，保留已经发出的历史版本。
- **[看懂面试结果](docs/outcomes.md)**。同地区、同职级给出相同的观察时间。示例中，第 21 天落后的岗位方向在第 22 天就追平了。

[查看可复现的性能测试](benchmarks/README.md)。400 个虚构岗位、143 种情景，逐次全量计算和新版结果一致。一次五轮测试中，计算耗时中位数从 1,520 毫秒降至 72 毫秒。小批量收益较低。这个指标不代表面试率。

[![岗位看板展示匹配证据、待核实条件、岗位筛选结果和证据缺口](assets/preview.jpg)](https://alfiezgx-dev.github.io/job-search-skills/)

**五个岗位的要求都有证据支持，为什么只有一个值得优先申请？** 一个已关闭，一个属于明确排除的行业，一个还要核实担保条件，另一个已经投过。反而有个覆盖率只有 75% 的岗位，缺的仅是加分项。

上方是[英文岗位看板](https://alfiezgx-dev.github.io/job-search-skills/)。点 **Mossline** 查看卡在哪一项，点 **Lumen Desk** 看缺了哪段经验。再打开 [Kite Index 英文申请包](https://alfiezgx-dev.github.io/job-search-skills/packet.html) 试试打印预览。只有简历会进入打印版，申请问答和面试笔记会自动隐藏。演示中的候选人、公司和岗位均为虚构。

## 开始使用

在自己的项目目录运行以下命令，按提示选择 Codex、Claude Code 等支持的客户端。[安装工具](https://github.com/vercel-labs/skills) 当前需要 Node.js 22.20 及以上。安装前请先查看代码。

```sh
npx skills add alfiezgx-dev/job-search-skills --skill job-search
```

在**自己的助手会话**里上传一份脱敏简历，发这句话就可以开始。

> 请用 job-search 分析我的简历，找出一个我可能低估的能力，也给出另一种解释。如果回答能改变建议，最后问一个问题。从日常工作和真实需求出发，比较一个相近方向和一个意想不到的方向。找出最多三个值得争取面试的在招岗位，解释招聘方可能担心什么。为首选岗位准备简历、申请问答、官方投递入口和进度表。个人信息保密，由我本人提交。

如果知道目标地区、明确不去的行业或其他硬性要求，可以一起写上。只给简历也能开始，缺失条件会标为待核实。联网助手会核对公司招聘页面。没有联网能力时，可以对给定岗位做分析，实时招聘状态会保留为未知。

不用命令行也可以先在私人会话里试试[这段提问](README.zh-CN.md#开始使用)。要使用完整流程，请把[主流程](skills/job-search/SKILL.md)交给能读取引用文件的助手。若只处理一个问题，可按需附上[申请取舍](skills/job-search/references/decision.md)、[薪资核验](skills/job-search/references/pay.md)或[工作资格](skills/job-search/references/work-rights.md)。联网和保存文件取决于客户端。请勿将真实简历发到 GitHub、公开演示或 Issue。

## 每一步能拿到什么

| 你提供的内容 | 返回结果 |
| --- | --- |
| 一份简历或一段项目经历 | 一句话定位、具体优势及出处、简历弱点、改写文案、相邻职业方向 |
| 地区偏好和限制条件，可选 | 岗位原文、核验日期、优先级、进入面试的理由、可能被质疑之处 |
| 一个满足关键条件的岗位 | 定制简历、可复制的申请回答、打印版、面试追问和官方入口 |
| 一条简短的进度反馈 | 记录材料版本、投递结果、面试阶段、待核实项和下一步 |

**什么时候可以停改？** 如果关键证据只在面试笔记里，初筛的人就看不到。[复核指南](skills/job-search/references/choices.md)和[本地检查脚本](skills/job-search/scripts/next_move.py)会比对必备条件和简历里的证据索引。再由本人核对表述和雇主要求。下一次改动已经无法影响判断时，就进入最终审核。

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
| [career-interview](skills/career-interview/SKILL.md) | 只做一次简短的职业探索访谈，用我的回答修正方向。 |
| [resume-evidence](skills/resume-evidence/SKILL.md) | 方案是我提的，负责人批准，团队推广。怎样准确写出我的个人贡献？ |
| [shortlist-jobs](skills/shortlist-jobs/SKILL.md) | 我想转行。哪些其他团队也在解决类似问题？找一个看起来匹配、实际应当跳过的岗位。 |
| [track-applications](skills/track-applications/SKILL.md) | 哪几份有回执，哪几份还没确认？下一场面试最可能追问哪件事？ |

## 在本地运行虚构示例

运行 `python3 benchmarks/conversation.py`，看一次澄清、一次偏好变化和一次纠正如何分别影响结论。联网检索和语义判断由助手完成。[可选的本地检查](skills/job-search/references/interview-format.md)只处理整理好的证据。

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

[本地操作示例（英文）](GUIDE.md#bring-your-own-search) · [岗位筛选格式](docs/shortlist.md) · [进度记录命令](docs/ledger.md) · [申请前检查](skills/track-applications/references/submission.md)

如果碰到容易误判的情况，欢迎用[虚构案例](https://github.com/alfiezgx-dev/job-search-skills/issues/new?template=example.md)说明你期待的判断。觉得有帮助，可以点 Star 收藏。
