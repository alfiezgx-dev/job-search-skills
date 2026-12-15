"""Check the mobile ChatGPT starter and its reviewed download."""
from functools import partial
import hashlib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest

ROOT = Path(__file__).resolve().parents[1]
PAGE = "https://alfiezgx-dev.github.io/job-search-skills/chatgpt.html"
ARCHIVE = "Job-Search-with-Receipts-ChatGPT-v3.2.0.txt"
GUIDE = "Job-Search-with-Receipts-ChatGPT-v3.3.0.txt"
DRIVER = """
async function exercise(frame) {
  const win = frame.contentWindow
  const doc = frame.contentDocument
  const el = id => doc.getElementById(id)
  const zh = win.location.search === '?lang=zh'
  const check = (ok, reason) => { if (!ok) throw Error(frame.src + ' ' + reason) }
  check(doc.documentElement.lang === (zh ? 'zh-CN' : 'en'), 'language')
  check(el('lang').search === (zh ? '?lang=en' : '?lang=zh'), 'language link')
  check(el('open').href === 'https://chatgpt.com/', 'ChatGPT destination')
  check(doc.documentElement.scrollWidth <= win.innerWidth, 'horizontal overflow')
  for (const id of ['example', 'copy']) {
    const box = el(id).getBoundingClientRect()
    check(box.height && box.top >= 0 && box.bottom <= win.innerHeight, id + ' off screen')
  }
  const details = doc.querySelector('details#instructions')
  const prompt = details.querySelector('#prompt')
  check(!details.open && prompt.textContent.trim(), 'expected a collapsed prompt')
  const story = el('story').textContent
  const original = prompt.textContent
  const initial = el('work').textContent
  check(el('role').textContent === (zh ? '课程设计师' : 'Learning designer'), 'first role')
  el('coach').click()
  check(el('role').textContent === (zh ? '企业培训师' : 'Training facilitator')
    && el('work').textContent !== initial, 'second role')
  check(el('story').textContent === story && prompt.textContent === original, 'keep the story and prompt fixed')
  el('design').click()
  check(el('work').textContent === initial, 'restore first role')
  el('example').append('SAMPLE_ONLY')
  let copied
  const clipboard = {writeText: text => { copied = text; return win.Promise.resolve() }}
  Object.defineProperty(win.navigator, 'clipboard', {value: clipboard})
  el('copy').click()
  await Promise.resolve()
  check(copied.trim() === prompt.textContent.trim() && !copied.includes('SAMPLE_ONLY'), 'copy prompt only')
  check(!details.open, 'copy expanded the prompt')
  clipboard.writeText = () => win.Promise.reject(Error('blocked'))
  el('copy').click()
  await Promise.resolve()
  check(details.open && prompt.getClientRects().length, 'manual copy unavailable')
}
window.addEventListener('load', async () => {
  try {
    await Promise.all(Array.from(document.querySelectorAll('iframe'), exercise))
    document.body.textContent = 'PASS mobile starter'
  } catch (error) {
    document.body.textContent = 'FAIL ' + error.stack
  }
})
"""


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class ChatGPTGuideTests(unittest.TestCase):
    def test_localised_readme_links(self):
        for name, query in [("README.md", ""), ("README.zh-CN.md", "?lang=zh")]:
            with self.subTest(name=name):
                self.assertIn(f"]({PAGE}{query})", (ROOT / name).read_text(encoding="utf-8"))

    def test_archived_download(self):
        # Pin the reviewed snapshot independently of subsequent edits to the skill.
        data = (ROOT / "docs" / ARCHIVE).read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(),
                         "748439e3cfc022bca15faafccdbed4be1c3b833c1258fb3d6cc09ee084ed3309")

    def test_versioned_download(self):
        subprocess.run([sys.executable, str(ROOT / "examples/render_chatgpt.py"), "--check"],
                       check=True, capture_output=True)
        guide = (ROOT / "docs" / GUIDE).read_text(encoding="utf-8")
        skill = ROOT / "skills/job-search"
        main = (skill / "SKILL.md").read_text(encoding="utf-8")
        references = set(re.findall(r"\]\((references/[^)#]+\.md)", main))
        self.assertIn(f"及 {len(references)} 份参考文档", guide)
        self.assertIn(f"and {len(references)} references", guide)
        for path in ["SKILL.md", *sorted(references)]:
            self.assertIn((skill / path).read_text(encoding="utf-8").rstrip(), guide)
        self.assertTrue(guide.endswith((ROOT / "LICENSE").read_text(encoding="utf-8").rstrip() + "\n"))
        html = (ROOT / "docs/chatgpt.html").read_text(encoding="utf-8")
        downloads = re.findall(r"<a\b[^>]*\sdownload(?=[\s=>])[^>]*>", html)
        self.assertTrue(any(f'href="{GUIDE}"' in link for link in downloads), GUIDE)

    @unittest.skipUnless(shutil.which("google-chrome"), "Chrome not available")
    def test_mobile_starter(self):
        with tempfile.TemporaryDirectory() as work:
            site = Path(work) / "site"
            site.mkdir()
            for name in ("chatgpt.html", "chatgpt.js", "chatgpt.css"):
                shutil.copyfile(ROOT / "docs" / name, site / name)
            (site / "index.html").write_text(
                '<!doctype html><meta charset="utf-8"><body>'
                '<iframe width="353" height="768" src="chatgpt.html?lang=zh"></iframe>'
                '<iframe width="390" height="844" src="chatgpt.html"></iframe>'
                '<script>' + DRIVER + '</script>', encoding="utf-8")
            with ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=site)) as http:
                thread = threading.Thread(target=http.serve_forever, daemon=True)
                thread.start()
                try:
                    proc = subprocess.run([
                        "google-chrome", "--headless", "--no-first-run", "--disable-background-networking",
                        "--disable-dev-shm-usage", "--disable-gpu", "--user-data-dir=" + str(Path(work) / "profile"),
                        "--dump-dom", f"http://127.0.0.1:{http.server_port}/"
                    ], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=45)
                finally:
                    http.shutdown()
                    thread.join()
            self.assertEqual(proc.returncode, 0, proc.stderr[-500:])
            self.assertIn("<body>PASS mobile starter</body>", proc.stdout, proc.stdout[-600:])
