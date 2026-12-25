"""Real PDF output qualification; requires the documented pinned dependencies and Chromium."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ENTRY = Path(__file__).with_name("mdpdf.py").resolve()


class RealPdfSafetyTests(unittest.TestCase):
    def test_render_refuses_collision_and_preserves_neighboring_html(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "notes.md"
            output = root / "guide.pdf"
            neighbor = root / "guide.html"
            original = "# Qualification\n\n## Math\n\n$E=mc^2$ and $$x^2+y^2=z^2$$.\n"
            source.write_text(original, encoding="utf-8")
            neighbor.write_text("unrelated HTML", encoding="utf-8")

            def run(*extra):
                return subprocess.run(
                    [sys.executable, str(ENTRY), str(source), "-o", str(output), *extra],
                    capture_output=True, text=True, timeout=60,
                )

            first = run()
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertTrue(output.read_bytes().startswith(b"%PDF-"))
            first_bytes = output.read_bytes()
            self.assertGreater(len(first_bytes), 1000)
            collision = run()
            self.assertEqual(collision.returncode, 2, collision.stderr)
            self.assertIn("--overwrite", collision.stderr)
            self.assertEqual(output.read_bytes(), first_bytes)

            replacement = run("--overwrite", "--title", "Replacement")
            self.assertEqual(replacement.returncode, 0, replacement.stderr)
            self.assertTrue(output.read_bytes().startswith(b"%PDF-"))
            self.assertNotEqual(output.read_bytes(), first_bytes)
            self.assertEqual(source.read_text(encoding="utf-8"), original)
            self.assertEqual(neighbor.read_text(encoding="utf-8"), "unrelated HTML")
            self.assertFalse(list(root.glob(".mdpdf-*")))


if __name__ == "__main__":
    unittest.main()
