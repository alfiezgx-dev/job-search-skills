'use strict';
// Exercise the published controls, including history rewrites. All inputs are synthetic.
function exercise(frame) {
  function check(condition, message) {
    if (!condition) throw new Error(message);
  }
  const language = new URL(frame.src).searchParams.get('lang');
  const doc = frame.contentDocument;
  const one = selector => doc.querySelector(selector);
  const tap = selector => {
    const button = one(selector);
    check(button && !button.closest('[hidden]'), 'Missing visible control ' + selector);
    button.click();
    check(doc.documentElement.scrollWidth <= frame.contentWindow.innerWidth, 'Overflow');
  };
  const choose = name => tap('[data-answer="' + name + '"]');
  const review = key => {
    check(!one('#review').hidden && one('#conversation').hidden, 'Expected review');
    check(one('#direction').dataset.path === key, 'Unexpected direction ' + key);
    for (const id of ['why', 'evidence', 'experiment', 'uncertainty', 'prompt']) {
      check(one('#' + id).textContent.length > 10, id);
    }
  };
  check(doc.documentElement.lang === (language === 'zh' ? 'zh-CN' : 'en'), 'Language');
  tap('#stop');
  review('open');
  tap('#resume');
  choose('choose');
  choose('visits');
  choose('records');
  review('records');
  const old = one('#evidence').textContent;
  const prompt = one('#prompt').textContent;
  tap('[data-edit="0"]');
  check(!one('#evidence').textContent && one('#history').hidden, 'Stale data after revision');
  choose('relay');
  choose('neither');
  review('neither');
  check(one('#evidence').textContent !== old, 'Stale ownership');
  check(one('#prompt').textContent === prompt, 'A reply reached the copy prompt');
  tap('#lang');
  review('neither');
  tap('#reset');
  tap('#other');
  tap('#skip');
  tap('#skip');
  review('open');
  tap('#reset');
  check(one('#history').hidden && one('#review').hidden, 'Reset');
  return frame.contentWindow.innerWidth + ' ' + language;
}

// Chrome dumps the page at load. Both fixtures must be present before that event.
window.addEventListener('load', () => {
  try {
    const results = Array.from(document.querySelectorAll('iframe'), exercise);
    document.body.textContent = 'PASS interview ' + results.join(', ');
  } catch (error) {
    document.body.textContent = 'FAIL ' + error.stack;
  }
});
