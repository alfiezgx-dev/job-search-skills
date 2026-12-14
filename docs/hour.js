'use strict'

{
  const en = {
    missing: 'Open this page alongside hour-data.js.',
    kicker: 'Three fictional jobs · No uploads',
    title: 'Which jobs deserve', accent: 'your next hour?',
    story: 'Alex spotted expired reservations at a library, checked the records and taught colleagues the reminder process. Change one detail to see which applications are worth preparing.',
    time: 'Minutes available for preparation', floor: 'Alex’s minimum gross annual base pay',
    proof: 'Who decided when to send the reminders?', alex: 'Alex', manager: 'The supervisor',
    reset: 'Reset example', jump: 'See the plan ↓', result: 'Prepare now', trade: 'The next best plan',
    a: 'Service Designer', b: 'Records Analyst', c: 'Training Coordinator',
    note: 'Alex assigned each job points for how much they wanted it. The plan maximises the total within the time limit. Ties go to the quicker plan. Points do not predict interviews.',
    mine: 'My jobs →', compare: 'Compare my own jobs →',
    private: 'Compare 2–6 jobs in your browser, or copy a prompt for your private assistant. The prompt leaves out the example.',
    copy: 'Copy prompt', share: 'Copy example link',
    prompt: 'Help me decide which applications to prepare. Keep my details private. Ask for the job descriptions, my time budget, priorities and a short account of my experience if missing. Check pay, work eligibility and evidence for each role. Flag anything uncertain. Show what fits, what I would give up and one fact that could change the plan. Do not apply.',
    copied: 'Prompt copied. Paste it into a private chat.', shared: 'Link copied with the fictional choices only.',
    manual: 'Select and copy the text below.',
    watch: 'What could change the next search?',
    feedback: '01 / Interview replies', early: 'A different result one week later',
    sample: 'The same four fictional applications, grouped by the kind of work. Each count shows interview invitations received by that day.',
    cutoff: 'Follow-up', delivery: 'Delivery', ops: 'Operations', short: 'Day 21', long: 'Day 28',
    silent: 'Operations overtakes delivery. Two applications per group are too few to pick a winner. Silence gives Alex no reason to lower a salary target.',
    horizon: '02 / A lead to investigate', new: 'Who handles missed reminders?',
    signal: 'A library has staff check missed reminders. A college has budgeted for booking exceptions. Automation may leave staff with a new task.',
    probe: 'Who decides when to intervene after a missed reminder? Staff or the booking software vendor?',
    next: 'Check who controls the rules in two public tenders. This lead has no confirmed vacancy.',
    interview: 'Try a career conversation →', repo: 'View on GitHub ↗',
    selected: '✓ Prepare', held: 'On hold', later: 'Defer', tooLong: 'Over time limit',
    evidence: 'Alex chose the timing, a decision this job requires.',
    records: 'Alex has checked reservation records for errors.',
    teaching: 'Alex has taught a new process to colleagues.',
    pay: 'Even the top of the range falls below the minimum.',
    proofHold: 'Sending the reminders does not show that Alex chose the timing.',
    none: 'No jobs fit', all: 'Every eligible job fits in this session.',
    wait: 'No other combination fits the time and requirements.',
    empty: 'Try adding time or checking the evidence. Keep any genuine pay requirement in place.',
    minutes: 'min', pts: 'pts'
  }
  const zh = {
    missing: '请将此页与 hour-data.js 放在同一目录下打开。',
    kicker: '三个虚构岗位 · 无需上传',
    title: '下一小时，', accent: '值得为哪些岗位做准备？',
    story: '图书馆职员小林发现有些预约过期了，于是核查记录，还教会同事如何发提醒。试着改一个条件，看看优先准备的申请会怎么变。',
    time: '能用多少分钟准备申请？', floor: '小林最低可接受的税前基本年薪',
    proof: '谁决定什么时候发提醒？', alex: '小林自己', manager: '主管',
    reset: '重置示例', jump: '查看安排 ↓', result: '优先准备', trade: '备选方案',
    a: '服务设计师', b: '记录分析师', c: '培训协调员',
    note: '小林事先给每个岗位打了意愿分。在时间允许的范围内优先选总分最高的组合，同分时选用时更短的。分数不能预测面试概率。',
    mine: '我的岗位 →', compare: '比较我自己的岗位 →',
    private: '在浏览器里比较 2–6 个岗位，或复制一段不含示例信息的提问，发给私人助手。',
    copy: '复制提问', share: '复制示例链接',
    prompt: '请私下帮我决定先准备哪些申请。若信息不足，请向我了解岗位描述、可用时间、个人偏好和简短经历。逐岗核对薪资、工作资格和可证明的经历，标出有待核实的条件。告诉我时间内能准备什么、要放弃什么，以及哪条事实会改变建议。请勿代投。',
    copied: '提问已复制，可粘贴到私人对话中。', shared: '链接已复制，仅包含虚构示例的选项。',
    manual: '请选择并复制下面的内容。',
    watch: '哪些新线索会改变下一轮搜索？',
    feedback: '01 / 面试反馈', early: '多等一周，结果就变了',
    sample: '追踪同样四份虚构的申请，看看截至当天，各有多少份收到了面试邀请。',
    cutoff: '跟进时间', delivery: '交付类', ops: '运营类', short: '第 21 天', long: '第 28 天',
    silent: '运营类后来居上，但每类只有两份申请，还不足以判断哪个方向更好。没有收到回复，也不能据此调低薪资预期。',
    horizon: '02 / 待验证的方向', new: '漏发了提醒，谁来处理？',
    signal: '一家图书馆安排员工核查遗漏的提醒，一所学院已为处理预约异常安排预算。常规提醒自动化后，处理异常可能成为员工的新任务。',
    probe: '漏发提醒后，谁有权决定何时介入？是员工，还是预约系统的供应商？',
    next: '查阅两份公开招标文件，弄清谁能制定规则。目前还没有证实有对应职位在招。',
    interview: '试试职业访谈 →', repo: '在 GitHub 上查看 ↗',
    selected: '✓ 优先准备', held: '暂缓', later: '下次再看', tooLong: '时间不足',
    evidence: '岗位要求自行决定提醒时间，小林有这段经历。',
    records: '小林有核查预约记录的经验。',
    teaching: '小林教过同事如何执行新流程。',
    pay: '薪资上限低于小林的底线。',
    proofHold: '小林只负责发出提醒，无法证明自己决定了发送时间。',
    none: '暂时没有合适的岗位', all: '时间足够准备所有符合条件的岗位。',
    wait: '当前时间和条件下，没有其他可行的组合。',
    empty: '可以多留些时间或核对经历，保留真实的薪资底线。',
    minutes: '分钟', pts: '分'
  }
  const jobs = {
    a: {name: 'Northbank', minutes: 50, points: 5, pay: '£40–46k', reason: 'evidence'},
    b: {name: 'Elm', minutes: 30, points: 3, pay: '£34–37k', reason: 'records'},
    c: {name: 'Cobalt', minutes: 25, points: 3, pay: '£39–42k', reason: 'teaching'}
  }

  const get = id => document.getElementById(id)
  const inputs = document.querySelectorAll('input[type="radio"]')
  const rows = document.querySelectorAll('[data-job]')
  const names = keys => keys.map(k => jobs[k].name).join(' + ')
  const total = (keys, field) => keys.reduce((sum, k) => sum + jobs[k][field], 0)
  const value = name => document.querySelector('input[name="' + name + '"]:checked').value
  const initial = new URLSearchParams(location.search)
  let chinese = /^zh(?:-(?:cn|hans(?:-cn)?))?$/i.test(initial.get('lang'))
  // Only accept values that appear on the fictional exercise's radio buttons.
  for (const input of inputs) {
    if (initial.get(input.name) === input.value) input.checked = true
  }

  function exampleQuery() {
    const query = new URLSearchParams({lang: chinese ? 'zh' : 'en'})
    for (const input of inputs) {
      if (input.checked) query.set(input.name, input.value)
    }
    return '?' + query.toString()
  }

  let copyAttempt = 0
  function clearCopy() {
    copyAttempt++
    get('notice').textContent = ''
    get('plain').hidden = true
    get('plain').textContent = ''
  }

  async function copy(share) {
    clearCopy()
    const attempt = copyAttempt
    const t = chinese ? zh : en
    // A local file path, a preview host or arbitrary query text must never leave the page.
    const text = share ? 'https://alfiezgx-dev.github.io/job-search-skills/hour.html' + exampleQuery() : t.prompt
    try {
      await navigator.clipboard.writeText(text)
      if (attempt === copyAttempt) get('notice').textContent = share ? t.shared : t.copied
    } catch {
      if (attempt !== copyAttempt) return
      get('notice').textContent = t.manual
      get('plain').textContent = text
      get('plain').hidden = false
      get('plain').focus()
    }
  }

  function render() {
    clearCopy()
    const url = exampleQuery() + (location.hash === '#plan' ? '#plan' : '')
    if (location.search + location.hash !== url) {
      try {
        history.replaceState(null, '', url)
      } catch {
        // Some offline viewers restrict history changes. Copy still builds a fresh link.
      }
    }
    const t = chinese ? zh : en
    const time = Number(value('time'))
    const key = [time, value('floor'), value('proof')].join('-')
    const result = window.hourCases?.[key]
    get('missing').hidden = Boolean(result)
    document.querySelector('main').hidden = !result
    if (!result) return
    const {chosen, minutes, alternative, holds} = result
    const points = total(chosen, 'points')
    const free = time - minutes
    get('chosen').textContent = names(chosen) || t.none
    get('minutes').textContent = chinese
      ? '用时 ' + minutes + ' 分钟 · 剩余 ' + free + ' 分钟 · 意愿 ' + points + ' 分'
      : minutes + ' min used · ' + free + ' min left · ' + points + ' pts'
    get('used').setAttribute('stroke-dasharray', (100 * minutes / time) + ' 100')
    get('used-label').textContent = minutes

    let trade = chosen.length ? t.wait : t.empty
    if (chosen.length && alternative.length) {
      const dropped = names(chosen.filter(k => !alternative.includes(k)))
      const other = names(alternative)
      const mins = total(alternative, 'minutes')
      const pts = total(alternative, 'points')
      trade = chinese
        ? '改选 ' + other + ' 需要 ' + mins + ' 分钟，意愿共 ' + pts + ' 分。这样要放弃 ' + dropped + '。'
        : 'Prepare for ' + other + ' in ' + mins + ' minutes for ' + pts + ' points. You would give up ' + dropped + '.'
      if (pts === points) {
        trade += chinese ? ' 两个方案同分，优先方案更省时间。' : ' Both plans score equally. The first takes less time.'
      }
    } else if (chosen.length === Object.keys(jobs).length - Object.keys(holds).length && chosen.length) {
      trade = t.all
    }
    get('alternative').textContent = trade
    for (const row of rows) {
      const id = row.dataset.job
      const job = jobs[id]
      const hold = holds[id]
      const state = hold ? 'held' : chosen.includes(id) ? 'selected' : job.minutes > time ? 'tooLong' : 'later'
      row.dataset.state = state
      row.querySelector('.state').textContent = t[state]
      row.querySelector('.terms').textContent = [
        job.minutes + ' ' + t.minutes, job.pay, job.points + ' ' + t.pts
      ].join(' · ')
      const why = []
      if (hold === 'pay' || hold === 'both') why.push(t.pay)
      if (hold === 'proof' || hold === 'both') why.push(t.proofHold)
      row.querySelector('.why').textContent = why.length ? why.join(' ') : t[job.reason]
    }
  }

  function translate() {
    const t = chinese ? zh : en
    document.documentElement.lang = chinese ? 'zh-CN' : 'en'
    document.title = t.title + (chinese ? '' : ' ') + t.accent + ' · Job Search with Receipts'
    get('lang').hidden = false
    get('lang').textContent = chinese ? 'English' : '中文'
    get('lang').lang = chinese ? 'en' : 'zh-CN'
    const suffix = chinese ? '?lang=zh' : ''
    get('interview').href = 'interview.html' + suffix
    for (const link of document.querySelectorAll('.personal')) link.href = 'plan.html' + suffix
    const repo = 'https://github.com/alfiezgx-dev/job-search-skills'
    get('repo').href = document.querySelector('.brand').href = repo + (chinese ? '/blob/main/README.zh-CN.md' : '')
    for (const node of document.querySelectorAll('[data-i]')) node.textContent = t[node.dataset.i]
    render()
  }

  for (const input of inputs) input.addEventListener('change', render)
  get('copy').addEventListener('click', () => copy(false))
  get('share').addEventListener('click', () => copy(true))
  get('reset').addEventListener('click', () => {
    for (const input of inputs) input.checked = input.defaultChecked
    render()
  })
  get('lang').addEventListener('click', () => {
    chinese = !chinese
    translate()
  })
  translate()
}
