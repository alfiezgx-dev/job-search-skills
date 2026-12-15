'use strict'

const byId = id => document.getElementById(id)
const zh = new URLSearchParams(location.search).get('lang') === 'zh'
if (zh) {
  document.documentElement.lang = 'zh-CN'
  document.title = '用 ChatGPT 开始 · 求职有据'
  const copy = {
    start: '用 ChatGPT 开始',
    question: '做过的工作里，',
    accent: '哪些你还想再做？',
    steps: '复制口令，粘贴到 ChatGPT 新对话里。再讲一个你在工作、学习或个人项目中做过的决定。',
    example: '“我负责培训新人。最有意思的部分，是弄清楚大家为什么总在同一步卡住。”',
    message: '第一条消息',
    prompt: '从我的经历看，我可能低估了什么能力？请用中文结合具体细节说明。每次只问一个问题，帮我想清楚哪些事还想再做。比较两个职业方向，包括一个我可能没想过的方向。了解我的目标地区和偏好后，到雇主官网核实最多三个在招岗位并附链接。不能联网就给我搜索词。如有附件《求职有据》，请参考它。投递由我本人完成。',
    copyLabel: '复制口令',
    open: '打开 ChatGPT',
    heading: '想用完整指南？',
    scope: '可以在同一对话中附上这份中英文指南，用它核对薪资、比较岗位、准备定向简历。文件内含 19 份参考文档，不会安装软件或运行脚本。',
    download: '下载指南',
    privacy: '分享经历前请隐去姓名和联系方式。本页不会向 ChatGPT 发送内容，由你决定粘贴或上传什么。',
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
const promptText = byId('prompt')
const notice = byId('notice')
byId('copy').hidden = false
byId('copy').addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText(promptText.textContent)
    notice.textContent = zh ? '已复制。打开 ChatGPT，粘贴后补上你的经历。' : 'Copied. Paste into ChatGPT and add your story.'
  } catch {
    const selection = window.getSelection()
    if (selection) selection.selectAllChildren(promptText)
    notice.textContent = zh ? '请手动复制上面的口令，再粘贴到 ChatGPT。' : 'Copy the text above manually, then paste it into ChatGPT.'
  }
})
