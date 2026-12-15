'use strict'

const byId = id => document.getElementById(id)
const zh = new URLSearchParams(location.search).get('lang') === 'zh'
if (zh) {
  document.documentElement.lang = 'zh-CN'
  document.title = '用 ChatGPT 找工作 · 求职有据'
  const copy = {
    brand: '求职有据',
    opening: '在找工作的过程中，',
    accent: '发现自己真正想做的事',
    closing: '',
    lead: '用 ChatGPT 找岗位、改简历、跟进投递。',
    copyLabel: '复制提示词',
    open: '打开 ChatGPT',
    notice: '粘贴后，讲一段自己的经历。没有简历也可以。',
    preview: '查看完整提示词',
    prompt: '请用中文帮我找适合的工作。如果我还没发简历或讲经历，先请我讲一件具体做过的事。从细节中找出我可能低估的长处，说明依据。每次只问一个问题，弄清我做过哪些决定、哪些事还想再做。比较两个职业方向，包括一个我可能没想过的方向。了解我的目标地区和偏好后，按工作内容和不同职称搜索，到雇主官网核实最多三个在招岗位。给出链接，解释日常职责、匹配点和什么会改变排序。如果我提供了投递记录，请区分新机会和需要跟进的旧岗位。不能联网就给我搜索词。如附有《求职有据》指南，请参考它。搜索时不要使用我的个人信息。投递由我本人完成。',
    sample: '简历示例 · 试试两种回答',
    story: '“我负责培训新人。”',
    ask: '你最喜欢其中的哪一部分？',
    design: '把难懂的操作说明改写清楚',
    coach: '现场示范，手把手带新人练习',
    resultLabel: '值得探索的岗位',
    role: '课程设计师',
    work: '改写教程，测试新人能否独立完成操作。',
    heading: '想针对具体岗位准备申请？',
    scope: '把这份中英文指南附在同一段对话里，比较薪资、调整简历、跟踪申请进度，也能检查哪些经历撑得起首选岗位。无需安装或运行脚本。',
    download: '下载指南',
    privacy: '分享经历前请隐去姓名和联系方式。页面上的示例不会随提示词一起复制。',
    source: '查看 GitHub 使用说明'
  }
  for (const [id, text] of Object.entries(copy)) byId(id).textContent = text
  byId('home').href += '/blob/main/README.zh-CN.md'
  byId('source').href = byId('home').href + '#用-chatgpt-开始'
  const lang = byId('lang')
  lang.lang = 'en'
  lang.href = '?lang=en'
  lang.textContent = 'English'
}

const roles = {
  design: [byId('role').textContent, byId('work').textContent],
  coach: zh
    ? ['企业培训师', '设计模拟场景，带新人练习，针对每个人的表现给出反馈。']
    : ['Training facilitator', 'Run a practice session, watch each new starter try the task and give them feedback.']
}
const choices = byId('choices')
function showRole() {
  const selected = choices.querySelector('input:checked')
  const [title, work] = roles[selected.value]
  byId('role').textContent = title
  byId('work').textContent = work
}
choices.disabled = false
choices.addEventListener('change', showRole)
showRole()

const promptText = byId('prompt')
const notice = byId('notice')
byId('copy').hidden = false
byId('copy').addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText(promptText.textContent)
    notice.textContent = zh ? '到 ChatGPT 粘贴，再讲一段经历。' : 'Copied. Paste into ChatGPT, then add your story or CV.'
    byId('copyLabel').textContent = zh ? '已复制' : 'Copied'
    byId('copy').classList.add('done')
  } catch {
    byId('copyLabel').textContent = zh ? '复制提示词' : 'Copy prompt'
    byId('copy').classList.remove('done')
    byId('instructions').open = true
    notice.textContent = zh ? '请手动复制下方提示词，再粘贴到 ChatGPT。' : 'Copy the prompt below manually, then paste it into ChatGPT.'
    promptText.focus({preventScroll: true})
    const selection = window.getSelection()
    if (selection) selection.selectAllChildren(promptText)
    byId('instructions').scrollIntoView({block: 'nearest'})
  }
})
