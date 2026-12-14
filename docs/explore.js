// The private text lives only in this page. Share output is built from a separate,
// fixed vocabulary. No visitor text belongs in an address, an image or analytics.
(() => {
  'use strict'
  const $ = id => document.getElementById(id)
  const api = globalThis.ExploreEngine
  const site = 'https://alfiezgx-dev.github.io/job-search-skills/explore.html'
  const repo = 'https://github.com/alfiezgx-dev/job-search-skills'
  let zh = /^zh(?:-(?:cn|hans(?:-cn)?))?$/i.test(new URLSearchParams(location.search).get('lang'))
  const t = (en, cn) => zh ? cn : en
  const routes = () => api.routes(t('en','zh'))
  const route = id => routes().find(r => r.id === id)
  const initial = () => ({step:1, story:'', reply:'', id:'', sample:-1, first:[], hits:[],
    edited:{}, done:[false,false,false], test:'', again:'', answer:'', reflected:false, seconds:1200, end:0})
  let s = initial()
  let interval
  const make = (tag, cls, ...children) => {
    const node = document.createElement(tag)
    if (cls) node.className = cls
    node.append(...children)
    return node
  }
  const div = (cls,...args) => make('div',cls,...args)
  const p = (text,cls) => make('p',cls,text)
  const note = text => p(text,'note')
  const label = text => div('label',text)
  const h2 = text => make('h2','',text)
  const h3 = text => make('h3','',text)
  const btn = (text,fn,cls='primary') => {
    const b = make('button',cls,text)
    b.type = 'button'
    b.addEventListener('click',fn)
    return b
  }
  const named = (node,id) => { node.id = id; return node }
  const control = (tag,id,txt,cls='') => {
    const ref = named(make(tag),id)
    const title = make('label',cls,txt)
    title.htmlFor = id
    return [title,ref]
  }
  const box = (id,txt,value,rows,max,cls='title') => {
    const [title,area] = control('textarea',id,txt,cls)
    Object.assign(area,{value,rows,maxLength:max,autocomplete:'off',spellcheck:false})
    area.setAttribute('autocorrect','off')
    return [title,area]
  }
  const details = (summary,...nodes) => make('details','',make('summary','',summary),...nodes)
  const check = (text,checked,change) => {
    const item = make('input')
    item.type = 'checkbox'
    item.checked = checked
    item.addEventListener('change',()=>change(item.checked))
    return make('label','tick',item,make('span','',text))
  }
  const focus = node => { node.tabIndex = -1; node.focus({preventScroll:true}); node.scrollIntoView({block:'start'}) }
  const status = () => {
    const n = div('note')
    n.setAttribute('role','status')
    return n
  }
  function copy(text, read) {
    const feedback = status()
    const block = div('copybox')
    const b = btn(text,async () => {
      const value = read()
      feedback.replaceChildren()
      if (!value.trim()) { feedback.textContent = t('Write a line first.','请先写一条经历。'); return }
      try {
        await navigator.clipboard.writeText(value)
        feedback.textContent = t('Copied.','已复制。')
      } catch {
        if (!feedback.isConnected || read() !== value) return
        const [title,area] = box('manual-' + ++copy.num,t('Select and copy the text below.','请手动选择并复制。'),value,3,2000,'note')
        area.readOnly = true
        feedback.append(title,area)
        area.focus()
        area.select()
      }
    },'secondary')
    block.append(b,feedback)
    return block
  }
  copy.num = 0
  function privatePrompt(r) {
    return r
      ? t('My possible strength is ' + r.title.toLowerCase() + '. Ask me for one real example and challenge that reading. Compare ' + r.near + ' and ' + r.far + ' by daily work, opportunity cost and evidence of demand. Apply the same pay, start date, location and schedule constraints to both. Show the fallback if a colleague made the decision. Give me one defensible CV line. Check my constraints before searching for live roles. I will review and submit myself.',
          '我想核实自己是否擅长“' + r.title + '”。请先问我一个真实例子，主动寻找反例。比较' + r.near + '和' + r.far + '的日常工作、机会成本和需求依据。用同一组薪资、到岗、地点和工时限制筛选两者。若决定由同事做出，还能保留哪条路？给我一条经得起追问的简历表述。在搜索真实岗位前核实我的限制条件，申请由我本人审核和提交。')
      : t('I want to change fields. Ask me for a single task. Offer two possible readings and ask one question that allows a third answer. Then give me one accurate CV line, an unexpected direction, its strongest objection and a 20-minute experiment with invented inputs. Keep personal decisions distinct from team rules.',
          '我想转行。请先让我讲一件做过的事，提出两种解释，再问一个允许第三种答案的问题。听完后，给我一条真实简历表述、一个意外但有依据的方向、最强的反对理由和一项用虚构材料做的20分钟练习。区分个人做法和团队制度。')
  }
  function handoff(r) {
    const prompt = privatePrompt(r)
    return details(t('Continue in your own AI assistant','在自己的 AI 助手里继续'),
      div('stack',note(t('Copy this prompt into a private chat. Add only the details you want to share there. Your original text is excluded.',
        '把下面的提问复制到私人对话中，在那里自行补充愿意提供的细节。这里不会带上原文。')),p(prompt,'prompt'),
      copy(t('Copy prompt','复制提问'),()=>prompt)))
  }
  const examples = () => [
    [t('Repair queue','工单排序'),t('I prioritised repair requests by urgency.','我根据紧急程度调整维修工单的处理顺序。')],
    [t('Stock check','库存核对'),t('I checked item labels against the stock list.','我核对货架标签和库存清单。')],
    [t('Volunteering','志愿活动'),t('I demonstrated a task to new volunteers.','我给新来的志愿者示范操作。')]
  ]
  function screenOne() {
    const intro = div('intro', label(t('Career exploration   /   01','职业探索   /   01')),
      make('h1','',t('What did your','你的职位名称，'),make('br'), t('job title ',''),
        make('em','',t('leave out?','藏住了什么？'))),
      p(t('Describe one thing you did. Find a skill you may overlook and try it in a different job.',
        '写下一件你做过的小事。发现可能被低估的能力，再试试它能用在哪份工作里。')),
      div('pathsteps',t('One line','一句经历'),make('i'),t('One question','一个追问'),make('i'),t('Two paths','两个方向')))
    const [title,area] = box('story',t('What did you do?','你当时具体做了什么？'),s.story,3,280)
    area.placeholder = t('I checked item labels against the stock list.','例如，我核对货架标签和库存清单。')
    area.setAttribute('aria-describedby','safety')
    const error = status()
    error.className = 'error'
    const tag = div('stamp', t('Local only · No account','只在本页处理 · 无需注册'))
    const samples = examples().map(([name,value],i)=>btn(name,()=>{
      area.value = value
      area.dispatchEvent(new Event('input'))
      s.sample = i
      area.focus()
    },'chip'))
    area.addEventListener('input',()=>{
      s = {...initial(),story:area.value}
      $('clear').hidden = !s.story
      error.textContent = ''
      area.removeAttribute('aria-invalid')
    })
    const start = btn(t('Find the next question  →','看看该追问什么  →'),()=>{
      const story = area.value.trim()
      if (!/[\p{L}]/u.test(story) || story.length < 2) {
        area.setAttribute('aria-invalid','true')
        error.textContent = t('Add a short task or try an example.','请写一件做过的事，或试试下方例子。')
        area.focus()
        return
      }
      s.story = story
      s.first = s.hits = api.suggest(story,t('en','zh'))
      s.reply = ''
      go(2)
    },'primary wide')
    const card = div('paper stack',tag,title,area,
      named(note(t('Use a short, anonymous example. Leave out names, employers and contact details. No CV upload.',
        '只写一句脱敏经历，请略去姓名、雇主和联系方式。无需上传简历。')),'safety'),
      error,start,div('inline',make('span','mini',t('Try a sample','试用例子')),...samples),handoff())
    return div('grid start',intro,card)
  }
  const steps = name => div('steps',...[1,2,3].map(n=>make('i',n<=s.step?'on':'')),make('span','',name))
  const back = (text,n) => btn('←  '+text,()=>go(n),'link')
  const alternates = {urgency:'process',checking:'process',teaching:'coordination',scheduling:'urgency',
    policy:'process',automation:'process',process:'checking',troubleshooting:'support',
    summarising:'research',coordination:'scheduling',research:'summarising',support:'troubleshooting'}
  function choose(r) {
    const button = btn('',()=>{
      s = {...initial(),story:s.story,sample:s.sample,reply:s.reply,first:s.first,hits:s.hits,id:r.id}
      go(3)
    },'choice')
    button.append(div('',make('strong','',r.action),make('small','',r.title)))
    button.dataset.route = r.id
    return button
  }
  function screenTwo() {
    const source = s.first[0] && route(s.first[0])
    const q = source?.question || t('Think of the last time. What did you do yourself?','回想最近一次，你亲手做了哪一步？')
    const [title,area] = box('reply',t('Add or correct a detail (optional)','补充或更正一个细节（可选）'),s.reply,2,280)
    area.placeholder = t('I actually…','其实，我当时……')
    const choices = named(div('stack'),'choices')
    const missing = named(div('feedback'),'unmatched')
    const update = () => {
      const hasReply = Boolean(s.reply.trim())
      const hits = hasReply ? api.suggest(s.reply,t('en','zh')) : s.first
      s.hits = hits
      const ids = hits.length === 1 ? [hits[0],alternates[hits[0]]] : hits.slice(0,3)
      const unique = [...new Set(ids)].filter(id=>id && route(id))
      const remaining = routes().filter(r=>!unique.includes(r.id))
      const title = h3(t('Which step did you personally perform?','哪一步是你亲手做的？'))
      const rejected = btn(t('None of these / I’m unsure','都不符合 / 我还不确定'),()=>{
        missing.replaceChildren(p(t('Leave this claim open. Pick a recent task and describe what you touched, changed or handed over. A job title alone cannot settle it.',
          '这条经历先不下结论。换一件具体的事，写清你处理、修改或交付了什么。只看头衔很难判断。')),
          back(t('Try another example','换一件事'),1),handoff())
        focus(missing)
      },'link')
      const msg = !hits.length ? t('No clear match. Use a fresh example, or look through the actions below.','暂时没有明确匹配。可以换个例子，或查看下方的具体动作。')
        : hasReply && hits[0] !== s.first[0] ? t('Your detail suggests a different possibility. Only choose what you actually did.','补充细节后，出现了不同的可能。只选自己确实做过的事。')
        : t('These are possible readings. Choose only an action you can explain.','下面只是可能的解释，请只选能用实例说明的动作。')
      choices.replaceChildren(title,note(msg),
        note(t('If you observed someone else or passed on a decision, say what you did yourself. You can reject every suggestion.',
          '如果只是旁观或转达决定，请补充你本人做的事。所有选项都可以否定。')),div('',...unique.map(id=>choose(route(id)))),
        details(t('See other actions','看看其他可能'),div('',...remaining.map(choose))),rejected)
      missing.replaceChildren()
    }
    area.addEventListener('input',()=>{
      s.reply = area.value
      update()
    })
    update()
    return div('narrow stack',steps(t('02   /   Test a reading','02   /   核实经历')),
      make('h1','',q),p(s.story,'quote'),div('paper stack',title,area,choices,missing),
      back(t('Edit the first sentence','修改第一句'),1))
  }
  function evidence(r) {
    const key = t('en','zh')
    const [title,area] = box('bullet',t('A line to make your own','改写成你自己的经历'),s.edited[key] ?? r.bullet,3,480)
    const advice = status()
    const prompts = [
      t('I can explain every verb and its scope.','每个动词和职责范围，我都能用实例解释。'),
      t('I added a real task or object to the wording.','已写清真实的任务或处理对象。'),
      t('This line supports a key requirement for my target role.','这条经历能支持目标岗位的一项关键要求。')
    ]
    function update() {
      advice.textContent = !area.value.trim() ? t('Write one factual sentence.','请写下一句有事实依据的经历。')
        : !s.done[0] ? t('First check ownership. Keep only the work you did.','先核对分工，只写自己做过的部分。')
        : !s.done[1] || area.value.trim() === r.bullet ? t('Name the task or the item you handled. Leave out confidential details.','补上具体任务或处理对象，略去保密信息。')
        : !s.done[2] ? t('Check one job description before editing again.','先核对一份岗位描述，再决定是否要改。')
        : t('Stop polishing this line. Check the rest of the CV and the actual listing separately.','这句话可以先停改。请另行核对整份简历和真实岗位。')
    }
    const checks = prompts.map((txt,i)=>check(txt,s.done[i],v=>{s.done[i]=v;update()}))
    area.addEventListener('input',()=>{
      s.edited[key] = area.value
      checks.forEach((c,i)=>{ s.done[i]=false; c.querySelector('input').checked=false })
      update()
    })
    update()
    return div('paper stack',label(t('Your evidence','你的依据')),p(r.action,'lead'),note(r.limit),
      title,area,copy(t('Copy this line','复制这句话'),()=>area.value),
      details(t('Should I keep editing?','还要继续改吗？'),div('stack',...checks,advice)),
      details(t('Review the original words','回看你的原话'),p([s.story,s.reply].filter(Boolean).join('\n'),'quote')))
  }
  function paths(r) {
    const panel = div('panel paths stack',div('label',t('A close match','相近方向')),h3(r.near),
      div('rule label',t('An unexpected direction','跨领域探索')),h2(r.far),p(r.bridge),
      div('label',t('A hiring objection','招聘方可能追问')),p(r.challenge,'note'))
    const why = status()
    why.className = 'note'
    const [title,pick] = control('select','priority',t('What matters most now?','你当下最看重什么？'),'label')
    for (const [k,v] of [['',t('Compare the trade-off','看看取舍')],['now',t('Income soon','尽快有收入')],['grow',t('Learning something new','学习新能力')],['avoid',t('I want to stop doing this','我不想继续做这类事')]]) {
      const o = make('option','',v)
      o.value = k
      pick.append(o)
    }
    pick.value = s.priority || ''
    const draw = () => {
      s.priority = pick.value
      why.textContent = ({
        now:t('Look first for paid openings as a '+r.near+'. Check your minimum pay, start deadline, hours and location for both paths. Keep the paid search moving even if you try the exercise.',
          '先找“'+r.near+'”的有薪岗位。两个方向都要核实最低薪酬、最迟入职日、工时和地点。即使试做，也别耽误有薪岗位的申请。'),
        grow:t('Try the '+r.far+' task below before committing to training. Keep a paid search moving if time is tight. Change course if the task is unappealing.',
          '先试下方“'+r.far+'”的任务，再决定是否花时间培训。时间紧就同步寻找有薪工作。如果不喜欢这项任务，重新选方向。'),
        avoid:t('Set both suggestions aside. Keep the example as evidence and try a task you want to repeat.',
          '两个方向都先搁置。保留这段经历作为证据，换一件你愿意反复做的事再试。'),
        '':t('The closer role reuses a familiar task. The new setting may require extra training. Check who makes the decision and whether you would enjoy repeating it.',
          '相近方向能用上已有经验，跨领域可能需要额外培训。先核实谁做决定，也问问自己愿不愿意重复做。')
      })[s.priority]
      const practice = $('exercise')
      if (practice) {
        practice.hidden = s.priority === 'avoid'
        if (practice.hidden) pauseClock()
      }
    }
    draw()
    pick.addEventListener('change',draw)
    panel.append(title,pick,why,note(t('Illustrative roles only. No openings or future demand have been verified.','只提供方向示例，尚未核实岗位空缺或未来需求。')))
    return panel
  }
  function pauseClock() {
    if (s.end) s.seconds = Math.max(0,Math.ceil((s.end-Date.now())/1000))
    s.end = 0
    clearInterval(interval)
    if ($('clock')) showClock()
  }
  function showClock() {
    if (s.end) s.seconds = Math.max(0,Math.ceil((s.end-Date.now())/1000))
    if (s.seconds === 0) {clearInterval(interval);s.end=0}
    $('clock').textContent = String(Math.floor(s.seconds / 60)).padStart(2,'0') + ':' + String(s.seconds % 60).padStart(2,'0')
    $('timer').textContent = s.end ? t('Pause','暂停') : s.seconds === 0 ? t('Try again','再试一次') : s.seconds < 1200 ? t('Resume','继续') : t('Start timer','开始计时')
  }
  function exercise(r) {
    const clock = named(div('clock'),'clock')
    clock.setAttribute('role','timer')
    const button = named(btn('',()=>{
      if (s.end) pauseClock()
      else {
        if (!s.seconds) s.seconds = 1200
        s.end = Date.now()+1000*s.seconds
        showClock()
        interval = setInterval(showClock,500)
      }
    },'secondary'),'timer')
    const [title,area] = box('notes',t('Private scratchpad (optional)','私人草稿（可选）'),s.answer,3,2400,'note')
    area.addEventListener('input',()=>{s.answer=area.value})
    const after = status()
    after.className = 'feedback'
    const questions = [['test',t('Did your answer meet the check?','你的做法符合核对要点吗？')],['again',t('Would you like to do this regularly?','你愿意经常做这项工作吗？')]]
    function assess() {
      const outcomes = {
        yesyes:t('Find a paid role using this task and verify its requirements. Keep this piece labelled as practice.','找一份包含该任务的有薪岗位并核实要求。把这份作品明确标为练习。'),
        yesno:t('Being able to do it does not oblige you to keep doing it. Try a different task.','会做这件事，也可以选择不再做。试试另一项任务。'),
        noyes:t('Pick one missed condition and retry it with different fictional inputs before investing in training.','选一项遗漏的条件，换一组虚构数据重做，再决定是否培训。'),
        nono:t('Move on to another task. A single exercise says little about your overall ability.','换一项任务再试。一次练习不足以判断你的整体能力。')
      }
      after.textContent = outcomes[s.test+s.again] || ''
    }
    const controls = questions.map(([k,txt])=>{
      const [tag,select] = control('select',k,txt,'note')
      for (const [v,caption] of [['',t('Unsure','还不确定')],['yes',t('Yes','是')],['no',t('No','否')]]) {
        const option = make('option','',caption)
        option.value=v
        select.append(option)
      }
      select.value=s[k]
      select.addEventListener('change',()=>{s[k]=select.value;assess()})
      return div('stack',tag,select)
    })
    assess()
    const review = details(t('Reveal the check and reflect','查看核对要点，复盘感受'),div('stack',p(r.check),div('grid',...controls),after))
    review.open = s.reflected
    review.addEventListener('toggle',()=>{if(review.isConnected)s.reflected=review.open})
    const panel = named(div('panel exercise stack',
      div('row',div('label green',t('20 minutes   /   Fictional practice','20 分钟   /   虚构练习')),div('inline',clock,button)),
      h2(t('Try the work','先试试这份工作')),p(r.trial),title,area,review),'exercise')
    panel.hidden = s.priority === 'avoid'
    return panel
  }
  function publicFeedback() {
    const link = make('a','',t('Test a fictional example on GitHub ↗','去 GitHub 评价虚构案例 ↗'))
    link.href=repo+'/issues/1'
    link.target='_blank'
    link.rel='noreferrer noopener'
    return div('stack',link,note(t('This opens a public thread. Discuss only the stock check sample. No answers travel with the link.',
      '链接指向公开讨论，只讨论库存核对的虚构示例。链接不会带上你的回答。')))
  }
  function screenThree() {
    const r=route(s.id)
    return div('',div('stack ready',steps(t('03   /   A skill to test','03   /   一个值得验证的能力')),
      div('row',make('h1','',r.title),btn(t('Preview a share card','预览分享卡'),share,'primary')),
      div('row',back(t('Revisit your answer','修改回答'),2),btn(t('Try another task  →','换件事再试  →'),reset,'link'))),
      div('grid',evidence(r),paths(r)),exercise(r),div('handoff stack',
        handoff(r),note(t('The page does not save your work. Copy any private notes you want to keep before leaving.',
          '本页不保存记录。离开前请自行复制需要保留的私人草稿。')),publicFeedback()))
  }
  // QR matrices encode only the two public, language-specific entry URLs.
  const qr = {
  "en": [
    "111111100010010011111011001111111",
    "100000100001101110000100001000001",
    "101110101100100100111110001011101",
    "101110101001000001010010101011101",
    "101110101111110010111001001011101",
    "100000101001111111000000001000001",
    "111111101010101010101010101111111",
    "000000001010001110000101100000000",
    "101111100001010001000011101111100",
    "110011001100110011110001001101101",
    "010110110000111101000110000010110",
    "110110000000010010011100101011111",
    "000001111010001001001011110011011",
    "011111011000010011011101001000111",
    "111001111101001100100010011000010",
    "010011010100111110000111111100100",
    "010110110110101101011010110110001",
    "001011011011100000011011001101101",
    "010110111110010101101110100110110",
    "000101011000111000101101011111101",
    "000110100011101111001010010111001",
    "100011001100111010111011001001001",
    "101001111011111100001100000001110",
    "101001011101000100101100010001110",
    "100011111010011001000001111111011",
    "000000001000001010111100100010101",
    "111111100101011110000001101010110",
    "100000101001111110001111100011111",
    "101110101101100101100000111111011",
    "101110101101001011111000110010111",
    "101110101101100100101111001101000",
    "100000100101101010111110001011100",
    "111111101010001011010010100100010"
  ],
  "zh": [
    "1111111001111100001010110110101111111",
    "1000001001001100111101000001001000001",
    "1011101010101110101111000001001011101",
    "1011101010011001111100111100101011101",
    "1011101011110001101110110000101011101",
    "1000001010001100001010001011101000001",
    "1111111010101010101010101010101111111",
    "0000000011110001000111000000100000000",
    "1011111000111001001110100111001111100",
    "1011000010111111110001011100110101110",
    "1011001011000010000011100011001000011",
    "1110010110010010100001110010111010001",
    "1010001010011010010000100110011011111",
    "0000110011100000010110010100100100000",
    "0011101000010001010001000011001111011",
    "0000110001000111011101001010001110010",
    "0011111101110100100101011110011110100",
    "1001000001100001001011010000000100110",
    "0011011100111011111100001011110101011",
    "1000010010111111000111010001101100001",
    "0001001000001111010100011111111011100",
    "1101010000110110101110010100100001000",
    "0010011011101101101010100011110111011",
    "0110110100011010000110010001101110010",
    "0111011111101111001111101101011010101",
    "1000100001010001100000010010100100100",
    "1000111101110000000010100011011111011",
    "1001100100101000100001001010000110011",
    "1001011101010010010000101111111110111",
    "0000000010011000111101010111100011010",
    "1111111000010001010011001110101010111",
    "1000001011001100011111110010100011011",
    "1011101011010011100101011111111110110",
    "1011101011100101001010110000011011001",
    "1011101011001001101101001111100000111",
    "1000001001010011000111100000110011001",
    "1111111010110111110100111100010011111"
  ]
}
  function drawCard(canvas,preset) {
    const g = canvas.getContext('2d')
    const r = preset && route(preset)
    const navy = '#132845', white='#ffffff', mint='#b8f5d6', blue='#204edd'
    function rect(x,y,w,h,fill) {g.fillStyle=fill;g.fillRect(x,y,w,h)}
    function line(str,x,y,size,color=navy,weight='600',max=915,style='sans-serif') {
      g.fillStyle=color
      if (zh) {
        const serif = style.startsWith('Georgia')
        style = (serif ? '"Songti SC","Noto Serif CJK SC",SimSun,"Noto Serif CJK JP",serif'
                       : '"PingFang SC","Microsoft YaHei","Noto Sans CJK SC","Noto Sans CJK JP",sans-serif')
        weight = weight.replace('italic ', '')
      }
      do {
        g.font = weight+' '+size+'px '+style
        if(g.measureText(str).width<=max) break
        size -= 2
      } while (size>22)
      g.fillText(str,x,y,max)
    }
    rect(0,0,1080,1080,blue)
    line('Job Search with Receipts',65,93,35,white)
    line(t('01   /   CAREERS','01   /   职业探索'),748,89,26,mint,'600',280,'monospace')
    rect(51,144,978,693,'#fcfbf4')
    for(let i=0;i<33;i++) {
      g.beginPath()
      g.arc(60+30*i,837,8,0,Math.PI*2)
      g.fillStyle=blue
      g.fill()
    }
    line(t('A QUESTION FOR YOU','我想问你一个问题'),97,240,28,blue,'700',860,'monospace')
    line(t('What did your','你的职位名称，'),90,368,zh?91:101,navy,'500',900,'Georgia, serif')
    line(t('job title leave out?','藏住了什么？'),90,488,zh?91:101,blue,'italic 500',900,'Georgia, serif')
    rect(98,561,881,2,'#ced4dd')
    if (r) {
      line(t('A skill to test','可以验证的能力')+'   /   '+r.title,97,648,43,navy,'600',884)
      line(t('A role to explore','可以探索的方向')+'   /   '+r.far,97,731,43,navy,'600',884)
    } else {
      line(t('Think of a task people ask you to do.','想一件别人经常请你帮忙的事。'),97,648,48,navy,'600',882)
      line(t('What did you actually decide last time?','上一次，你自己做了什么决定？'),97,731,45,navy,'400',882)
    }
    line(t('Try one sentence. No sign-up.','用一句话试试，无需注册。'),63,935,42,white,'600',705)
    line(t('Scan to explore two career paths  →','扫码探索两个职业方向  →'),63,1007,34,mint,'500',705)
    const rows = qr[t('en','zh')]
    const unit=4, side=(rows.length+8)*unit, left=1028-side, top=954-side/2
    rect(left,top,side,side,white)
    rows.forEach((bits,y)=>Array.from(bits).forEach((value,x)=>{
      if (value==='1') rect(left+(x+4)*unit,top+(y+4)*unit,unit,unit,'#000')
    }))
  }
  function share() {
    const modal=$('share')
    const preview=make('canvas')
    preview.width=preview.height=1080
    preview.setAttribute('role','img')
    const caption = named(p('','note'),'caption')
    const toggle=check(t('Include the generic skill and suggested role shown here','加入下面预览中的通用能力与职业方向'),false,refresh)
    function refresh() {
      modal.querySelectorAll('.copybox [role="status"]').forEach(n=>n.replaceChildren())
      const chosen=toggle.querySelector('input').checked
      const r=chosen ? route(s.id) : null
      const text = t('What did your job title leave out?','你的职位名称藏住了什么？')+'\n'+
        (r ? r.title+' → '+r.far : t('Pick one ordinary task. What did you decide last time?','选一件日常小事，上次你自己做了什么决定？'))+
        '\n'+site+t('','?lang=zh')
      caption.textContent=text
      preview.setAttribute('aria-label',text)
      drawCard(preview,chosen ? s.id : '')
    }
    function save() {
      const a = make('a')
      a.href=preview.toDataURL('image/png')
      a.download='one-line-two-paths.png'
      document.body.append(a)
      a.click()
      a.remove()
    }
    const close = btn(t('Close','关闭'),()=>modal.close(),'link')
    modal.replaceChildren(div('stack',div('row',named(h2(t('Check your card','确认分享内容')),'share-title'),close),
      note(t('No original writing is included. Only the two labels below are optional. Nothing is posted for you.',
        '不会带上原文。只有两个预设标签可选，不会自动发布。')),
      toggle,preview,caption,div('inline',btn(t('Save PNG','保存图片'),save),
      copy(t('Copy invitation','复制邀请'),()=>caption.textContent))))
    modal.showModal()
    refresh()
    modal.scrollTop=0
  }
  function render(move=false) {
    document.documentElement.lang=t('en','zh-CN')
    document.title=t('One line, two paths','一句经历，两个方向')+' · Job Search with Receipts'
    $('lang').textContent=t('中文','English')
    $('lang').lang=t('zh-CN','en')
    $('clear').textContent=t('Start over','重新开始')
    $('clear').hidden = s.step===1 && !s.story
    $('privacy').textContent=t('Local rules suggest 12 types of work. No model calls, accounts or saved answers.',
      '本地规则覆盖 12 类工作。页面不调用模型，不要求注册，不保存回答。')
    const home = document.querySelector('.brand')
    home.href=repo+t('','/blob/main/README.zh-CN.md')
    $('guide').href=home.href+t('#use-with-an-agent','#开始使用')
    $('guide').textContent=t('Full workflow ↗','完整求职流程 ↗')
    $('app').replaceChildren([null,screenOne,screenTwo,screenThree][s.step]())
    if (s.step===3) showClock()
    if (move) { const heading=$('app').querySelector('h1'); heading.tabIndex=-1;heading.focus({preventScroll:true});window.scrollTo(0,0) }
  }
  function go(step) {
    pauseClock()
    s.step=step
    render(true)
  }
  function reset() {
    pauseClock()
    if ($('share').open) $('share').close()
    $('share').replaceChildren()
    s=initial()
    render(true)
  }
  $('lang').addEventListener('click',()=>{
    zh=!zh
    if (s.sample>=0) s.story=examples()[s.sample][1]
    s.done=[false,false,false]
    render()
    if (location.protocol !== 'file:') history.replaceState(null, '', location.pathname+t('','?lang=zh'))
  })
  $('clear').addEventListener('click',reset)
  window.addEventListener('pagehide',reset)
  window.addEventListener('pageshow',e=>{ if (e.persisted) reset() })
  render()
  document.querySelector('nav').hidden=false
})()
