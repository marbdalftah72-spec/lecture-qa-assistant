"""Alt-text guard: every image in the repo surfaces must be describable.

Run with:  python3 -m unittest tests.test_alt_text -v
       or:  python3 -m pytest tests/test_alt_text.py
"""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "check_alt_text", ROOT / "tools" / "check_alt_text.py"
)
checker = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(checker)


class CheckTextTests(unittest.TestCase):
    def test_markdown_image_with_alt_passes(self):
        count, problems = checker.check_text("![Lecture logo](assets/logo.svg)", ".md")
        self.assertEqual((count, problems), (1, []))

    def test_markdown_image_with_empty_alt_fails(self):
        count, problems = checker.check_text("![](assets/logo.svg)", ".md")
        self.assertEqual(count, 1)
        self.assertEqual(len(problems), 1)

    def test_html_img_without_alt_fails(self):
        _, problems = checker.check_text('<img src="logo.svg">', ".html")
        self.assertEqual(len(problems), 1)

    def test_html_decorative_img_with_empty_alt_passes(self):
        _, problems = checker.check_text(
            '<img src="divider.svg" alt="" role="presentation">', ".html"
        )
        self.assertEqual(problems, [])

    def test_svg_role_img_needs_a_name(self):
        _, problems = checker.check_text('<svg role="img"><rect/></svg>', ".svg")
        self.assertEqual(len(problems), 1)
        _, problems = checker.check_text(
            '<svg role="img" aria-label="Lecture logo"><rect/></svg>', ".svg"
        )
        self.assertEqual(problems, [])


class RepositorySurfacesTests(unittest.TestCase):
    def test_repo_images_all_have_alt_text(self):
        paths = [ROOT / p for p in checker.DEFAULT_PATHS]
        total, problems = checker.check_paths(paths)
        self.assertGreater(total, 0)
        self.assertEqual(problems, [])


if __name__ == "__main__":
    unittest.main()
