"""Offline CV extraction with fictional inputs and mocked optional PDF tools."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/job-search/scripts"))
import intake


class IntakeTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def source(self, data, name="cv.txt"):
        path = self.root / name
        path.write_bytes(data)
        return path

    def docx(self, xml):
        path = self.root / "example.docx"
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as doc:
            doc.writestr("word/document.xml", xml)
            doc.writestr("word/comments.xml", "unpublished note")
            doc.writestr("../outside", "never extracted")
        return path

    def test_stdout_and_numbering(self):
        path = self.source("  Lin Example\r\n\n  • 设计\t2024".encode("utf-8-sig"), "CV.MD")
        with redirect_stdout(StringIO()) as out:
            intake.main([str(path)])
        self.assertEqual(out.getvalue(), "L1: Lin Example\nL2: • 设计\t2024\n")
        self.assertEqual(list(self.root.iterdir()), [path])

    def test_private_output_and_no_overwrite(self):
        path = self.source(b"Example")
        dest = self.root / "private" / "lines.txt"
        with redirect_stdout(StringIO()) as out:
            intake.main([str(path), "--out", str(dest)])
        self.assertEqual(out.getvalue(), "")
        self.assertEqual(dest.read_text(), "L1: Example\n")
        if os.name == "posix":
            self.assertEqual(dest.stat().st_mode & 0o077, 0)
        for existing in (path, dest):
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                intake.main([str(path), "--out", str(existing)])
        self.assertEqual(path.read_bytes(), b"Example")
        self.assertEqual(dest.read_text(), "L1: Example\n")

    def test_invalid_input(self):
        for data, name in [(b"", "blank.md"), (b"\x00cv", "binary.txt"),
                           (b"\xff", "bad.txt"), (b"cv", "cv.doc"), (b"bad zip", "cv.docx")]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                intake.extract(self.source(data, name))
        with patch.object(intake, "MAX_INPUT", 2), self.assertRaisesRegex(ValueError, "exceeds"):
            intake.extract(self.source(b"ABC"))

    def test_docx_preserves_runs_breaks_and_tables(self):
        path = self.docx("""<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
          <w:body><w:p><w:r><w:t>Des</w:t></w:r><w:r><w:t>ign</w:t><w:tab/>
          <w:t>Lead</w:t><w:br/><w:t>Example &amp; Co</w:t></w:r></w:p>
          <w:tbl><w:tr><w:tc><w:p><w:r><w:t>Research</w:t></w:r></w:p></w:tc></w:tr></w:tbl>
          </w:body></w:document>""")
        self.assertEqual(intake.extract(path), "L1: Design\tLead\nL2: Example & Co\nL3: Research\n")
        self.assertFalse((self.root / "outside").exists())

    def test_docx_rejects_oversize_malformed_and_entity_declarations(self):
        with patch.object(intake, "MAX_XML", 512), self.assertRaisesRegex(ValueError, "exceeds"):
            intake.extract(self.docx(b"x" * 10000))
        for bad in ("<broken>", '<?xml version="1.0" encoding="FAKE"?><cv/>'):
            with self.assertRaisesRegex(ValueError, "Cannot read DOCX"):
                intake.extract(self.docx(bad))
        dtd = '<!DOCTYPE cv [<!ENTITY x "example">]><cv>&x;</cv>'
        for encoding in ("utf-8", "utf-16"):
            with self.subTest(encoding=encoding), self.assertRaisesRegex(ValueError, "declaration"):
                intake.extract(self.docx(dtd.encode(encoding)))

    @patch("intake.shutil.which", return_value="/tools/pdftotext")
    @patch("intake.subprocess.run")
    def test_converter_input_and_scan(self, run, which):
        path = self.source(b"%PDF-sample", "-odd name.pdf")
        run.return_value.stdout = b"Example\fResearch"
        self.assertEqual(intake.extract(path), "L1: Example\nL2: Research\n")
        self.assertNotIn(str(path), run.call_args.args[0])
        self.assertEqual(run.call_args.kwargs["input"], b"%PDF-sample")
        self.assertFalse(run.call_args.kwargs.get("shell", False))
        run.return_value.stdout = b"\n\f"
        with self.assertRaisesRegex(ValueError, "OCR"):
            intake.extract(path)

    @patch("intake.shutil.which", return_value="pdftotext")
    @patch("intake.subprocess.run", side_effect=subprocess.CalledProcessError(1, ["pdftotext"]))
    def test_pdf_error_creates_no_output(self, run, which):
        dest = self.root / "no.txt"
        src = self.source(b"private example", "broken.pdf")
        with redirect_stderr(StringIO()) as err, self.assertRaises(SystemExit):
            intake.main([str(src), "--out", str(dest)])
        self.assertIn("conversion failed", err.getvalue())
        self.assertNotIn("private example", err.getvalue())
        self.assertFalse(dest.exists())

    @patch("intake.shutil.which", return_value=None)
    def test_optional_pdf_fallback_and_missing_engine(self, which):
        src = self.source(b"PDF example", "cv.pdf")
        pages = [Mock(), Mock()]
        pages[0].extract_text.return_value = "One"
        pages[1].extract_text.return_value = "Two"
        module = SimpleNamespace(PdfReader=Mock(return_value=SimpleNamespace(pages=pages)))
        with patch.dict(sys.modules, {"pypdf": module}):
            self.assertEqual(intake.extract(src), "L1: One\nL2: Two\n")
        with patch.dict(sys.modules, {"pypdf": None}), self.assertRaisesRegex(ValueError, "pdftotext or pypdf"):
            intake.extract(src)
