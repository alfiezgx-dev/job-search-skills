'use strict'

// Run inside the local fixture served by test_explore.py. No code is injected into the app.
function check(ok, message) {
  if (!ok) throw new Error(message)
}

function exercise(frame) {
  const page = frame.contentWindow
  const doc = page.document
  const zh = doc.documentElement.lang === 'zh-CN'
  const get = selector => {
    const node = doc.querySelector(selector)
    check(node, 'Missing ' + selector)
    return node
  }
  const fill = (selector, value) => {
    const field = get(selector)
    field.value = value
    field.dispatchEvent(new page.Event(field.tagName === 'SELECT' ? 'change' : 'input'))
  }
  const fits = stage => check(doc.documentElement.scrollWidth <= page.innerWidth, 'Overflow at ' + stage)
  const first = () => doc.querySelector('#choices > div > [data-route]')?.dataset.route
  const reply = zh ? '我给新来的志愿者示范操作。' : 'I demonstrated a task to new volunteers.'
  fits('start')
  get('button.wide').click()
  check(get('#story').getAttribute('aria-invalid') === 'true', 'Empty input accepted')

  function trial(marker) {
    doc.querySelectorAll('.chip')[1].click()
    fill('#story', get('#story').value + ' ' + marker)
    get('button.wide').click()
    check(first() === 'checking', 'Sample was not recognised')
    fill('#reply', zh ? '我安排了培训时间，然后小林教了新人。' : 'I scheduled the sessions and Taylor trained the volunteers.')
    check(first() === 'scheduling' && !doc.querySelector('#choices > div > [data-route="teaching"]'),
      'Suggested the other person’s action')
    fill('#reply', zh ? '我安排了培训时间。撤回上一句。' : 'I scheduled the interns’ shifts. Scratch that, my manager did.')
    check(!first(), 'Retracted action still suggested')
    fill('#reply', zh ? '整理衣物' : 'I put clothes back on shelves.')
    check(!first(), 'Ambiguous answer retained a previous suggestion')
    get('#choices > .link').click()
    check(get('#unmatched').textContent && !doc.querySelector('#bullet'), 'Forced a claim')
    fill('#reply', reply + ' ' + marker)
    check(first() === 'teaching' && !get('#unmatched').textContent, 'Correction was ignored')
    fits('correction')
    get('[data-route="teaching"]').click()
    check(get('#bullet').value && get('.paths h2').textContent, 'Missing evidence or path')
    fill('#bullet', marker)
    get('.paper details').open = true
    doc.querySelectorAll('.paper .tick input').forEach(node => node.click())
    check(doc.querySelectorAll('.paper input:checked').length === 3, 'Missing readiness checks')
    fill('#bullet', marker + ' edited')
    check(!doc.querySelector('.paper input:checked'), 'Stale checks after editing')
    get('#timer').click()
    fill('#priority', 'avoid')
    check(get('#exercise').hidden, 'Practice still visible after opting out')
    fill('#priority', 'grow')
    check(!get('#exercise').hidden, 'Practice missing')
    fill('#notes', marker)
    get('#exercise details').open = true
    fill('#test', 'yes')
    fill('#again', 'no')
    check(get('#exercise .feedback').textContent, 'Missing reflection')
    fits('practice')
    check(!get('.handoff .prompt').textContent.includes(marker), 'Private text in prompt')
    const issue = get('.handoff a')
    check(issue.href === 'https://github.com/alfiezgx-dev/job-search-skills/issues/1' &&
          issue.rel.includes('noreferrer'), 'Feedback must open a fixed public link')
    get('.ready .primary').click()
    check(get('#share').open && !get('#share input').checked, 'Sharing must start generic')
    const card = () => {
      check(!get('#share').textContent.includes(marker), 'Private text in share dialog')
      return [get('#caption').textContent, get('#share canvas').toDataURL()]
    }
    const generic = card()
    get('#share input').click()
    const labels = card()
    check(labels.every((value, i) => value !== generic[i]), 'Opt-in failed')
    get('#share input').click()
    check(card().every((value, i) => value === generic[i]), 'Opt-out failed')
    get('#share .link').click()
    get('#clear').click()
    check(!get('#story').value && !doc.body.textContent.includes(marker), 'Reset left private text')
    return generic.concat(labels)
  }

  const a = trial('LOCAL_ONLY_A')
  const b = trial('LOCAL_ONLY_B')
  check(a.every((value, i) => value === b[i]), 'Changing private inputs changed a share card')
  return page.innerWidth + (zh ? ' zh' : ' en')
}

window.addEventListener('load', () => {
  try {
    document.body.textContent = 'PASS ' + Array.from(document.querySelectorAll('iframe'), exercise).join(', ')
  } catch (error) {
    document.body.textContent = 'FAIL ' + error.stack
  }
})
