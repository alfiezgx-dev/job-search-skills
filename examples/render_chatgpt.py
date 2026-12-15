#!/usr/bin/env python3
"""Build the bilingual TXT from the public skill's linked Markdown files only."""

from argparse import ArgumentParser
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/job-search"
VERSION = "v3.3.0"
OUTPUT = ROOT / "docs" / f"Job-Search-with-Receipts-ChatGPT-{VERSION}.txt"

INTRO = """求职有据  |  Job Search with Receipts  |  {version}
ChatGPT 对话参考版  /  Chat reference edition
https://github.com/alfiezgx-dev/job-search-skills/tree/main/skills/job-search

怎么用
在你自己的 ChatGPT 对话中上传这个文件，再附一份隐去姓名和联系方式的简历，或讲一段你亲手做过的事。还没想好目标职位也可以开始。

可直接复制
请参考附件《求职有据》，用中文和我做一次职业探索。先从我的经历找出一个我可能低估的能力，说清依据。每次只问我一个问题，帮我区分擅长的事和未来想常做的事。方向清楚后，用不同的职位名称和工作内容搜索，按我的目标地区核实最多三个在招岗位。给雇主官网链接，说明我能做哪些决定、还缺什么证据、什么会改变排序。如果我提供了投递记录，请分开列出新机会和需要跟进的旧岗位。不能联网时请说明，给我搜索词。投递由我本人完成。

English starter
Please use the attached Job Search with Receipts guide. Start with one strength I might overlook and the evidence for it in my story. Ask one question at a time about what I decided and what I want to do again. Once we have a direction, search by the work and by different job titles. Check up to three live roles in my preferred location. Link to each employer’s posting. Explain the decisions I would make, what evidence is missing and what would change the order. If I’ve shared application records, separate new opportunities from earlier leads to revisit. If you cannot browse, give me search terms. Leave submissions to me.

使用范围  /  Scope
下文收录公开主流程及 {count} 份参考文档。引用的相对路径对应本文件内同名的章节。未附 Python 脚本。按需要查阅，以对话方式完成可行步骤。请勿声称已安装工具、运行脚本或核实无法访问的岗位。只用通用关键词搜索，不要公开个人资料。
This file contains the public guide and {count} references. Relative document links refer to the sections below. Python scripts are not included. Use the relevant sections conversationally. Be clear about any checks that could not be run. Keep personal details out of searches and public posts.

目录  /  Contents"""


def render():
    main = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    links = set(re.findall(r"\]\((references/[a-z0-9-]+\.md)(?:#[^)]*)?\)", main))
    first = ("interview", "decision", "market-search", "discovery", "review",
             "pay", "work-rights", "application")
    order = [f"references/{name}.md" for name in first]
    paths = ["SKILL.md", *(p for p in order if p in links), *sorted(links.difference(order))]
    contents = [f"{i:02d}  {path}" for i, path in enumerate(paths, 1)]
    lines = [INTRO.format(version=VERSION, count=len(links)), *contents]
    rule = "=" * 54
    for title, path in zip(contents, paths):
        source = SKILL / path
        if source.resolve() != source:
            raise ValueError(f"Refusing a linked file outside the public source tree: {path}")
        lines.extend(["", rule, title, rule, "", source.read_text(encoding="utf-8").rstrip()])
    lines.extend(["", "", "LICENSE", "", (ROOT / "LICENSE").read_text(encoding="utf-8").rstrip(), ""])
    return "\n".join(lines).encode("utf-8")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail on a stale guide without writing")
    data = render()
    if parser.parse_args().check:
        if not OUTPUT.is_file() or OUTPUT.read_bytes() != data:
            parser.error("Stale download. Run python3 examples/render_chatgpt.py")
    else:
        OUTPUT.write_bytes(data)
    print(f"{OUTPUT.name} ({len(data):,} bytes)")
