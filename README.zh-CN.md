# 求职有据 · Job Search with Receipts

**从你做过的事里发现容易错过的岗位，看清每项推荐的依据。**

[**试试互动案例 →**](https://alfiezgx-dev.github.io/job-search-skills/hour.html?lang=zh&time=60&floor=38&proof=1) · [用自己的简历开始](#开始使用) · [English](README.md)

“我培训过同事，教他们给读者发预约提醒。”凭这段经历，可以去做服务设计师吗？

关键在于，**提醒时间是谁定的？** 示例中的服务设计岗要求应聘者亲自做过这类决定。如果是小林定的，就值得优先准备。如果是主管定的，小林仍然有扎实的培训经验，可以优先考虑培训协调员。

[打开虚构案例](https://alfiezgx-dev.github.io/job-search-skills/hour.html?lang=zh&time=60&floor=38&proof=1)，把“小林自己”切换为“主管”。薪资底线和准备时间都不变，看看推荐为什么会变。无需注册或上传简历。

## 在线体验

| 你关心的问题 | 可以先试试 |
| --- | --- |
| 团队成果里，哪部分能算作我的贡献？ | [用一分钟体验职业访谈](https://alfiezgx-dev.github.io/job-search-skills/interview.html?lang=zh) |
| 多确认一条经历，哪些岗位就值得考虑？ | [对比 12 个虚构岗位](https://alfiezgx-dev.github.io/job-search-skills/decisions.html?lang=zh) |
| 哪些经历写进简历，经得起面试追问？ | [查看英文简历样例和依据](https://alfiezgx-dev.github.io/job-search-skills/packet.html) |
| 今天先准备哪几份申请？ | [为 2–6 个岗位分配时间](https://alfiezgx-dev.github.io/job-search-skills/plan.html?lang=zh) |

在线演示使用虚构案例或匿名输入。要查找真实岗位，可以在 Codex 或 Claude Code 中用中文讲一段经历，或提供一份脱敏简历。助手会寻找你可能没想过的职称，核对岗位要求、你的经历和薪资预期，再准备英文申请草稿。尤其适合英国、美国的公开招聘机会。

## 开始使用

**无需安装也能试。** 在私人对话中附上一小段脱敏经历、两份职位描述，再复制这段话。

> 哪个岗位我更有说服力？帮我写一句面试时经得起追问的英文简历，指出一句应该删掉的表述，再问我一个最可能改变你建议的问题。我只有一小时，先准备什么？

**要从找岗位一路做到准备申请**，先查看[主流程](skills/job-search/SKILL.md)，再从可信的项目目录运行[安装工具](https://github.com/vercel-labs/skills)。

```sh
npx skills add alfiezgx-dev/job-search-skills --skill job-search
```

> 请用 $job-search 看我的脱敏简历，找最多三个值得争取的岗位，包括一个我可能想不到的职称。核对招聘原文、我的经历、薪资和历史申请。给出首选方案、放弃了什么、哪条事实会让你改主意。准备一份英文草稿给我审核，由我本人提交。

核验在招岗位需要联网。离线时可以提供职位描述。登录后才能查看的招聘、私域机会和内推容易遗漏。请勿把个人材料发到 GitHub。公开工具不会代投。

## 哪条事实会改变建议？

图书馆职员小林查过预约记录，也培训过同事发送提醒。下面是同一个虚构案例的三种结果。

| 条件变化 | 优先准备 | 为什么 |
| --- | --- | --- |
| [一小时，年薪底线 £34k](https://alfiezgx-dev.github.io/job-search-skills/hour.html?lang=zh) | 记录分析师 + 培训协调员 | 两份合计 55 分钟，意愿共 6 分。 |
| [底线提高到 £38k](https://alfiezgx-dev.github.io/job-search-skills/hour.html?lang=zh&time=60&floor=38&proof=1) | 服务设计师 | 记录分析师最高只给 £37k。设计师单份的意愿有 5 分。 |
| [更正由谁决定提醒时间](https://alfiezgx-dev.github.io/job-search-skills/hour.html?lang=zh&time=60&floor=38&proof=0) | 培训协调员 | 做设计决策的是主管。小林依然能证明自己做过培训。 |

## 安排下一小时

[![一小时，三个岗位。比较 A 和 B 加 C，再改一下时间。](docs/plan-card-zh.png)](https://alfiezgx-dev.github.io/job-search-skills/plan.html?lang=zh)

**花 30 秒试一次。** 打开[在线规划](https://alfiezgx-dev.github.io/job-search-skills/plan.html?lang=zh)，把 60 分钟改成 75 分钟，首选从 B + C 变成 A + C。再把份数限制为一份，首选就变成 A。你也可以用字母代替自己的 2–6 个岗位。页面只在内存中计算，不会上传这些输入。

规划器会把意愿分相加。如果你只想全力争取最喜欢的岗位，就把份数设为一份。**分数无法预测面试概率。**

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
