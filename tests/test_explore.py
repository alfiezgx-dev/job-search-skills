"""Run the bilingual matcher and exercise the real page on loopback when Chrome is available."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
import unittest

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
TESTS = ROOT / "tests"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class ExploreTests(unittest.TestCase):
    def test_local_only(self):
        page = (DOCS / "explore.html").read_text(encoding="utf-8")
        self.assertIn('http-equiv="Content-Security-Policy"', page)
        for directive in ("default-src 'none'", "connect-src 'none'", "form-action 'none'",
                          "script-src 'self'", "base-uri 'none'"):
            self.assertIn(directive, page)
        for path in (DOCS / "explore-engine.js", DOCS / "explore.js"):
            self.assertNotRegex(path.read_text(encoding="utf-8"),
                                r"\b(localStorage|sessionStorage|indexedDB|sendBeacon|innerHTML)\b")

    @unittest.skipUnless(shutil.which("node"), "Node unavailable")
    def test_engine(self):
        for script in (DOCS / "explore.js", TESTS / "explore-ui.js"):
            subprocess.run(["node", "--check", script], check=True, timeout=15)
        subprocess.run(["node", TESTS / "explore-engine.cjs"], check=True, timeout=30)
        subprocess.run(["node", ROOT / "benchmarks/ownership.cjs"], check=True, timeout=30)

    @unittest.skipUnless(shutil.which("google-chrome"), "Google Chrome unavailable")
    def test_browser(self):
        # Serve only the packaged exercise and its test driver, with no user files or profile.
        with tempfile.TemporaryDirectory() as work:
            site = Path(work) / "site"
            site.mkdir()
            for filename in ("explore.html", "explore-engine.js", "explore.js", "explore.css"):
                shutil.copyfile(DOCS / filename, site / filename)
            shutil.copyfile(TESTS / "explore-ui.js", site / "explore-ui.js")
            (site / "index.html").write_text("""
                <!doctype html><meta charset="utf-8">
                <iframe width="390" height="844" src="explore.html?lang=zh"></iframe>
                <iframe width="1280" height="900" src="explore.html"></iframe>
                <script src="explore-ui.js"></script>
            """, encoding="utf-8")
            handler = partial(QuietHandler, directory=site)
            with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                try:
                    result = subprocess.run([
                        "google-chrome", "--headless", "--no-first-run", "--disable-gpu",
                        "--disable-background-networking", "--disable-dev-shm-usage",
                        "--user-data-dir=" + str(Path(work) / "profile"),
                        "--dump-dom", f"http://127.0.0.1:{server.server_port}/",
                    ], text=True, encoding="utf-8", errors="replace", capture_output=True, timeout=45)
                finally:
                    server.shutdown()
                    thread.join()
            self.assertEqual(result.returncode, 0, result.stderr[-1500:])
            self.assertIn("<body>PASS 390 zh, 1280 en</body>", result.stdout,
                          result.stdout[-2000:] + result.stderr[-500:])
