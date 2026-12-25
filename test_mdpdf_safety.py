import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import types

# File-publication tests do not require a browser or rendering dependencies.
with patch.dict(sys.modules, {"markdown": types.ModuleType("markdown")}):
    import mdpdf


class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.src = self.root / "notes.md"
        self.src.write_text("# Notes\nOriginal")
        self.pdf = self.root / "notes.pdf"
        self.html = self.root / "notes.html"

    def run_cli(self, *args, fail=False, render_error=False):
        def render(_html, pdf):
            pdf.write_bytes(b"PDF")
            if render_error:
                raise RuntimeError("render failed")
        with patch.object(sys, "argv", ["mdpdf.py", str(self.src), *map(str, args)]), \
             patch.object(mdpdf, "build_html", return_value="HTML"), \
             patch.object(mdpdf, "render_pdf", side_effect=render):
            if fail:
                with self.assertRaises(SystemExit) as ctx:
                    mdpdf.main()
                self.assertEqual(ctx.exception.code, 2)
            elif render_error:
                with self.assertRaises(RuntimeError):
                    mdpdf.main()
            else:
                mdpdf.main()

    def test_pdf_leaves_existing_html_untouched(self):
        self.html.write_text("existing")
        self.run_cli()
        self.assertEqual(self.pdf.read_bytes(), b"PDF")
        self.assertEqual(self.html.read_text(), "existing")

    def test_existing_pdf_requires_opt_in(self):
        self.pdf.write_bytes(b"old")
        self.run_cli(fail=True)
        self.assertEqual(self.pdf.read_bytes(), b"old")
        self.run_cli("--overwrite")
        self.assertEqual(self.pdf.read_bytes(), b"PDF")

    def test_html_only_no_clobber(self):
        self.html.write_text("old")
        self.run_cli("--html-only", fail=True)
        self.assertEqual(self.html.read_text(), "old")
        self.run_cli("--html-only", "--overwrite")
        self.assertEqual(self.html.read_text(), "HTML")

    def test_source_aliases_refused(self):
        import os
        self.run_cli("-o", self.src, "--overwrite", fail=True)
        os.link(self.src, self.pdf)
        self.run_cli("--overwrite", fail=True)
        self.assertEqual(self.src.read_text(), "# Notes\nOriginal")

    def test_symlink_and_dangling_link_refused(self):
        self.pdf.symlink_to(self.src)
        self.run_cli("--overwrite", fail=True)
        self.pdf.unlink()
        missing = self.root / "missing"
        self.pdf.symlink_to(missing)
        self.run_cli("--overwrite", fail=True)
        self.assertFalse(missing.exists())

    def test_render_failure_preserves_old_output(self):
        self.pdf.write_bytes(b"old")
        self.run_cli("--overwrite", render_error=True)
        self.assertEqual(self.pdf.read_bytes(), b"old")
        self.assertFalse(list(self.root.glob(".mdpdf-*")))

    def test_concurrent_output_not_clobbered(self):
        staged = self.root / "staged"
        staged.write_bytes(b"new")
        self.pdf.write_bytes(b"other")
        with patch.object(mdpdf, "check_output"):
            with self.assertRaises(FileExistsError):
                mdpdf.publish_output(self.src, staged, self.pdf, False)
        self.assertEqual(self.pdf.read_bytes(), b"other")


if __name__ == "__main__":
    unittest.main()
