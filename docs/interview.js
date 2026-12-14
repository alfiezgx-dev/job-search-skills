"use strict";

// Only the scripted choices live in memory. All advice is derived from the
// current prefix, so replaying a turn removes its downstream assumptions.
const byId = id => document.getElementById(id);
let zh = /^zh(?:-(?:cn|hans(?:-cn)?))?$/i.test(new URLSearchParams(location.search).get("lang"));
let answers = [];
let reviewing = false;
const t = (en, cn) => zh ? cn : en;

function labels() {
  return {
    reset: t("Reset", "重置"),
    label: t("Scripted conversation · 1 minute", "模拟对话 · 约 1 分钟"),
    title: t("Beyond the ", "走出"),
    accent: t("library", "图书馆"),
    intro: t("Play a library assistant weighing two museum jobs. This fictional demo can’t read your CV.",
      "假设你是图书馆助理，正在考虑两个博物馆岗位。案例纯属虚构，页面无法读取你的简历。"),
    sources: t("Read the CV and both job briefs", "查看简历和两份岗位说明"),
    cv: t("CV · Library assistant", "简历 · 图书馆助理"),
    lines: t("“I sent teachers a revised timetable after a double booking. I also flagged a shelf code that didn’t match the stock list.”",
      "“两个班的预约撞期后，我把调整后的时间表发给了老师。另一次，我发现架位编号和库存清单不符，并上报了差异。”"),
    a: t("Orchard Museum · School Visits Coordinator", "果园博物馆 · 学校参访协调员"),
    visits: t("Choose new slots for visiting classes. Most mornings involve calling teachers about last-minute changes.",
      "为来访班级重新安排时段。多数上午都要打电话给老师，沟通临时变更。"),
    b: t("Mill Museum · Collections Assistant", "磨坊博物馆 · 馆藏助理"),
    records: t("Check 50 tags a day against the register. Document discrepancies for a curator who decides what to correct.",
      "每天对照登记簿核查 50 个标签，记录差异，交由馆员决定如何更正。"),
    other: t("Something else", "其他情况"), skip: t("Skip", "跳过"), stop: t("Stop & review", "到此为止，查看小结"),
    evidence: t("CV wording supported so far", "目前有依据的简历表述"),
    unknown: t("What’s still open", "还要确认什么"),
    test: t("A 10-minute experiment", "用 10 分钟试一试"),
    resume: t("Resume conversation →", "继续对话 →"),
    history: t("Your answers", "你的回答"),
    replay: t("Editing an answer clears it and any later answers.", "修改某一项会清除这项和之后的回答，方便你重新选择。"),
    handoff: t("Try this privately with your own CV", "用自己的简历私下试一试"),
    prompt: t("Read my redacted CV privately. Check the work and industry evidence first, using generic public terms. Use one incident to compare a close role with a surprising one. Show the evidence and a competing explanation. Ask one question at a time about what I decided, what I enjoy and what would change my choice. Revise your advice as I answer. Finish with one honest CV line, an open question and a small experiment. Don’t apply.",
      "请私下阅读我隐去身份信息的简历，先用通用关键词查岗位和行业资料。从一件具体的事入手，对比一个相近岗位和一个意想不到的方向。给出依据和另一种可能的解释。每次只问一个问题，了解我决定了什么、喜欢做什么、什么会让我改变选择。根据回答调整建议。最后给出一句有依据的简历表述、一个待确认的问题和一项小实验。请勿投递。"),
    copy: t("Copy prompt", "复制提示词"),
    privacy: t("Fictional roles. Answers stay on this page and clear on reload.", "岗位纯属虚构。回答仅在当前页面生效，刷新后清除。"),
    next: t("Try your own sentence →", "用自己的一句话试试 →")
  };
}

function dialogue() {
  const [owner, preference] = answers;
  const ownership = {
    choose: t("You chose the slot. That gives the visits team a concrete scheduling example. The shelf check still supports collections.",
      "你选定了新时段。参访协调岗有了一个具体的排期实例，核对架位的经历仍然支持馆藏方向。"),
    relay: t("I’d lead with collections on evidence. You caught a mismatch yourself. For visits, I’d say you passed on a decision your supervisor made.",
      "只看证据，我会先考虑馆藏。差异是你发现的。谈到参访协调，我会写清楚是主管决定时段，你负责转达。"),
    other: t("Your part falls outside these examples. I’ll keep the message to teachers and leave the scheduling decision open. The shelf check still points to collections.",
      "你的分工不在选项里。先保留通知老师这件事，谁定了时段暂时留空。核对架位的经历仍指向馆藏。"),
    skip: t("I’ll leave the decision open. The CV supports contacting teachers and catching a mismatch. I’d explore the records check first.",
      "先不判断谁定了时段。简历能支持联系老师和发现差异。后者直接对应馆藏岗核对记录的工作。")
  };
  const trade = {
    visits: t("You’d enjoy arranging visits. At Orchard, most mornings involve last-minute calls to teachers. Mill offers a different routine, checking 50 tags a day.",
      "你喜欢安排参访。果园博物馆多数上午都要给老师打电话处理临时变化。磨坊博物馆的日常则是每天核查 50 个标签。"),
    records: t("You like tracing errors. At Mill you’d check 50 tags a day, and the curator would decide what to fix. At Orchard you’d choose times yourself, often at short notice.",
      "你喜欢追查差异。磨坊博物馆要求每天核查 50 个标签，由馆员决定怎么改。在果园博物馆，你能自己定时段，但常要临时调整。"),
    other: t("Your preferred task is outside this sample. Here are two trials, one with urgent calls and one with repeated checks. You can pass on both.",
      "你喜欢的任务不在这两个选项里。可以先体验一天，也可以暂时放下这两个方向。"),
    skip: t("I’ll leave enjoyment open. One job involves urgent calls most mornings. The other means checking 50 tags daily for someone else to approve corrections.",
      "先保留对兴趣的判断。一份工作多数上午要打紧急电话，另一份每天核查 50 个标签，由别人审批更改。")
  };
  return [
    {
      topic: t("Ownership", "实际分工"),
      insight: t("You spotted a mismatch between a shelf code and the stock list. That’s the kind of check collections needs. For school visits, sending teachers a timetable leaves one detail open.",
        "发现架位编号不符，已经能说明你有馆藏核对的相关经验。参访协调岗还差一个关键细节。你给老师发了新时间表，可能是自己定的，也可能只是转达。"),
      question: t("When two classes booked the same room, what did you do?", "两个班预约撞期时，你做了什么？"),
      choices: {
        choose: t("I compared the times and chose a new slot.", "我比较了可用时段，选定了新时间。"),
        relay: t("I passed on the time my supervisor chose.", "我把主管选定的时间转告了老师。")
      }
    },
    {
      topic: t("Enjoyment", "个人兴趣"), insight: ownership[owner],
      question: t("With equal pay, which task would you enjoy doing again next week?", "如果报酬相同，下周你还想做哪件事？"),
      choices: {
        visits: t("Find a new time with a teacher.", "和老师商量新的参访时间。"),
        records: t("Trace a mismatch in the records.", "追查记录里的差异。"),
        neither: t("I’d leave both tasks behind.", "两件事我都不想再做。")
      }
    },
    {
      topic: t("Trade-off", "取舍"), insight: trade[preference],
      question: t("Which workday would you try on those terms?", "考虑这些条件，你愿意体验哪种工作日？"),
      choices: {
        visits: t("Choose a slot and make the urgent calls.", "决定新时段并打电话紧急协调。"),
        records: t("Check 50 tags and refer errors to a curator.", "核查 50 个标签，把差异交给馆员。"),
        neither: t("I’d pass on both.", "这两种我都不选。")
      }
    }
  ];
}

function advice() {
  const [owner, preference, trial] = answers;
  const chose = owner === "choose";
  const definite = key => ["visits", "records", "neither"].includes(key);
  // A preference can justify a trial, never an employment claim. A decline
  // ends the exercise. With no preference, leave both paths open.
  const path = definite(trial) ? trial : trial === "other" ? "open" : definite(preference) ? preference : "open";
  const line = chose
    ? t("I compared times, chose a new slot after a double booking and sent teachers the revised timetable.",
        "两个班的预约撞期后，我比较可用时段，选定新时间，并把调整后的时间表发给老师。")
    : owner === "relay"
      ? t("After a double booking, I sent teachers the new time my supervisor chose.",
          "两个班的预约撞期后，我把主管选定的新时间转告了老师。")
      : t("I sent teachers a revised timetable after a double booking.", "两个班的预约撞期后，我把调整后的时间表发给老师。");
  const evidence = line + t(" I flagged a shelf code that didn’t match the stock list.", "我发现架位编号与库存清单不符，并上报了差异。");
  const change = definite(preference) && definite(trial) && preference !== trial
    ? t("You picked a different day to try. ", "考虑日常工作后，你改了主意。") : "";
  const lead = chose
    ? t("Choosing a slot supports visits. Catching a mismatch supports collections.", "选定时段能支持参访方向，发现差异能支持馆藏方向。")
    : t("The shelf check is the clearest match. Sending a timetable shows communication. I’d leave out any claim that you set the schedule.",
        "核查架位与馆藏工作最接近。发送时间表能体现沟通经历，还不能说是你决定了排期。");
  const paths = {
    visits: {
      direction: t("Try school visits first", "先试试学校参访协调"),
      why: chose
        ? t("Your choice fits a decision you’ve already made. Orchard needs someone who can pick a new time when plans collide.",
            "你选的工作里有你实际做过的决定。果园博物馆需要有人在安排冲突时选出新时段。")
        : t("Your choice points to visits, even though collections has stronger evidence. Start with a scheduling exercise before claiming that responsibility.",
            "你愿意试试参访协调，尽管馆藏方向的证据更强。先做一次排期练习，简历仍只写确实做过的事。"),
      uncertainty: (chose ? "" : t("An example of choosing the slot yourself is missing. ", "还缺你亲自决定时段的例子。")) +
        (trial === "visits"
          ? t("One trial can’t tell you whether urgent calls most mornings would suit you.", "体验一天还无法判断自己能否接受多数上午都要打紧急电话。")
          : t("Only pursue Orchard if frequent last-minute calls would suit you. That’s still open.", "是否能接受频繁的紧急电话仍待确认，能接受再考虑果园博物馆。")),
      experiment: t("Two classes want 10 am. One must leave at 11. The other can stay until noon. Schedule two hour-long visits in one room and rehearse a call. Continue if both fit and you’d repeat the call.",
        "两个班都想十点来，一个班十一点要走，另一个班能待到中午。用一间教室排两场各一小时的参访，模拟一次电话。安排可行且愿意再打一次电话，再继续探索。")
    },
    records: {
      direction: t("Try collections first", "先试试馆藏核查"),
      why: t("You picked records. Mill needs the same careful comparison you used on the shelf code. The curator decides what changes.",
        "你选了核查记录。磨坊博物馆需要的正是你核对架位编号时用过的比对方法。是否更改由馆员决定。"),
      uncertainty: t("One discrepancy tells us little about accuracy over 50 tags or how you’d feel about handing off every correction.",
        "一次发现差异，还看不出连续核查 50 个标签的准确度，也不清楚你是否喜欢把每项更正交给别人决定。"),
      experiment: t("Compare tags A1, B3, C4 with register entries A1, B8, C4. Write a note for the curator. Continue if someone could find the mismatch from your note and you’d try a longer batch.",
        "把标签 A1、B3、C4 与登记簿里的 A1、B8、C4 比对，写一条给馆员的说明。别人能凭说明定位差异，且你愿意再核查一批，就继续探索。")
    },
    neither: {
      direction: t("Set both roles aside", "暂时放下这两个岗位"),
      why: t("You declined both. Keep the work examples for a different search. ", "你暂时都不想选。保留这些经历，换个方向再找。") + lead,
      uncertainty: t("We don’t yet know which part of library work you’d like to keep.", "你想保留图书馆工作的哪一部分，还有待了解。"),
      experiment: t("Sketch a small display using three fictional book titles. Write one sentence explaining the selection. If you enjoy picking the theme, look for a role that lets you choose displays.",
        "用三个虚构书名设计一小块展台，写一句选书理由。如果你喜欢定主题，就找能自主策划展台的岗位。")
    },
    open: {
      direction: t("Keep the search open", "先保留更多可能"),
      why: lead,
      uncertainty: trial === "other" || preference === "other"
        ? t("Your alternative falls outside this script. I won’t assign either job to it.", "你的选择不在预设选项里，暂时无法对应到这两个岗位。")
        : t("There’s no clear choice yet. A work example alone can’t tell us which day you’d enjoy.", "选择还不明确。只看过去的工作实例，无法判断你喜欢哪种日常。"),
      experiment: t("Spend five minutes rescheduling two classes in one room, then five comparing tags A1, B3 with register entries A1, B8. Keep a task only if you can explain your decision and want another round.",
        "用五分钟给共用一间教室的两个班重新排期，再用五分钟把标签 A1、B3 与登记簿中的 A1、B8 比对。能解释自己的判断且还想再做，才继续尝试这类工作。")
    }
  };
  const picked = paths[path];
  return { path, ...picked, why: change + picked.why, evidence };
}

function complete() {
  return answers.length === 3 || answers[1] === "neither";
}

function select(key) {
  answers.push(key);
  reviewing = complete();
  render();
}

function render(focus = true) {
  const copy = labels();
  const turns = dialogue();
  const index = answers.length;
  const turn = turns[index];
  document.documentElement.lang = zh ? "zh-CN" : "en";
  document.title = copy.title + copy.accent + " · Job Search with Receipts";
  byId("lang").textContent = t("中文", "English");
  byId("lang").lang = t("zh-CN", "en");
  document.querySelector(".brand").href = "https://github.com/alfiezgx-dev/job-search-skills" + t("", "/blob/main/README.zh-CN.md");
  byId("next").href = t("explore.html", "explore.html?lang=zh");
  document.querySelectorAll("[data-copy]").forEach(node => node.textContent = copy[node.dataset.copy]);
  byId("conversation").hidden = reviewing;
  byId("review").hidden = byId("handoff").hidden = !reviewing;
  byId("resume").hidden = complete();
  byId("history").hidden = !index;
  byId("status").textContent = "";
  byId("stage").textContent = reviewing ? t("Your review", "对话小结")
    : t("Question ", "问题 ") + (index + 1) + "/3 · " + turn.topic;
  document.querySelectorAll(".meter i").forEach((item, i) => item.classList.toggle("on", i < index || (!reviewing && i === index)));

  byId("answers").replaceChildren();
  byId("insight").textContent = reviewing ? "" : turn.insight;
  byId("question").textContent = reviewing ? "" : turn.question;
  const summary = reviewing ? advice() : null;
  for (const id of ["direction", "why", "evidence", "uncertainty", "experiment"]) {
    byId(id).textContent = summary ? summary[id] : "";
  }
  byId("direction").dataset.path = summary ? summary.path : "";
  if (!reviewing) {
    for (const [key, label] of Object.entries(turn.choices)) {
      const button = document.createElement("button");
      button.textContent = label;
      button.dataset.answer = key;
      button.onclick = () => select(key);
      byId("answers").append(button);
    }
  }

  const list = document.querySelector("#history ol");
  list.replaceChildren();
  answers.forEach((key, i) => {
    const row = document.createElement("li");
    const text = document.createElement("span");
    const edit = document.createElement("button");
    text.textContent = turns[i].topic + " · " + (turns[i].choices[key] || copy[key]);
    edit.textContent = t("Edit", "修改");
    edit.setAttribute("aria-label", edit.textContent + " " + turns[i].topic);
    edit.dataset.edit = i;
    edit.onclick = () => {
      answers.length = i;
      reviewing = false;
      render();
    };
    row.append(text, edit);
    list.append(row);
  });
  document.querySelector("main").hidden = false;
  if (focus) {
    const heading = byId("stage");
    heading.focus({preventScroll:true});
    if (heading.getBoundingClientRect().top < 0 || matchMedia("(max-width:820px)").matches) {
      heading.scrollIntoView();
    }
  }
}

byId("sources").open = matchMedia("(min-width:821px)").matches;
byId("other").onclick = () => select("other");
byId("skip").onclick = () => select("skip");
byId("stop").onclick = () => { reviewing = true; render(); };
byId("resume").onclick = () => { reviewing = false; render(); };
byId("reset").onclick = () => {
  answers = [];
  reviewing = false;
  render(false);
  window.scrollTo(0, 0);
};
byId("lang").onclick = () => {
  zh = !zh;
  if (location.protocol !== "file:") {
    history.replaceState(null, "", location.pathname + (zh ? "?lang=zh" : ""));
  }
  render(false);
};
byId("copy").onclick = async () => {
  const prompt = byId("prompt");
  try {
    await navigator.clipboard.writeText(prompt.textContent);
    byId("status").textContent = t("Prompt copied.", "已复制提示词。");
  } catch {
    window.getSelection().selectAllChildren(prompt);
    byId("status").textContent = t("Copy the selected prompt manually.", "请手动复制选中的提示词。");
  }
};
render(false);
document.querySelector("nav").hidden = false;
