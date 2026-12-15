'use strict'

if (typeof planEngine !== 'undefined') {
  const get = id => document.getElementById(id)
  const letters = 'ABCDEF'
  const sample = [[50, 5], [30, 3], [25, 3]]
  const rows = new Map()
  let zh = /^zh(?:-(?:cn|hans(?:-cn)?))?$/i.test(new URLSearchParams(location.search).get('lang'))
  const say = (en, cn) => zh ? cn : en
  const mins = n => say(n + ' min', n + ' 分钟')
  const score = n => say(n + (n === 1 ? ' point' : ' points'), n + ' 分')
  const names = plan => plan.keys.join(' + ')
  const hasSecondary = eligible => Object.values(eligible).some(job => job.priority === 'secondary')
  const labels = {
    practiceTitle: ['What would I get to practise?', '这份工作能让我练到什么？'],
    practiceExample: ['Try an example', '试一试'],
    practiceStory: ['You’ve tested booking reminders and trained staff. Two fictional libraries are hiring a Service Lead. You’d take either job and have 30 minutes for one application.',
      '两家虚构的图书馆都在招服务主管。你做过预约提醒实验，也培训过同事。两个岗位你都愿意投，手头的 30 分钟只够准备一份。'],
    practiceGoal: ['Which would you like to do every week?', '你希望每周都能做哪件事？'],
    trial: ['Design trials', '设计实验'], coach: ['Coach staff', '培训同事'],
    practiceHint: ['Changing the example leaves your plan below untouched.', '切换示例不会改变下方的申请计划。'],
    northbank: ['Choose which reminder times to test each week and measure missed bookings.',
      '每周决定测试哪些提醒时段，观察预约后未到场的人数。'],
    cobalt: ['Coach new staff every week on a reminder schedule set by head office.',
      '每周指导新同事按总部定好的时间发送提醒。'],
    kicker: ['Application planner', '申请时间规划'],
    title: ['Which applications', '今天先准备'],
    accent: ['fit today?', '哪几份申请？'],
    intro: ['Use letters for 2–6 jobs. Replace the examples with the minutes still needed and your interest in each job.',
      '用字母代表 2–6 个岗位。把示例改成你还需要的准备时间，以及你有多想做这份工作。'],
    fit: ['See how a CV changes the shortlist →', '改一句经历，看推荐怎么变 →'],
    interview: ['Try a career interview →', '体验职业访谈 →'],
    available: ['Available minutes', '可用分钟数'],
    maxJobs: ['Max. applications', '最多准备几份'],
    job: ['Job', '岗位'], mins: ['Minutes', '剩余分钟'], interest: ['Interest', '意愿'], status: ['Status', '状态'],
    ready: ['Priority', '优先准备'], secondary: ['Secondary', '备选可投'], check: ['Check first', '待核实'],
    tracked: ['Sent / waiting', '已投或等回执'], skip: ['Skip', '不想做'],
    reset: ['Reset example', '重置示例'],
    guide: ['Rate interest from 1 (low) to 5 (high). Choose “Secondary” for a job you’d apply to if time allows. If eligibility or pay needs checking, choose “Check first”.',
      '意愿从 1 分（低）到 5 分（高）。有余力就愿意投的岗位选“备选可投”。资格或薪资还没核实的岗位选“待核实”。'],
    privacy: ['No account or CV. This page never saves or sends your inputs. Reload to reset.',
      '无需账号或简历。此页不保存、不上传你的输入，刷新即重置。'],
    recommendation: ['Prepare today', '今天准备'],
    method: ['Priority points come first. Secondary points break ties. Scores don’t predict hiring odds.',
      '先比优先岗位的意愿总分，同分时再比备选岗位。分数不能预测录取率。'],
    next: ['First step', '第一步'], compare: ['Runner-up', '次选方案'],
    change: ['What would change the plan?', '什么情况下会改选？'],
    later: ['Set aside today', '今天先搁置'],
    copy: ['Copy plan', '复制计划'],
    assistant: ['Use with an assistant →', '带到私人助手 →'],
    demo: ['Try a fictional salary check →', '试试虚构案例中的薪资核验 →'],
    issue: ['Feedback on GitHub · fictional cases only', '在 GitHub 上反馈 · 请只用虚构案例'],
    star: ['Helpful? Star on GitHub ☆', '有帮助？在 GitHub 上点个 Star ☆']
  }

  // Both jobs are eligible and equally attractive. Change only the weekly task.
  // Keep the example separate from the editable rows and the copied plan.
  function practise(trial) {
    get('trial').setAttribute('aria-pressed', String(trial))
    get('coach').setAttribute('aria-pressed', String(!trial))
    const {jobs, first} = planEngine.weeklyWork(trial ? 'trial' : 'coach')
    for (const [key, job] of Object.entries(jobs)) {
      const badge = get('priority-' + key)
      badge.dataset.priority = job.priority
      badge.textContent = say(...labels[job.priority === 'primary' ? 'ready' : 'secondary'])
    }
    get('practice-result').textContent = first === 'A'
      ? say('Start with Northbank. You choose the next trial. At Cobalt, head office sets the timing.', '先准备 Northbank。你能决定下一轮实验测什么。Cobalt 的提醒时间由总部定。')
      : say('Start with Cobalt. You coach new starters every week. Northbank leaves that open.', '先准备 Cobalt。你每周都能带新人。Northbank 没写明谁负责培训。')
  }

  function addRow(minutes = 30, points = 3) {
    const key = letters[rows.size]
    const row = get('row').content.firstElementChild.cloneNode(true)
    row.querySelector('span').textContent = key
    const [cost, interest, status] = row.querySelectorAll('input, select')
    cost.id = 'minutes-' + key
    cost.value = minutes
    interest.id = 'interest-' + key
    for (let i = 1; i <= 5; i++) interest.add(new Option(i, i))
    interest.value = points
    status.id = 'status-' + key
    for (const value of ['ready', 'secondary', 'check', 'tracked', 'skip']) status.add(new Option('', value))
    rows.set(key, {row, cost, interest, status})
    get('jobs').append(row)
  }

  function reset() {
    rows.clear()
    get('jobs').replaceChildren()
    get('budget').value = 60
    get('slots').replaceChildren()
    for (const pair of sample) addRow(...pair)
    translate()
  }

  function translate() {
    document.documentElement.lang = say('en', 'zh-CN')
    const label = id => say(...labels[id])
    document.title = label('title') + say(' ', '') + label('accent') + ' · Job Search with Receipts'
    get('lang').textContent = say('中文', 'English')
    get('lang').lang = say('zh-CN', 'en')
    const repo = 'https://github.com/alfiezgx-dev/job-search-skills' + say('', '/blob/main/README.zh-CN.md')
    document.querySelector('.brand').href = repo
    if (get('star')) get('star').href = repo
    get('assistant').href = repo + say('#use-with-an-agent', '#开始使用')
    get('example').href = say('hour.html', 'hour.html?lang=zh')
    if (get('fit')) get('fit').href = 'hour.html?' + say('', 'lang=zh&') + 'time=60&floor=38&proof=1'
    if (get('interview')) get('interview').href = say('interview.html', 'interview.html?lang=zh')
    get('editor').setAttribute('aria-label', say('My jobs', '我的岗位'))
    for (const el of document.querySelectorAll('[data-i]')) el.textContent = label(el.dataset.i)
    practise(get('trial').getAttribute('aria-pressed') === 'true')
    for (const [k, {cost, interest, status}] of rows) {
      cost.setAttribute('aria-label', k + ' ' + label('mins'))
      interest.setAttribute('aria-label', k + ' ' + label('interest'))
      status.setAttribute('aria-label', k + ' ' + label('status'))
      for (const option of status.options) option.textContent = label(option.value)
    }
    const n = rows.size
    const slots = get('slots')
    const previous = Number(slots.value)
    slots.replaceChildren(new Option(say('No limit', '不限'), 0))
    for (let i = 1; i <= n; i++) slots.add(new Option(i, i))
    slots.value = Math.min(previous, n)
    get('add').disabled = n === letters.length
    get('remove').disabled = n === 2
    get('add').textContent = '+ ' + say('Add', '增加') + (letters[n] ? ' ' + letters[n] : '')
    get('remove').textContent = '− ' + say('Remove ', '移除 ') + letters[n - 1]
    render()
  }

  function valueText(eligible, plan) {
    if (!hasSecondary(eligible)) return score(plan.points)
    const {primary, secondary} = planEngine.scores(eligible, plan)
    return say('Priority ' + primary + ' · Secondary ' + secondary,
      '优先 ' + score(primary) + ' · 备选 ' + score(secondary))
  }

  function alternativeText(eligible, {chosen, alternative, tradeoff}) {
    if (!alternative) return say('No ready job fits these limits.', '当前限制下，没有能准备完的岗位。')
    if (!alternative.keys.length) return say('Only this job fits. You could keep the time free.', '只有这一份能安排下，也可以把时间留出来。')
    const other = names(alternative) + ' · ' + mins(alternative.minutes) + ' · ' + valueText(eligible, alternative)
    const top = planEngine.scores(eligible, chosen)
    const runner = planEngine.scores(eligible, alternative)
    const difference = top.primary - runner.primary
    if (difference > 0 && runner.secondary > top.secondary) {
      return other + say('. You gain secondary points but lose ' + difference +
        (difference === 1 ? ' priority point.' : ' priority points.'),
        '。备选岗位得分更高，但优先岗位少了 ' + score(difference) + '。')
    }
    const lost = tradeoff.gain.join(' + ')
    if (tradeoff.extra_points > 0) {
      return other + say('. You give up ' + lost + ' and lose ' + score(tradeoff.extra_points) + '.',
        '。要放弃 ' + lost + '，总意愿少 ' + score(tradeoff.extra_points) + '。')
    }
    if (chosen.minutes < alternative.minutes) {
      return other + say('. Same score, but takes ' + mins(-tradeoff.extra_minutes) + ' longer.',
        '。同分，多花 ' + mins(-tradeoff.extra_minutes) + '。')
    }
    return other + say('. An exact tie. Letter order breaks it.', '。意愿和用时都相同，按字母顺序选出首选。')
  }

  function condition(eligible, budget, slots, chosen) {
    const best = (time, cap) => planEngine.allocate(eligible, time, cap).chosen
    const threshold = planEngine.nextBudget(eligible, slots, chosen)
    if (threshold && threshold <= 1440) {
      const improved = best(threshold, slots)
      return say('At ' + mins(threshold) + ' (+' + mins(threshold - budget) + '), switch to ' +
        names(improved) + ' · ' + valueText(eligible, improved) + '.',
        '再多 ' + mins(threshold - budget) + '，总共 ' + mins(threshold) + '时，改选 ' +
        names(improved) + ' · ' + valueText(eligible, improved) + '。')
    }
    const uncapped = best(budget, rows.size)
    if (names(uncapped) !== names(chosen)) {
      return say('Remove the job limit to fit ', '取消份数限制，可改选 ') + names(uncapped) + ' · ' + valueText(eligible, uncapped)
    }
    if (!chosen.keys.length) return say('Check the terms and rule out duplicates before setting a priority.',
      '先核实申请条件、确认没有重复投递，再选“优先准备”或“备选可投”。')
    const shorter = chosen.minutes - 1
    if (shorter > 0) {
      const reduced = best(shorter, slots)
      if (reduced.keys.length) return say('With only ' + mins(shorter) + ', switch to ', '若只有 ' + mins(shorter) + '，改选 ') + names(reduced) + ' · ' + valueText(eligible, reduced)
    }
    return say('You need at least ' + mins(chosen.minutes) + ' to finish any ready job.',
      '要准备完任一可准备的岗位，至少需要 ' + mins(chosen.minutes) + '。')
  }

  function firstStep(eligible, order) {
    if (order.length) {
      const [k] = order
      return say('Start with ' + k + ' (' + mins(eligible[k].minutes) + '). Match one key requirement to a result you can demonstrate.',
        '先花 ' + mins(eligible[k].minutes) + ' 准备 ' + k + '。挑一条核心要求，配上一项你能举证的成果。')
    }
    for (const [k, {status}] of rows) {
      if (status.value === 'check') return say('Check the original listing for ' + k + ' before spending time on an application.',
        '先看 ' + k + ' 的原始招聘页，核实条件后再投入准备时间。')
    }
    if (Object.keys(eligible).length) return say('Reserve a longer work block or finish one small task and update the remaining minutes.',
      '另找一段更长的时间，或先完成一小步，再更新剩余分钟数。')
    return say('Keep the time free. Check any pending receipts before applying again.', '把时间留出来。再次申请前，先核实待确认的投递回执。')
  }

  function reason(job, spare, full) {
    switch (job.status.value) {
      case 'check': return say('Verify eligibility or pay first.', '先核实申请资格或薪资。')
      case 'tracked': return say('Already sent or awaiting a receipt. Avoid a duplicate.', '已投递或在等回执，避免重复提交。')
      case 'skip': return say('You chose to skip this job.', '你不想做这份工作。')
    }
    const prefix = job.status.value === 'secondary' ? say('Secondary option. ', '备选可投。') : ''
    if (full) return prefix + say('Adding it would exceed the job limit.', '再加一份会超过份数限制。')
    const extra = mins(job.cost.valueAsNumber - spare)
    return prefix + say('Adding this job would put you ' + extra + ' over budget.',
      '保留首选组合再加这一份，还差 ' + extra + '。')
  }

  function valid(input) {
    const ok = input.validity.valid && /^\d+$/.test(input.value)
    input.setAttribute('aria-invalid', String(!ok))
    return ok
  }

  function render() {
    get('feedback').textContent = ''
    get('plain').hidden = true
    get('plain').textContent = ''
    get('timeline').value = 0
    get('reasons').replaceChildren()
    const eligible = {}
    let ok = valid(get('budget'))
    for (const [k, {row, cost, interest, status}] of rows) {
      row.dataset.selected = 'false'
      cost.disabled = interest.disabled = !['ready', 'secondary'].includes(status.value)
      cost.removeAttribute('aria-invalid')
      if (cost.disabled) continue
      if (!valid(cost)) ok = false
      eligible[k] = {minutes: cost.valueAsNumber, points: Number(interest.value),
        priority: status.value === 'secondary' ? 'secondary' : 'primary'}
    }
    get('details').hidden = !ok
    if (!ok) {
      get('chosen').textContent = say('Check the time', '请检查时间')
      get('minutes').textContent = say('Enter whole minutes from 1 to 1440.', '请输入 1 到 1440 之间的整数分钟。')
      return
    }

    const budget = get('budget').valueAsNumber
    const slots = Number(get('slots').value) || rows.size
    const plan = planEngine.allocate(eligible, budget, slots)
    const chosen = plan.chosen
    const order = chosen.keys.slice().sort((a, b) =>
      Number(eligible[a].priority === 'secondary') - Number(eligible[b].priority === 'secondary') ||
      eligible[b].points - eligible[a].points || eligible[a].minutes - eligible[b].minutes)
    get('chosen').textContent = names(chosen) || say('Hold off', '暂缓准备')
    get('minutes').textContent = chosen.minutes + ' / ' + mins(budget) + ' · ' +
      mins(chosen.spare) + say(' free', ' 空余') + (hasSecondary(eligible) ? '\n' : ' · ') + valueText(eligible, chosen)
    get('action').textContent = firstStep(eligible, order)
    get('alternative').textContent = alternativeText(eligible, plan)
    get('condition').textContent = condition(eligible, budget, slots, chosen)
    get('skips').hidden = rows.size === chosen.keys.length
    get('timeline').max = budget
    get('timeline').value = chosen.minutes
    for (const [k, job] of rows) {
      if (chosen.keys.includes(k)) {
        job.row.dataset.selected = 'true'
      } else {
        const item = document.createElement('li')
        const id = document.createElement('strong')
        id.textContent = k
        item.append(id, ' ' + reason(job, chosen.spare, chosen.keys.length === slots))
        get('reasons').append(item)
      }
    }
    const schedule = order.map(k => k + ' ' + mins(eligible[k].minutes) +
      (eligible[k].priority === 'secondary' ? say(' (secondary)', '（备选）') : '')).join(' · ')
    get('plain').textContent = [
      schedule || get('chosen').textContent, get('minutes').textContent, get('action').textContent,
      say('Runner-up — ', '次选 — ') + get('alternative').textContent, get('condition').textContent,
      ...Array.from(get('reasons').children, el => el.textContent)
    ].join('\n')
  }

  get('copy').addEventListener('click', async () => {
    const plain = get('plain')
    const text = plain.textContent
    try {
      await navigator.clipboard.writeText(text)
      if (plain.textContent === text) get('feedback').textContent = say('Copied', '已复制')
    } catch {
      if (plain.textContent !== text) return
      get('feedback').textContent = say('Select and copy below.', '请选中下方文字复制。')
      plain.hidden = false
      plain.focus()
      window.getSelection().selectAllChildren(plain)
    }
  })
  get('editor').addEventListener('input', render)
  get('add').addEventListener('click', () => { addRow(); translate() })
  get('remove').addEventListener('click', () => {
    const k = letters[rows.size - 1]
    rows.get(k).row.remove()
    rows.delete(k)
    translate()
  })
  get('lang').addEventListener('click', () => {
    zh = !zh
    translate()
    // Only the language and public exercise anchor can survive. Never encode planner inputs.
    const anchor = location.hash === '#practice' ? '#practice' : ''
    if (location.protocol !== 'file:') history.replaceState(null, '', location.pathname + (zh ? '?lang=zh' : '') + anchor)
  })
  get('reset').addEventListener('click', reset)
  get('trial').addEventListener('click', () => practise(true))
  get('coach').addEventListener('click', () => practise(false))
  if (location.hash === '#practice') get('practice').open = true
  reset()
  get('missing').hidden = true
  get('lang').hidden = false
  document.querySelector('main').hidden = document.querySelector('footer').hidden = false
}
