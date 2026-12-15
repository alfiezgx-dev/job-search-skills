"""Exercise the same two fictional jobs without changing the visitor's plan."""
import json
from pathlib import Path
import sys
import shutil
import subprocess
import tempfile
import unittest

DOCS = Path(__file__).resolve().parents[1] / "docs"
sys.path.insert(0, str(DOCS.parent / "benchmarks"))
import weekly_work

DRIVER = """
const el = id => document.getElementById(id)
const expect = (ok, message) => { if (!ok) throw Error(message) }
function set(id, value) {
  el(id).value = value
  el(id).dispatchEvent(new Event('input', {bubbles: true}))
}
try {
  const demo = el('practice')
  const start = location.href
  expect(demo.open === (location.hash === '#practice'), 'Wrong initial disclosure')
  if (!demo.open) demo.querySelector('summary').click()
  expect(el('chosen').textContent === 'B + C', 'Changed default plan')
  set('status-A', 'secondary')
  set('status-B', 'check')
  set('status-C', 'tracked')
  const original = el('plain').textContent
  function check(winner, zh) {
    expect(demo.open, 'Disclosure closed')
    expect(document.documentElement.scrollWidth <= innerWidth, 'Overflow')
    expect(el('practice-result').textContent.includes(winner), 'Incorrect recommendation')
    expect(demo.querySelectorAll('button[aria-pressed=true]').length === 1, 'Selection')
    expect(el('trial').getAttribute('aria-pressed') === String(winner === 'Northbank'), 'Goal')
    const first = winner === 'Northbank'
    const [main, backup] = zh ? ['优先准备', '备选可投'] : ['Priority', 'Secondary']
    expect(el('priority-A').textContent === (first ? main : backup), 'A tier')
    expect(el('priority-B').textContent === (first ? backup : main), 'B tier')
    expect(!demo.textContent.includes('undefined'), 'Missing translation')
    expect(el('chosen').textContent === 'A' && el('status-A').value === 'secondary'
      && el('status-B').value === 'check' && el('status-C').value === 'tracked', 'Changed my plan')
    expect(!el('plain').textContent.includes(winner), 'Example leaked into copy')
  }
  const zh = location.search === '?lang=zh'
  check('Northbank', zh)
  el('coach').click()
  check('Cobalt', zh)
  expect(location.href === start && el('plain').textContent === original, 'Changed URL or copy')
  el('lang').click()
  check('Cobalt', !zh)
  el('trial').click()
  check('Northbank', !zh)
  el('lang').click()
  expect(el('plain').textContent === original, 'Edited plan lost after switching back')
  document.body.textContent = 'PASS practice'
} catch (error) {
  document.body.textContent = 'FAIL ' + error.stack
}
"""


class PracticeTests(unittest.TestCase):
    def test_change_only_the_candidates_aim(self):
        snapshots = []
        for focus, first in [("trial", "a"), ("coach", "b")]:
            data = weekly_work.session(focus)
            result = weekly_work.decide.decide(data, weekly_work.TODAY)
            self.assertEqual(result["preparation_order"], [first])
            for role in data["assessments"]:
                self.assertEqual(weekly_work.assessment.assess(role)["fit"], "direct")
                del role["development"]
            snapshots.append(data)
        self.assertEqual(*snapshots)

    @unittest.skipUnless(shutil.which("node"), "Node unavailable")
    def test_compare_browser_records_to_the_private_planner(self):
        for focus in ("trial", "coach"):
            data = weekly_work.session(focus)
            report = weekly_work.decide.decide(data, weekly_work.TODAY)
            jobs = {k.upper(): dict(minutes=t["minutes"], points=t["points"], priority=t["priority"],
                                    practice=t["development"]["status"])
                    for k, t in report["tasks"].items()}
            script = "JSON.stringify(require('./plan-engine.js').weeklyWork(process.argv[1]))"
            result = subprocess.check_output(["node", "-p", script, focus], cwd=DOCS, text=True)
            self.assertEqual(json.loads(result), dict(jobs=jobs, first=report["preparation_order"][0].upper()))

    @unittest.skipUnless(shutil.which('google-chrome'), 'Chrome unavailable')
    def test_change_the_work_keep_the_evidence(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            for name in ('plan.css', 'plan-engine.js', 'plan.js'):
                shutil.copyfile(DOCS / name, folder / name)
            page = folder / 'plan.html'
            html = (DOCS / page.name).read_text(encoding='utf-8')
            page.write_text(html.replace('</head>', '<script defer src="driver.js"></script></head>'),
                            encoding='utf-8')
            (folder / 'driver.js').write_text(DRIVER, encoding='utf-8')
            for width, query in [(360, '?lang=zh#practice'), (1280, '')]:
                with self.subTest(width=width, query=query):
                    proc = subprocess.run([
                        'google-chrome', '--headless', '--no-first-run', '--disable-background-networking',
                        '--disable-dev-shm-usage', '--disable-gpu', '--user-data-dir=' + str(folder / 'profile'),
                        f'--window-size={width},860', '--dump-dom', page.as_uri() + query,
                    ], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=45)
                    self.assertEqual(proc.returncode, 0, proc.stderr[-500:])
                    self.assertIn('<body>PASS practice</body>', proc.stdout, proc.stdout[-600:])
