"""Protect the published demo and catch broken first-run instructions."""
from pathlib import Path
import hashlib
import json
import re
import unittest
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]


class ReleaseTests(unittest.TestCase):
    def test_docs_links(self):
        for path in [*ROOT.glob('*.md'), *ROOT.glob('docs/*.md'), *ROOT.glob('skills/**/*.md'),
                     *ROOT.glob('examples/*.md'), *ROOT.glob('benchmarks/*.md')]:
            for link in re.findall(r'\]\(([^)]+)\)', path.read_text(encoding="utf-8")):
                if link.startswith('https://'):
                    continue
                target, _, anchor = link.partition('#')
                dest = (path.parent / target).resolve() if target else path
                self.assertTrue(dest.is_relative_to(ROOT) and dest.is_file(), (path, link))
                if anchor:
                    text = dest.read_text(encoding="utf-8")
                    headings = [h.lower().replace(" ", "-") for h in re.findall(r'^#+ (.+)$', text, re.M)]
                    self.assertIn(anchor, headings)

    def test_browser_assets_match_pages(self):
        # A cached script can leave the language switch hidden on newer HTML.
        for name in ("hour", "plan", "interview", "field", "explore", "chatgpt"):
            page = ROOT / "docs" / (name + ".html")
            html = page.read_text(encoding="utf-8")
            assets = re.findall(r'(?:href|src)="([a-z-]+\.(?:js|css))([^"]*)"', html)
            self.assertIn(name + ".js", [filename for filename, _ in assets])
            for filename, suffix in assets:
                digest = hashlib.sha256((page.parent / filename).read_bytes()).hexdigest()[:10]
                self.assertEqual(suffix, "?v=" + digest,
                                 f"Update {page.name} to use {filename}?v={digest}")

    def test_public_language_choices(self):
        # English documentation has one explicit opt-in. Localized demo links
        # should never drop a Chinese reader into the English version.
        for name in ("README", "GUIDE"):
            english = (ROOT / f"{name}.md").read_text(encoding="utf-8")
            switch = f"[简体中文]({name}.zh-CN.md)"
            self.assertEqual(english.count(switch), 1)
            self.assertNotRegex(english.replace(switch, ""), r"[一-鿿]")
            chinese = (ROOT / f"{name}.zh-CN.md").read_text(encoding="utf-8")
            self.assertIn(f"[English]({name}.md)", chinese)
            for text, locale in ((english, ["en"]), (chinese, ["zh"])):
                for href in re.findall(r"\]\((https://alfiezgx-dev.github.io/job-search-skills/[^)]+)\)", text):
                    url = urlsplit(href)
                    if url.path.endswith(".html") and not url.path.endswith("packet.html"):
                        self.assertEqual(parse_qs(url.query).get("lang", ["en"]), locale, href)
        for doc in (ROOT / "skills").glob("*/SKILL.md"):
            header = doc.read_text(encoding="utf-8").split("---", 2)[1]
            self.assertNotRegex(header, r"[一-鿿]", doc)
            self.assertIn("Chinese", header, doc)

    def test_public_files_are_known(self):
        """Keep real searches, exported receipts and private documents out of Pages."""
        names = {p.relative_to(ROOT / 'docs').as_posix()
                 for p in (ROOT / 'docs').rglob('*') if p.is_file()}
        self.assertEqual(names, {'.nojekyll', 'index.html', 'ledger.md', 'packet.html', 'shortlist.md',
                                 'leverage.md', 'decisions.html', 'outcomes.md', 'discovery.html',
                                 'explore.html', 'explore.css', 'explore.js', 'explore-engine.js',
                                 'field.html', 'field.css', 'field.js',
                                 'plan-card.png', 'plan-card-zh.png', 'career-card.png',
                                 'chatgpt.html', 'chatgpt.css', 'chatgpt.js', 'chatgpt-card.jpg',
                                 'Job-Search-with-Receipts-ChatGPT-v3.2.0.txt',
                                 'Job-Search-with-Receipts-ChatGPT-v3.3.0.txt',
                                 'plan.html', 'plan.css', 'plan.js', 'plan-engine.js',
                                 'hour.html', 'hour.css', 'hour.js', 'hour-data.js',
                                 'interview.html', 'interview.css', 'interview.js'})

    def test_fixture_domains(self):
        path = ROOT / 'examples'
        search = json.loads((path / 'search.json').read_text(encoding='utf-8'))
        packet = json.loads((path / 'packet.json').read_text(encoding='utf-8'))
        self.assertIs(packet["fictional"], True)
        portfolio = json.loads((path / "portfolio.json").read_text(encoding="utf-8"))
        for record in [*search['jobs'], *portfolio['jobs'], packet]:
            self.assertIn(urlsplit(record['url']).hostname, {'jobs.example.org', 'example.org'})
        self.assertTrue(packet["contact"].endswith('@example.org'))

    def test_demo_has_no_contact_links_or_mailbox_addresses(self):
        for path in (ROOT / 'docs').glob('*.html'):
            html = path.read_text(encoding="utf-8")
            self.assertNotIn('mailto:', html.lower())
            for domain in re.findall(r'[\w.+-]+@([\w.-]+\.[a-zA-Z]{2,})', html):
                self.assertEqual(domain, 'example.org')
