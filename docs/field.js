"use strict";

// The fixed vacancy and initial evidence come from examples/assessment.json.
// Only the two core examples, first aid evidence and history can vary here.
const copy = {
  en: {
    reset: "Reset", case: "Orchard Museum · Fictional case",
    title: "Would you ", question: "apply?",
    intro: "The School Visits Coordinator needs a first aid certificate valid on day one. Change one fact and see what happens.",
    first: "What’s their first aid status?",
    workshop: "Workshop only", certificate: "Valid certificate", late: "Can’t qualify in time",
    work: "Which library tasks can they document?",
    booking: "Resolved overlapping class bookings for study rooms.",
    class: "Led class discussions using photos of local landmarks.",
    history: "Application history", tracked: "Already applied to this opening",
    museum: "Orchard Museum", role: "School Visits Coordinator",
    action: "Next step", duties: "Core duties", bookings: "Resolve booking clashes",
    sessions: "Lead object-handling sessions", aid: "First aid requirement",
    direct: "Direct", transfer: "Transferable", missing: "No evidence", new: "New",
    pass: "Met", unknown: "Unknown", fail: "Unmet",
    actions: { verify: "Verify", review: "Review", tracked: "Tracked", skip: "Skip" },
    reasons: {
      unknown: "Both duties have supporting evidence. The workshop confirms training, but the museum still needs a certificate valid on day one.",
      checkAid: "Check for a certificate valid on day one.",
      certified: "The certificate checks out.",
      missingBooking: "Find an example of resolving a booking clash.",
      missingClass: "Find an example of guiding a class.",
      missingBoth: "Find examples for both duties, resolving booking clashes and guiding a class.",
      skip: "The candidate cannot qualify by the start date. Even a past application cannot change that deadline.",
      tracked: "Check the existing application to avoid a duplicate. The candidate’s work evidence stays the same.",
      review: "The certificate checks out and both duties have supporting evidence. Review the gaps in object handling and reporting."
    },
    summary: (a, b) => "Bookings — " + a + " · Classes — " + b,
    why: "See all five requirements and the evidence",
    rule: "To reach review for this new opening, the candidate needs a valid certificate and direct or transferable experience for each core duty.",
    fixed: "The listing and weekday schedule check out. Organising visits and teaching both fit the candidate’s goal.",
    c1: "C1 · Core · Resolve booking clashes",
    c2: "C2 · Core · Run object-handling sessions",
    i1: "I1 · Important · Report monthly attendance",
    h1: "H1 · Required · First aid certification",
    p1: "P1 · Preferred · Read music",
    bookingNote: "CV line 4 shows the same kind of room conflict at the library.",
    classNote: "CV line 6 shows guided observation of photographs. Handling collection items remains unproven.",
    absent: "No example in the selected evidence.",
    reporting: "No monthly reporting example. This gap remains even with a valid certificate.",
    firstAid: {
      transfer: "CV line 9 confirms a workshop last year. It leaves certification and validity open.",
      direct: "The candidate holds a certificate valid through the start date.",
      conflict: "The candidate confirms they cannot obtain a certificate by the start date."
    },
    music: "No evidence of reading music. The museum lists this as desirable for music events.",
    local: "Fictional data only. Choices stay in this page.", next: "Try a career change →"
  },
  zh: {
    reset: "重置", case: "果园博物馆 · 虚构案例",
    title: "这份工作，", question: "你投吗？",
    intro: "学校参访协调员必须在入职当天持有有效的急救证书。试着改动一项事实，看看下一步会有什么变化。",
    first: "关于急救资质，候选人能确认什么？",
    workshop: "仅参加过培训", certificate: "证书届时有效", late: "来不及取证",
    work: "在图书馆做过的哪些事有据可查？",
    booking: "解决了多个班级预订同一间自习室的时间冲突。",
    class: "用当地地标的照片引导学生观察和讨论。",
    history: "申请记录", tracked: "已经申请过这个岗位",
    museum: "果园博物馆", role: "学校参访协调员",
    action: "下一步", duties: "核心工作", bookings: "解决预约冲突",
    sessions: "带领学生接触和观察馆藏实物", aid: "急救资质",
    direct: "直接相关", transfer: "经验可迁移", missing: "暂无证据", new: "尚未申请",
    pass: "符合", unknown: "待确认", fail: "不符合",
    actions: { verify: "先核实", review: "进一步评估", tracked: "已记录", skip: "跳过" },
    reasons: {
      unknown: "两项核心工作都有相关经验。培训记录只能证明参加过课程，还需要确认急救证书在入职当天是否有效。",
      checkAid: "先核实入职当天是否持有有效的急救证书。",
      certified: "急救证书符合要求。",
      missingBooking: "还需提供解决预约冲突的实例。",
      missingClass: "还需提供带领学生开展活动的实例。",
      missingBoth: "还需分别提供解决预约冲突和带领学生开展活动的实例。",
      skip: "候选人确认无法在入职前取得急救证书。即使投过简历，这项硬性条件依然无法满足。",
      tracked: "先查看已有申请，避免重复投递。申请记录会改变下一步，工作经验证据保持不变。",
      review: "急救证书符合要求，两项核心工作也都有相关经验。申请前再看看接触馆藏实物和编写月报方面还缺哪些证据。"
    },
    summary: (a, b) => "预约 — " + a + " · 带课 — " + b,
    why: "查看全部五项要求及对应证据",
    rule: "首次申请这个岗位时，候选人须持有有效的急救证书，且两项核心工作都要有直接相关或可迁移的经验，才能进入评估环节。",
    fixed: "招聘信息和工作日排班已核实。组织学校参访和参与教学也符合候选人的求职目标。",
    c1: "C1 · 核心工作 · 解决预约冲突",
    c2: "C2 · 核心工作 · 带领学生观察馆藏实物",
    i1: "I1 · 重要工作 · 每月汇报参访人数",
    h1: "H1 · 硬性条件 · 有效的急救证书",
    p1: "P1 · 加分项 · 识谱",
    bookingNote: "简历第 4 行记录了在图书馆解决同类场地预约冲突的经历。",
    classNote: "简历第 6 行表明候选人能引导学生观察照片。能否带学生接触和观察馆藏实物仍需确认。",
    absent: "选中的经历里没有对应实例。",
    reporting: "没有编写月报的例子。即使急救证书有效，这项经验仍待确认。",
    firstAid: {
      transfer: "简历第 9 行仅证实去年参加过急救培训，是否取得证书、证书是否有效仍不清楚。",
      direct: "候选人持有入职当天仍有效的急救证书。",
      conflict: "候选人确认无法在入职前取得急救证书。"
    },
    music: "暂无识谱经历。博物馆将这项技能列为音乐活动的加分项。",
    local: "仅使用虚构数据。选择只在当前页面生效。", next: "试试转行练习 →"
  }
};

const byId = id => document.getElementById(id);
let language = /^zh(?:-(?:cn|hans(?:-cn)?))?$/i.test(new URLSearchParams(location.search).get("lang")) ? "zh" : "en";

// Mirrors the reachable branches of assessment.assess() with fixed, passing gates.
function assess(aid, booking, teaching, tracked) {
  const bothSupported = booking && teaching;
  const eligibility = { conflict: "fail", transfer: "unknown", direct: "pass" }[aid];
  let action = "review";
  if (eligibility === "fail") action = "skip";
  else if (tracked) action = "tracked";
  else if (eligibility === "unknown" || !bothSupported) action = "verify";
  if (action !== "verify") return { eligibility, action, reasons: [action] };
  if (bothSupported) return { eligibility, action, reasons: ["unknown"] };
  const missing = booking ? "missingClass" : teaching ? "missingBooking" : "missingBoth";
  return { eligibility, action, reasons: [eligibility === "pass" ? "certified" : "checkAid", missing] };
}

function showState(id, state, value = copy[language][state]) {
  const element = byId(id);
  element.dataset.state = state;
  element.textContent = value;
}

function render() {
  const t = copy[language];
  const aid = document.querySelector('[name="aid"]:checked').value;
  const booking = byId("booking").checked;
  const teaching = byId("class").checked;
  const tracked = byId("tracked").checked;
  const { eligibility, action, reasons } = assess(aid, booking, teaching, tracked);
  showState("action", action, t.actions[action]);
  byId("reason").textContent = reasons.map(key => t.reasons[key]).join(language === "zh" ? "" : " ");
  showState("c1", booking ? "direct" : "missing");
  showState("c2", teaching ? "transfer" : "missing");
  byId("workSummary").textContent = t.summary(byId("c1").textContent, byId("c2").textContent);
  showState("eligibility", eligibility);
  showState("history", tracked ? "tracked" : "new", tracked ? t.actions.tracked : t.new);
  const notes = byId("notes");
  notes.replaceChildren();
  for (const [label, note] of [
    [t.c1, booking ? t.bookingNote : t.absent],
    [t.c2, teaching ? t.classNote : t.absent],
    [t.i1, t.reporting], [t.h1, t.firstAid[aid]], [t.p1, t.music]
  ]) {
    const term = document.createElement("dt");
    const detail = document.createElement("dd");
    term.textContent = label;
    detail.textContent = note;
    notes.append(term, detail);
  }
}

function translate() {
  const zh = language === "zh";
  document.documentElement.lang = zh ? "zh-CN" : "en";
  for (const element of document.querySelectorAll("[data-copy]")) {
    element.textContent = copy[language][element.dataset.copy];
  }
  document.title = document.querySelector("h1").textContent + " · Job Search with Receipts";
  byId("lang").lang = zh ? "en" : "zh-CN";
  byId("lang").textContent = zh ? "English" : "中文";
  byId("next").href = zh ? "explore.html?lang=zh" : "explore.html";
  render();
}

byId("lang").addEventListener("click", () => {
  language = language === "zh" ? "en" : "zh";
  translate();
  if (location.protocol !== "file:") {
    history.replaceState(null, "", location.pathname + (language === "zh" ? "?lang=zh" : ""));
  }
});
byId("reset").addEventListener("click", () => {
  for (const input of document.querySelectorAll(".controls input")) input.checked = input.defaultChecked;
  render();
});
document.querySelector(".controls").addEventListener("change", render);
translate();
document.querySelector("nav").hidden = false;
document.querySelector("main").hidden = false;
