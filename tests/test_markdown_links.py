"""Guard against broken relative links and images in the documentation.

External URLs (badges, GitHub, LinkedIn) are intentionally not fetched here:
this suite must stay offline and deterministic, matching the zero-dependency
core. What it does verify, for every audited documentation surface, is that
each relative Markdown link, Markdown image, and HTML ``src``/``href``
resolves to a file or directory that actually exists in the repository, and
that the shipped SVG assets are well-formed SVG documents.

Run with either of:
    python -m unittest tests.test_markdown_links
    python -m pytest tests/test_markdown_links.py
"""

import re
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]

# Documentation surfaces covered by the link/image audit. Keep this list
# explicit so a new page is added deliberately rather than silently skipped.
AUDITED_FILES = [
    "README.md",
    "assets/README.md",
    "web/README.md",
    "arabic-lecture-bm25-retrieval/README.md",
    "docs/index.html",
]

MARKDOWN_LINK = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
HTML_REF = re.compile(r"""(?:src|href)\s*=\s*["']([^"']+)["']""")
SKIPPED_SCHEMES = {"http", "https", "mailto", "data", "tel", "ftp"}


def audited_paths():
    paths = [ROOT / name for name in AUDITED_FILES]
    paths.extend(sorted((ROOT / "docs").glob("*.md")))
    return paths


def relative_targets(path):
    """Yield (raw_target, resolved_path) for each relative reference."""
    text = path.read_text(encoding="utf-8")
    refs = MARKDOWN_LINK.findall(text) + HTML_REF.findall(text)
    for ref in refs:
        if not ref or ref.startswith("#"):
            continue
        parts = urlsplit(ref)
        if parts.scheme in SKIPPED_SCHEMES or ref.startswith("//"):
            continue
        target = unquote(parts.path)
        if not target:
            continue
        yield ref, (path.parent / target).resolve()


class MarkdownLinkTests(unittest.TestCase):
    def test_audited_files_exist(self):
        for path in audited_paths():
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertTrue(path.is_file(), f"missing audited file: {path}")

    def test_relative_links_and_images_resolve(self):
        broken = []
        checked = 0
        for path in audited_paths():
            if not path.is_file():
                continue
            for ref, resolved in relative_targets(path):
                checked += 1
                if not resolved.exists():
                    broken.append(
                        f"{path.relative_to(ROOT)}: {ref!r} -> {resolved}"
                    )
        self.assertGreater(checked, 0, "audit found no relative references")
        self.assertEqual(broken, [], "broken relative links/images:\n" + "\n".join(broken))

    def test_svg_assets_are_well_formed(self):
        for name in ("assets/logo.svg", "assets/social-preview.svg"):
            with self.subTest(asset=name):
                text = (ROOT / name).read_text(encoding="utf-8").strip()
                self.assertTrue(text.startswith("<svg"), f"{name} does not start with <svg")
                self.assertIn('xmlns="http://www.w3.org/2000/svg"', text)
                self.assertTrue(text.endswith("</svg>"), f"{name} does not end with </svg>")


if __name__ == "__main__":
    unittest.main()
