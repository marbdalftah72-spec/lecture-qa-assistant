#!/usr/bin/env python3
"""Alt-text checker for Lecture Q&A Assistant (Python standard library only).

Flags images that a screen reader cannot describe:
- Markdown images with empty alt text:  ![](x.png)
- HTML <img> tags with no alt attribute, or an empty alt that is not
  explicitly marked decorative (role="presentation" / aria-hidden="true")
- SVG files with role="img" but neither aria-label nor a <title> element

Usage:
    python3 tools/check_alt_text.py [path ...]

With no arguments it checks the repository surfaces that carry images:
README.md, web/README.md, docs/ASSETS.md, docs/index.html and assets/*.svg.
Exit code 0 means every checked image has alternative text.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PATHS = [
    "README.md",
    "web/README.md",
    "docs/ASSETS.md",
    "docs/index.html",
    "assets/logo.svg",
    "assets/social-preview.svg",
]

MD_IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
HTML_IMG = re.compile(r"<img\b[^>]*>", re.IGNORECASE)
ATTR = re.compile(r"""(\w[\w-]*)\s*=\s*(?:"([^"]*)"|'([^']*)')""")


def _attrs(tag: str) -> dict[str, str]:
    return {m.group(1).lower(): (m.group(2) or m.group(3) or "") for m in ATTR.finditer(tag)}


def check_text(text: str, suffix: str) -> tuple[int, list[str]]:
    """Return (image_count, problems) for one file's text."""
    problems: list[str] = []
    count = 0
    if suffix == ".svg":
        if 'role="img"' in text or "role='img'" in text:
            count = 1
            has_label = bool(re.search(r'aria-label\s*=\s*"[^"]+"', text))
            has_title = bool(re.search(r"<title[^>]*>[^<]+</title>", text))
            if not (has_label or has_title):
                problems.append('SVG with role="img" has no aria-label or <title>')
        return count, problems
    for alt, src in MD_IMAGE.findall(text):
        count += 1
        if not alt.strip():
            problems.append(f"Markdown image with empty alt: {src}")
    for tag in HTML_IMG.findall(text):
        count += 1
        attrs = _attrs(tag)
        decorative = attrs.get("role") == "presentation" or attrs.get("aria-hidden") == "true"
        if "alt" not in attrs:
            problems.append(f"<img> without alt attribute: {attrs.get('src', '?')}")
        elif not attrs["alt"].strip() and not decorative:
            problems.append(
                f"<img> with empty alt not marked decorative: {attrs.get('src', '?')}"
            )
    return count, problems


def check_paths(paths: list[Path]) -> tuple[int, list[str]]:
    total = 0
    problems: list[str] = []
    for path in paths:
        if not path.exists():
            problems.append(f"missing file: {path}")
            continue
        count, found = check_text(path.read_text(encoding="utf-8"), path.suffix.lower())
        total += count
        problems.extend(f"{path}: {p}" for p in found)
    return total, problems


def main(argv: list[str]) -> int:
    paths = [Path(a) for a in argv] or [ROOT / p for p in DEFAULT_PATHS]
    total, problems = check_paths(paths)
    for problem in problems:
        print(problem)
    print(f"alt-text check: {total} image(s), {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
