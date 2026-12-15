"""Keep both public entry points linked to the reviewed ChatGPT download."""
import hashlib
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
PAGE = "https://alfiezgx-dev.github.io/job-search-skills/chatgpt.html"
GUIDE = "Job-Search-with-Receipts-ChatGPT-v3.2.0.txt"


class ChatGPTGuideTests(unittest.TestCase):
    def test_localised_readme_links(self):
        for name, query in [("README.md", ""), ("README.zh-CN.md", "?lang=zh")]:
            with self.subTest(name=name):
                self.assertIn(f"]({PAGE}{query})", (ROOT / name).read_text(encoding="utf-8"))

    def test_versioned_download(self):
        # Pin the reviewed snapshot independently of subsequent edits to the skill.
        data = (ROOT / "docs" / GUIDE).read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(),
                         "748439e3cfc022bca15faafccdbed4be1c3b833c1258fb3d6cc09ee084ed3309")
        html = (ROOT / "docs/chatgpt.html").read_text(encoding="utf-8")
        downloads = re.findall(r"<a\b[^>]*\sdownload(?=[\s=>])[^>]*>", html)
        self.assertTrue(any(f'href="{GUIDE}"' in link for link in downloads), GUIDE)
