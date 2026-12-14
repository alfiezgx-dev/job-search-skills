"""Browser privacy and path reversal checks, using a local isolated demo."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
import unittest

ROOT = Path(__file__).resolve().parents[1]


def fixture(site):
    site.mkdir()
    for name in ("interview.html", "interview.css", "interview.js"):
        shutil.copyfile(ROOT/"docs"/name, site/name)
    shutil.copyfile(ROOT/"tests/interview-ui.js", site/"interview-ui.js")
    (site/"index.html").write_text(
        '<!doctype html><meta charset="utf-8"><body>'
        '<iframe width="360" height="880" src="interview.html?lang=zh"></iframe>'
        '<iframe width="1280" height="880" src="interview.html?lang=en"></iframe>'
        '<script src="interview-ui.js"></script>',
        encoding="utf-8")


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class InterviewPageTests(unittest.TestCase):
    def test_private(self):
        doc = (ROOT/"docs/interview.html").read_text(encoding="utf-8")
        for rule in ("default-src 'none'", "connect-src 'none'", "form-action 'none'", "script-src 'self'"):
            self.assertIn(rule, doc)
        self.assertNotRegex(doc, r'<(?:form|input|textarea)\b')
        js = (ROOT/"docs/interview.js").read_text(encoding="utf-8")
        self.assertNotRegex(js, r'\b(localStorage|sessionStorage|indexedDB|sendBeacon|innerHTML|fetch)\b')

    @unittest.skipUnless(shutil.which("google-chrome"), "Chrome not available")
    def test_interview_browser(self):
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
                self.assertIn("<body>PASS interview 360 zh, 1280 en</body>",p.stdout,p.stdout[-600:])
