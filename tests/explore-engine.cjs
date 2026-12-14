'use strict'

// Run with node tests/explore-engine.cjs. No browser, package install or network.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const vm = require('node:vm')
const enginePath = require.resolve('../docs/explore-engine.js')
const engine = require(enginePath)
assert.equal(globalThis.ExploreEngine, engine)

// Also load it as a classic browser script, with neither require nor a DOM.
const page = vm.createContext({})
vm.runInContext(fs.readFileSync(enginePath, 'utf8'), page)
assert.deepEqual(Object.keys(page), ['ExploreEngine'])

const fields = 'id title action question bullet limit near far bridge challenge trial check'.split(' ').sort()
const en = engine.routes('en')
const zh = engine.routes('zh')
const ids = en.map(r => r.id)
assert.equal(new Set(ids).size, ids.length)
assert.ok(ids.length >= 10 && ids.length <= 13)
assert.deepEqual(zh.map(r => r.id), ids)
for (const lang of ['en', 'zh']) {
  const rows = engine.routes(lang)
  assert.equal(JSON.stringify(page.ExploreEngine.routes(lang)), JSON.stringify(rows))
  assert.equal(new Set(rows.map(r => r.far)).size, rows.length)
  for (const row of rows) {
    assert.deepEqual(Object.keys(row).sort(), fields)
    for (const value of Object.values(row)) {
      assert.equal(typeof value, 'string')
      assert.ok(value.trim())
      assert.doesNotMatch(value, /[;；<>]/)
    }
    assert.match(row.action, lang === 'en' ? /^I / : /^我/)
    assert.match(row.question, /[?？]$/)
    assert.match(row.trial, /20 (?:minutes|分钟)/)
    assert.doesNotMatch(row.bullet, /\d|%|approved|increased|reduced|improved|节省|提高|提升|批准/i)
    assert.notEqual(row.near, row.far)
    assert.deepEqual(engine.suggest(row.action, lang), [row.id], row.action)
    assert.deepEqual(engine.suggest(row.near, lang), [], row.near)
    assert.deepEqual(engine.suggest(row.far, lang), [], row.far)
  }
  rows[0].bullet = 'edited in a form'
  assert.notEqual(engine.routes(lang)[0].bullet, rows[0].bullet)
}

const cases = [
  ['I prioritised repair requests by urgency.', 'urgency'],
  ['我根据紧急程度调整维修工单的处理顺序。', 'urgency'],
  ['I checked item labels against the stock list.', 'checking'],
  ['我核对货架标签和库存清单。', 'checking'],
  ['I demonstrated a task to new volunteers.', 'teaching'],
  ['我给新来的志愿者示范操作。', 'teaching'],

  // A vague description can stay open until someone adds a concrete detail.
  ['整理衣物'], ['I put clothes back on shelves.'],
  ['我每天先看哪些衣服货架上只剩一件，或者同事说有客人在等，我就优先把这些送回去。', 'urgency'],
  ['I put those back first if a shopper was waiting.', 'urgency'],
  ['我只是每周把大家借走的书和登记表核对，发现有些人拿的版本不对，就标下来。', 'checking'],
  ['I checked the books people borrowed against the register and flagged the wrong editions.', 'checking'],
  ['我只把物品和记录对了一遍。', 'checking'],

  // Distinguish proposing rules, carrying them out and making a one-off decision.
  ['I prioritized tickets in order of urgency.', 'urgency'],
  ['I checked which jobs were urgent and moved them to the front.', 'urgency'],
  ['我按紧急程度排了工单，没有给维修员排班。', 'urgency'],
  ['I drafted a rule for late refunds.', 'policy'],
  ['我制定了退货审批规则，系统是同事搭的。', 'policy'],
  ['I followed the returns policy. I didn’t write it.', 'process'],
  ['我没决定先修哪一单，只是按主管给的步骤处理。', 'process'],
  ['我没有制定任何规则，只是按照已有的流程操作。', 'process'],
  ['I followed the checklist my supervisor had written.', 'process'],
  ['I ran the existing script using the team’s checklist.', 'process'],
  ['我运行了别人写的脚本。', 'process'],
  ['I wrote a Python script to automate the import.', 'automation'],
  ['我写了个脚本，自动汇总每天的订单。', 'automation'],
  ['I built a spreadsheet formula to flag late returns.', 'automation'],

  // The target of a lesson is not a second action. Class logistics belong separately.
  ['I scheduled training sessions. Someone else taught them.', 'scheduling'],
  ['我只负责排班。', 'scheduling'],
  ['我安排了培训时间，没有教新人。', 'scheduling'],
  ['I showed new staff how to schedule shifts.', 'teaching'],
  ['我只给新人示范了怎么排班。', 'teaching'],
  ['I taught volunteers to run an existing script.', 'teaching'],
  ['I scheduled training for volunteers but did not train them.', 'scheduling'],
  ['I coached new hires on check-in.', 'teaching'],

  ['Troubleshot a noisy speaker by swapping the cable.', 'troubleshooting'],
  ['我排查了打印机故障。', 'troubleshooting'],
  ['I summarised the workshop notes.', 'summarising'],
  ['我把访谈资料整理成简报。', 'summarising'],
  ['I forwarded the request to the next shift.', 'coordination'],
  ['我把客户的需求转交给了同事。', 'coordination'],
  ['I compared three venue options against our requirements.', 'research'],
  ['我对比了不同供应商的报价。', 'research'],
  ['I answered questions about the next step.', 'support'],
  ['我给顾客解答退换货问题。', 'support'],

  // Negation, corrections, other actors and mixed languages.
  ['I didn’t prioritise requests. I checked labels against the stock list.', 'checking'],
  ['I never trained staff and scheduled shifts.'],
  ['I did not teach anyone. My supervisor trained volunteers.'],
  ['我没教新人，只是安排了培训时间。', 'scheduling'],
  ['我只核对标签，并不负责按轻重缓急排序。', 'checking'],
  ['I trained volunteers. Correction, I only booked their shifts.', 'scheduling'],
  ['I taught volunteers. I actually just watched.'],
  ['我给新来的志愿者示范操作。更正，我只负责排班。', 'scheduling'],
  ['写错了，核对库存的是店长，我只负责给顾客解答退换货问题。', 'support'],
  ['我安排培训时间。Actually I checked labels against the list.', 'checking'],
  ['I watched my supervisor demonstrate the task to new volunteers.'],
  ['If I scheduled shifts, I would train new staff.'],
  ['我希望将来能培训新人。'],
  ['我们团队负责制定规则。'],
  ['I scheduled interviews and I taught interns. I never scheduled interviews.', 'teaching'],
  ['I prioritised tickets. 我核对库存清单。I taught staff. I scheduled shifts.', 'urgency', 'checking', 'teaching'],
  ['I trained staff and scheduled shifts. I trained staff again.', 'teaching', 'scheduling'],

  // A named person after a conjunction starts their own account of the work.
  ['I scheduled the sessions and Taylor trained the volunteers.', 'scheduling'],
  ['I checked the invoices, then Sam Lee scheduled the shifts.', 'checking'],
  ['I scheduled the sessions and Taylor also trained the volunteers.', 'scheduling'],
  ['我安排了培训时间，然后小林教了新人。', 'scheduling'],
  ['I scheduled the sessions and personally trained the volunteers.', 'scheduling', 'teaching'],
  ['I scheduled the sessions and I trained the volunteers.', 'scheduling', 'teaching'],
  ['我安排了培训时间，然后亲自教了新人。', 'scheduling', 'teaching'],

  // A local retraction keeps independent work and allows a replacement action.
  ['I scheduled the interns’ shifts. Scratch that, my manager did.'],
  ['I checked the invoices. I scheduled the sessions. Scratch that, my manager did.', 'checking'],
  ['I trained the volunteers. Scratch that. I scheduled their sessions.', 'scheduling'],
  ['我核对了发票。我安排了培训时间。收回上一句。', 'checking'],
  ['我安排了培训时间。撤回上一句，我只教了新人。', 'teaching'],

  // A role, an instruction or a report of someone else's work is not personal credit.
  ['The owner scheduled the weekend shifts. I only followed the checklist.', 'process'],
  ['领班安排了周末班次，我只是按清单通知大家。', 'process'],
  ['I copied the timetable the coordinator created for training sessions.'],
  ['我把师傅排好的班表贴在门口。'],
  ['I was told to check receipts against the ledger.'],
  ['我被要求核对发票。'],
  ['I took notes while a technician diagnosed the fault.'],
  ['我在旁边看师傅排查故障。'],
  ['I ran the macro written by my supervisor.', 'process'],
  ['我按主管制定的规则处理退货。', 'process'],
  ['I personally scheduled weekend shifts.', 'scheduling'],
  ['我给前台安排了会议时间。', 'scheduling'],

  ['I trained volunteers. I checked labels against a stock list. Our supervisor did that.', 'teaching'],
  ['I trained volunteers. Wait, that was Lee.'],
  ['I trained volunteers. Sorry, that was me.', 'teaching'],
  ['I trained volunteers. That was yesterday.', 'teaching'],
  // Ordinary corrections can retract a claim without repeating the action.
  ['I trained interns. No, the coordinator did that. I scheduled their sessions.', 'scheduling'],
  ['我教了新人。不对，带教的是师傅，我只安排培训时间。', 'scheduling'],
  ['I wrote a macro. That was someone else. I just ran the macro.', 'process'],
  ['我写了脚本。那是别人做的，我只运行脚本。', 'process'],
  ['I checked the invoices. It wasn’t me.'],
  ['我核对了发票。那不是我做的。'],
  ['I checked the invoices. I didn’t write the rules.', 'checking'],
  ['我核对了发票。规则是别人定的。', 'checking'],
  ['I trained interns. Someone else did that.'],
  ['我教了新人。是师傅教的。'],
  ['I was asked to review a tool built by contractors to automate registration.'],
  ['我运行了由同事写好的脚本。', 'process'],
  ['Requests were sorted by urgency.'],
  ['I was checking invoices against the log.', 'checking'],

  // Sparse descriptions and contact strings cannot be promoted to work claims.
  [null], [undefined], [{}], [42], [''], ['  '], ['🤷'], ['XYZ'.repeat(1500)],
  ['我核对了。'], ['我'], ['Training'], ['Operations manager'],
  ['I am a quality control coordinator.'], ['I am a policy analyst.'],
  ['培训主管，排班专员，自动化工程师'], ['我做过运营，也做过客服。'],
  ['<script>I taught volunteers</script> triage@example.org'],
  ['<img src=x onerror="I scheduled shifts">'],
  ['javascript:I taught volunteers'], ['+1 555 0100, training@example.org'],
  ['https://example.org/培训新人'], ['I trained staff. sample@example.org', 'teaching'],

  // Details about the author of an existing tool do not start a new personal claim.
  ['I ran a script written by analysts who trained volunteers.', 'process'],
  ['我只抄下由他人写好的脚本。'],
  ['I was asked to read a checklist written by interns who scheduled shifts.'],
  ['我按由他人制定的规则办事。', 'process']
]

for (const [text, ...expected] of cases) {
  for (const lang of ['en', 'zh']) {
    assert.deepEqual(engine.suggest(text, lang), expected, String(text))
    assert.deepEqual([...page.ExploreEngine.suggest(text, lang)], expected, String(text))
  }
}
console.log('Passed ' + ids.length + ' bilingual routes and ' + cases.length + ' matching cases in both environments.')
