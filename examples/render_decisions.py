"""Render only the fictional bilingual demonstration from the bundled cases."""
from datetime import date
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/job-search/scripts"))
import leverage
import shortlist

TODAY = date(2026, 4, 20)
LABELS = {
    "kite:17": ("服务设计主管", "Proposed the intervention", "有提出改善方案的证据"),
    "lumen:8": ("工作流程策略师", "Design and collaboration documented", "方案设计与协作均有据可查"),
    "loom:2": ("入职培训专员", "Needs a staff training example", "缺少培训员工的实例"),
    "studio:9": ("培训协调员", "Training responsibility unclear", "尚未确认本人承担培训职责"),
    "sail:25": ("推广实施主管", "Pilot results alone do not show coaching", "试点结果不能证明带教经验"),
    "oak:1": ("服务规划师", "Unclear who chose the timing", "尚未确认由谁选择提醒时间"),
    "tally:8": ("变革管理主管", "Needs both training and timing decisions", "培训和选择提醒时间两项均需核实"),
    "fern:41": ("实施主管", "Listing closed", "岗位已关闭"),
    "west:2": ("分馆协调员", "Outside the chosen sector", "求职者已排除图书馆行业"),
    "ink:88": ("项目专员", "Already in the tracker", "已在进度表中"),
    "moss:3": ("推广经理", "On-site days unresolved", "到岗天数仍需核实"),
    "hatch:6": ("成效分析师", "Incompatible work location", "工作地点不符合要求"),
}
COPY = {
    "Q1": ("Did Alex train staff?", "Alex 亲自培训过员工吗？",
           "Check who ran the sessions and what staff practised. A team rollout alone cannot establish that Alex trained anyone.",
           "核实谁主持培训、员工练习了什么。团队推广过这套流程，无法单独证明 Alex 亲自做过培训。"),
    "Q2": ("Who chose the timing?", "提醒时间是谁定的？",
           "Find out which schedules Alex compared and who chose the final one. Someone else could still have approved the pilot.",
           "核实比较过哪些提醒时间、谁作出选择。选择提醒时间和批准试点可以由不同的人负责。"),
    "Q3": ("Can we prove hours saved?", "能证实节省了多少工时吗？",
           "Check the time log before using the estimate. Even solid evidence would leave a location conflict at Hatch Studio.",
           "写进简历前须核对工时记录。即使数字属实，Hatch Studio 的工作地点仍不符合要求。"),
    "Q1 + Q2": ("What if both check out?", "两项都能证实呢？",
                "Confirm training and the choice of timing independently. One employer needs both. The other four need one or the other.",
                "分别核实培训职责和时间选择。四个岗位只缺其中一项，另一个岗位要求两项同时成立。"),
    "E1": ("Withdraw the design claim", "撤回提出方案的说法",
           "Suppose Alex observed the pilot but never proposed it. Revisit both drafts. Keep the team's rollout separate from Alex's own contribution.",
           "假如 Alex 只观察了试点，并未提出方案，两份材料都应复核。团队推广规模仍然要和个人贡献分开表述。"),
}


def model():
    def read(name):
        return json.loads((ROOT / "examples" / name).read_text(encoding="utf-8"),
                          object_pairs_hook=shortlist.unique_fields)
    search, plan = read("portfolio.json"), read("questions.json")
    rows = shortlist.evaluate(search, TODAY)["rows"]
    report = leverage.analyse(search, plan, TODAY)["hypothetical"]
    roles, scenarios = [], []
    for row in rows:
        key = row["key"]
        zh, reason, zh_reason = LABELS[key]
        roles.append(dict(id=key, company=row["company"], role=row["role"], role_zh=zh,
                          status=row["verdict"], reason=reason, reason_zh=zh_reason))

    def add(key, kind, jobs):
        title, zh, details, zh_details = COPY[key]
        scenarios.append(dict(id=key, kind=kind, title=title, title_zh=zh,
                              detail=details, detail_zh=zh_details, jobs=jobs))
    for q in report["questions"]:
        add(q["id"], "question", q["new_jobs"])
    best = report["best"]
    add(" + ".join(best["ids"]), "pair", best["new_jobs"])
    removal = next(w for w in report["withdrawals"] if w["claim"] == "E1")
    add("E1", "withdraw", removal["lost_jobs"])
    return dict(roles=roles, scenarios=scenarios)


def render():
    text = (ROOT / "assets/decisions.html").read_text(encoding="utf-8")
    return text.replace("__DATA__", json.dumps(model(), ensure_ascii=True).replace("<", r"\u003c"))


if __name__ == "__main__":
    (ROOT / "docs/decisions.html").write_text(render(), encoding="utf-8")
