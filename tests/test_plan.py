"""Cross-check the anonymous planner against the CLI and exercise it offline."""
import json
from pathlib import Path
from random import Random
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
sys.path.insert(0, str(ROOT / "skills/job-search/scripts"))
from decide import allocate

ENGINE = """
const {allocate, nextBudget} = require('./plan-engine.js')
const cases = JSON.parse(require('node:fs').readFileSync(0, 'utf8'))
console.log(JSON.stringify(cases.map(([jobs, minutes, slots]) => {
  const result = allocate(jobs, minutes, slots)
  return [result, nextBudget(jobs, slots, result.chosen)]
})))
"""

# Load the shipping page with one extra local script, in a disposable profile.
DRIVER = """
const el = id => document.getElementById(id)
const check = (test, reason) => { if (!test) throw Error(reason) }
const initial = location.href
function set(id, value) {
  el(id).value = value
  el(id).dispatchEvent(new Event('input', {bubbles:true}))
}
function plan(value) {
  check(el('chosen').textContent === value, 'Expected ' + value)
  check(document.documentElement.scrollWidth <= innerWidth, 'Overflow')
  check(!document.body.textContent.includes('undefined'), 'Missing translation')
  check(location.href === initial, 'Input in URL')
}
try {
  const zh = location.search === '?lang=zh'
  check(document.documentElement.lang === (zh ? 'zh-CN' : 'en'), 'Initial language')
  check(!document.querySelector('main').hidden && el('missing').hidden, 'Startup')
  plan('B + C')
  check(el('alternative').textContent.includes('A') && el('condition').textContent.includes('75'), 'Comparison')
  // Two secondary jobs have more total points than A but cannot displace it.
  set('status-B', 'secondary')
  set('status-C', 'secondary')
  plan('A')
  check(!el('minutes-B').disabled && !el('interest-C').disabled, 'Secondary treated as a hold')
  check(el('minutes').textContent.includes(zh ? '优先 5 分' : 'Priority 5'), 'Priority score')
  check(el('alternative').textContent.includes(zh ? '备选 6 分' : 'Secondary 6'), 'Secondary score')
  check(el('alternative').textContent.includes(zh ? '少了 5 分' : 'lose 5 priority points'), 'Wrong tie')
  check(el('reasons').textContent.includes(zh ? '备选可投' : 'Secondary option'), 'Missing secondary label')
  check(el('condition').textContent.includes('75'), 'Secondary threshold')
  set('budget', 49)
  set('interest-A', 1)
  plan('C')
  check(el('condition').textContent.includes('50'), 'Primary threshold')
  set('budget', 75)
  plan('A + C')
  check(el('action').textContent.includes(zh ? '准备 A' : 'Start with A'), 'Priority job first')
  check(el('plain').textContent.includes(zh ? '（备选）' : '(secondary)'), 'Priority lost on copy')
  el('lang').click()
  check(el('status-C').value === 'secondary', 'Priority lost in translation')
  el('lang').click()
  set('slots', 1)
  plan('A')
  set('status-A', 'check')
  plan('C')
  el('reset').click()
  plan('B + C')
  set('slots', 1)
  plan('A')
  set('status-A', 'check')
  plan('C')
  set('status-C', 'tracked')
  plan('B')
  set('status-B', 'skip')
  check(el('timeline').value === 0 && el('reasons').children.length === 3, 'All held')
  el('lang').click()
  check(el('status-A').value === 'check' && el('slots').value === '1', 'Lost selection')
  check(el('home').href.endsWith(zh ? 'job-search-skills' : 'README.zh-CN.md'), 'Home language')
  check(el('interview').getAttribute('href') === (zh ? 'interview.html' : 'interview.html?lang=zh'), 'Interview language')
  const demo = new URL(el('fit').href)
  check((demo.searchParams.get('lang') === 'zh') === !zh && demo.searchParams.get('floor') === '38', 'CV example language')
  check(el('example').getAttribute('href') === (zh ? 'hour.html' : 'hour.html?lang=zh'), 'Translated link')
  el('reset').click()
  plan('B + C')
  set('budget', 75)
  plan('A + C')
  set('minutes-A', '')
  check(el('details').hidden && !el('plain').textContent, 'Stale plan')
  set('minutes-A', 60)
  set('interest-A', 1)
  plan('B + C')
  for (let i=0; i<4; i++) el('add').click()
  check(el('jobs').rows.length === 6 && el('add').disabled, 'Maximum')
  set('budget', 1440)
  plan('A + B + C + D + E + F')
  check(el('skips').hidden && el('plain').textContent.includes('F'), 'Copy all')
  for (let i=0; i<5; i++) el('remove').click()
  check(el('jobs').rows.length === 2 && el('remove').disabled, 'Minimum')
  plan('A + B')
  document.body.textContent = 'PASS planner'
} catch (error) {
  document.body.textContent = 'FAIL ' + error.stack
}
"""


class PlanTests(unittest.TestCase):
    def test_local_only(self):
        html = (DOCS / 'plan.html').read_text(encoding='utf-8')
        for rule in ("default-src 'none'", "script-src 'self'", "connect-src 'none'", "form-action 'none'"):
            self.assertIn(rule, html)
        self.assertNotRegex(html, r'<(?:form|textarea)\b|\bcontenteditable\b')
        self.assertEqual(html.count('<input'), html.count('<input type="number"'))
        for name in ('plan-engine.js', 'plan.js'):
            code = (DOCS / name).read_text(encoding='utf-8')
            self.assertNotRegex(code, r'\b(localStorage|sessionStorage|indexedDB|sendBeacon|innerHTML|fetch|'
                                      r'XMLHttpRequest|pushState|cookie)\b')

        # Allow only a language change and the fixed exercise anchor, never planner data.
        code = (DOCS / 'plan.js').read_text(encoding='utf-8')
        self.assertEqual(code.count('replaceState'), 1)
        self.assertIn("const anchor = location.hash === '#practice' ? '#practice' : ''", code)
        self.assertIn("history.replaceState(null, '', location.pathname + (zh ? '?lang=zh' : '') + anchor)", code)

    @unittest.skipUnless(shutil.which('node'), 'Node unavailable')
    def test_same_choices_tradeoffs_and_budget_thresholds(self):
        rng = Random(606)
        cases = []
        for i in range(600):
            jobs = {k: dict(minutes=rng.randint(1, 10), points=rng.randint(1, 5))
                    for k in rng.sample('ABCDEF', rng.randrange(7))}
            if i >= 400:
                for job in jobs.values():
                    job['priority'] = rng.choice(('primary', 'secondary'))
            cases.append((jobs, rng.randrange(36), rng.randrange(7)))
        subprocess.run(['node', '--check', 'plan.js'], cwd=DOCS, check=True, timeout=15)
        result = subprocess.run(['node', '-e', ENGINE], cwd=DOCS, input=json.dumps(cases),
                                capture_output=True, text=True, timeout=15, check=True)
        plans = json.loads(result.stdout)
        self.assertEqual(len(plans), len(cases))
        for (jobs, minutes, slots), (plan, threshold) in zip(cases, plans):
            with self.subTest(jobs=jobs, minutes=minutes, slots=slots):
                self.assertEqual(plan, allocate(jobs, minutes, slots))
                maximum = sum(job['minutes'] for job in jobs.values())

                def value(choice):
                    return tuple(sum(jobs[k]['points'] for k in choice['keys']
                                     if jobs[k].get('priority', 'primary') == tier)
                                 for tier in ('primary', 'secondary'))

                # The reported threshold must be the first extra minute that helps.
                first = next((t for t in range(minutes + 1, maximum + 1)
                              if value(allocate(jobs, t, slots)['chosen']) > value(plan['chosen'])), None)
                self.assertEqual(threshold, first)

    @unittest.skipUnless(shutil.which('google-chrome'), 'Chrome unavailable')
    def test_file_page(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            for name in ('plan.css', 'plan-engine.js', 'plan.js'):
                shutil.copyfile(DOCS / name, folder / name)
            page = folder / 'plan.html'
            html = (DOCS / page.name).read_text(encoding='utf-8')
            page.write_text(html.replace('</head>', '<script defer src="driver.js"></script></head>'),
                            encoding='utf-8')
            (folder / 'driver.js').write_text(DRIVER, encoding='utf-8')
            for width, query in [(360, '?lang=zh'), (1280, '')]:
                proc = subprocess.run([
                    'google-chrome', '--headless', '--no-first-run', '--disable-background-networking',
                    '--disable-dev-shm-usage', '--disable-gpu', '--user-data-dir=' + str(folder / 'profile'),
                    f'--window-size={width},860', '--dump-dom', page.as_uri() + query,
                ], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=45)
                self.assertEqual(proc.returncode, 0, proc.stderr[-500:])
                self.assertIn('<body>PASS planner</body>', proc.stdout, proc.stdout[-600:])
