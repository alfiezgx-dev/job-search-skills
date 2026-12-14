'use strict';
// Exercise the published controls, including history rewrites. All inputs are synthetic.
(async () => {
  function check(condition, message) {
    if (!condition) throw new Error(message);
  }
  for (const [width, language] of [[360, 'zh'], [1280, 'en']]) {
    const frame = document.createElement('iframe');
    frame.width = width;
    frame.height = 880;
    const loaded = new Promise(resolve => { frame.onload = resolve; });
    frame.src = 'interview.html?lang=' + language;
    document.body.append(frame);
    await loaded;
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
    frame.remove();
  }
  document.body.textContent = 'PASS interview 360 zh, 1280 en';
})().catch(error => { document.body.textContent = 'FAIL ' + error.message; });
