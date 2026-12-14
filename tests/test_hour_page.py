"""Exercise the static decision demo in Chrome against its local data file."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
import unittest

ROOT = Path(__file__).resolve().parents[1]
DRIVER = r"""
'use strict'

async function exercise(frame) {
  const win = frame.contentWindow
  const doc = frame.contentDocument
  const lang = new URL(frame.src).searchParams.get('lang')
  const one = selector => doc.querySelector(selector)
  const check = (ok, reason) => {
    if (!ok) throw Error(win.innerWidth + ' ' + lang + ' ' + reason)
  }
  const fits = () => check(doc.documentElement.scrollWidth <= win.innerWidth, 'horizontal overflow')
  function tap(selector) {
    const el = one(selector)
    check(el && el.getClientRects().length, 'control missing ' + selector)
    el.click()
    fits()
  }
  const choose = (name, value) => tap('input[name="' + name + '"][value="' + value + '"]')
  function language(zh) {
    check(doc.documentElement.lang === (zh ? 'zh-CN' : 'en'), 'language')
    check(one('#interview').getAttribute('href') === (zh ? 'interview.html?lang=zh' : 'interview.html'), 'interview language')
    for (const selector of ['header .personal', '#plan .personal']) {
      const link = one(selector)
      check(link.getAttribute('href') === (zh ? 'plan.html?lang=zh' : 'plan.html'), 'planner language')
      check(link.textContent.trim() && link.getClientRects().length, 'visible planner link')
    }
    const repo = 'https://github.com/alfiezgx-dev/job-search-skills' + (zh ? '/blob/main/README.zh-CN.md' : '')
    check(one('.brand').href === repo && one('#repo').href === repo, 'README language')
    check(one('[data-i="signal"]').textContent.includes(zh ? '学院' : 'college'), 'budget source')
    check(!doc.body.textContent.includes('undefined'), 'untranslated copy')
  }
  function defaults() {
    check(one('#chosen').textContent === 'Elm + Cobalt', 'default plan')
    check(one('#alternative').textContent.includes('Northbank'), 'default alternative')
    check(one('#minutes').textContent.includes('55'), 'default minutes')
    for (const radio of doc.querySelectorAll('input')) {
      check(radio.checked === radio.defaultChecked, 'reset ' + radio.name)
      check(radio.labels[0].textContent.trim() && radio.closest('fieldset').querySelector('legend').textContent, 'radio labels')
    }
  }

  check(!one('main').hidden && one('#missing').hidden, 'startup')
  check(one('[role="status"] #chosen'), 'live plan')
  fits()
  language(lang === 'zh')
  if (frame.id === 'replay') {
    check(one('#chosen').textContent === 'Cobalt', 'replay plan')
    check(one('[name="time"]:checked').value === '30', 'replay budget')
    check(one('[name="floor"]:checked').value === '38', 'replay floor')
    check(one('[name="proof"]:checked').value === '0', 'replay proof')
    tap('#reset')
  }
  defaults()
  check(win.location.search === '?lang=' + lang + '&time=60&floor=34&proof=1' && !win.location.hash, 'canonical defaults')
  choose('floor', 38)
  check(one('#chosen').textContent === 'Northbank', 'salary floor')
  choose('proof', 0)
  check(one('#chosen').textContent === 'Cobalt', 'supervisor decided')
  choose('time', 30)
  tap('#lang')
  language(lang !== 'zh')
  check(one('#chosen').textContent === 'Cobalt' && one('[name="time"]:checked').value === '30', 'state across translation')
  const query = '?lang=' + (lang === 'zh' ? 'en' : 'zh') + '&time=30&floor=38&proof=0'
  check(win.location.search === query, 'replay URL')
  let copied
  const clipboard = {writeText: text => { copied = text; return win.Promise.resolve() }}
  Object.defineProperty(win.navigator, 'clipboard', {value: clipboard})
  tap('#share')
  await Promise.resolve()
  const url = 'https://alfiezgx-dev.github.io/job-search-skills/hour.html' + query
  check(copied === url && one('#notice').textContent, 'share only the public example')
  tap('#copy')
  await Promise.resolve()
  check(copied.includes(lang === 'zh' ? 'private' : '私下'), 'private prompt language')
  check(!/Northbank|Cobalt|Elm|£|38|30|Alex|小林/.test(copied), 'no example data in prompt')
  clipboard.writeText = () => win.Promise.reject(Error('blocked'))
  tap('#share')
  await Promise.resolve()
  check(!one('#plain').hidden && one('#plain').textContent === url, 'manual copy')
  fits()
  tap('#reset')
  check(one('#plain').hidden && !one('#notice').textContent, 'clear stale link')
  language(lang !== 'zh')
  defaults()

  const names = {a: 'Northbank', b: 'Elm', c: 'Cobalt'}
  check(Object.keys(win.hourCases).length === 20, 'scenario count')
  for (let pass = 0; pass < 2; pass++) {
    tap('#lang')
    for (const [key, plan] of Object.entries(win.hourCases)) {
      const [time, floor, proof] = key.split('-')
      choose('time', time)
      choose('floor', floor)
      choose('proof', proof)
      check(one('#chosen').textContent === plan.chosen.map(k => names[k]).join(' + '), key + ' chosen')
      check(one('#used-label').textContent === String(plan.minutes), key + ' dial')
      const alternative = one('#alternative').textContent
      check(alternative && plan.alternative.every(k => alternative.includes(names[k])), key + ' alternative')
      for (const id of Object.keys(names)) {
        const row = one('[data-job="' + id + '"]')
        check((row.dataset.state === 'selected') === plan.chosen.includes(id), key + ' selection ' + id)
        check((row.dataset.state === 'held') === Boolean(plan.holds[id]), key + ' hold ' + id)
        check(row.querySelector('.why').textContent.trim(), key + ' reason ' + id)
      }
    }
  }
  // Exercise an empty result without changing the shipped scenarios.
  win.hourCases['60-34-1'] = {chosen: [], minutes: 0, alternative: [], holds: {a: 'proof', b: 'pay', c: 'proof'}}
  tap('#reset')
  check(one('#used-label').textContent === '0' && one('#chosen').textContent.trim(), 'empty plan')
  check(!one('[data-state="selected"]') && one('#alternative').textContent.trim(), 'empty plan guidance')
  return win.innerWidth + ' ' + lang
}

window.addEventListener('load', async () => {
  try {
    const results = await Promise.all(Array.from(document.querySelectorAll('iframe'), exercise))
    document.body.textContent = 'PASS hour ' + results.join(', ')
  } catch (error) {
    document.body.textContent = 'FAIL ' + error.stack
  }
})
"""


def fixture(site):
    site.mkdir()
    for name in ("hour.html", "hour.css", "hour-data.js", "hour.js"):
        shutil.copyfile(ROOT/"docs"/name, site/name)
    (site/"index.html").write_text(
        '<!doctype html><meta charset="utf-8"><body>'
        '<iframe width="360" height="880" src="hour.html?lang=zh&time=-2&floor=private&proof=2&extra=omit#omit"></iframe>'
        '<iframe width="1280" height="880" src="hour.html?lang=en"></iframe>'
        '<iframe width="320" height="880" id="replay" src="hour.html?lang=zh&time=30&floor=38&proof=0"></iframe>'
        '<script>' + DRIVER + '</script>',
        encoding="utf-8")


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class HourPageTests(unittest.TestCase):
    def test_private(self):
        doc = (ROOT/"docs/hour.html").read_text(encoding="utf-8")
        for rule in ("default-src 'none'", "connect-src 'none'", "form-action 'none'", "script-src 'self'"):
            self.assertIn(rule, doc)
        self.assertNotRegex(doc, r'<(?:form|textarea)\b')
        self.assertEqual(doc.count("<input"), doc.count('<input type="radio"'))
        self.assertLess(doc.index('src="hour-data.js?v='), doc.index('src="hour.js?v='))
        for name in ("hour.js", "hour-data.js"):
            js = (ROOT/"docs"/name).read_text(encoding="utf-8")
            self.assertNotRegex(js, r'\b(localStorage|sessionStorage|indexedDB|sendBeacon|innerHTML|fetch)\b')

    @unittest.skipUnless(shutil.which("google-chrome"), "Chrome not available")
    def test_hour_browser(self):
        with tempfile.TemporaryDirectory() as work:
            site = Path(work)/"site"
            fixture(site)
            with ThreadingHTTPServer(("127.0.0.1",0), partial(Quiet,directory=site)) as http:
                t = threading.Thread(target=http.serve_forever,daemon=True)
                t.start()
                try:
                    p = subprocess.run(["google-chrome", "--headless", "--no-first-run",
                                        "--disable-background-networking", "--disable-dev-shm-usage",
                                        "--disable-gpu", "--user-data-dir=" + str(Path(work)/"profile"),
                                        "--dump-dom", f"http://127.0.0.1:{http.server_port}/"],
                                       text=True, encoding="utf-8", errors="replace", timeout=45,
                                       capture_output=True)
                finally:
                    http.shutdown()
                    t.join()
                self.assertEqual(p.returncode,0,p.stderr[-500:])
                self.assertIn("<body>PASS hour 360 zh, 1280 en, 320 zh</body>",p.stdout,p.stdout[-600:])
