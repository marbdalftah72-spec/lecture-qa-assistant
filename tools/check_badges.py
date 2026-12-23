#!/usr/bin/env python3
"""Badge deduplication checker for this repository's README (stdlib only).

Why this exists
---------------
Badges accumulated across several README sections, so the same fact ended up
shown more than once (for example the Python version badge) and one badge
drifted out of date (the test-count badge versus the test count stated in
the README body). This script makes that visible instead of relying on
eyeballing the rendered page.

What it reports
---------------
1. Exact duplicate badge image URLs.
2. Semantic duplicates: shields.io badges whose label/message say the same
   thing even when style, colour, or ``logo=`` parameters differ
   (``Python-3.10+`` in blue vs. ``Python-3.10+`` with the Python logo).
3. Repeated alt text across badge images.
4. A stale test-count badge: a ``tests-N passing`` badge whose N disagrees
   with an ``N tests`` statement elsewhere in the same README.

Usage
-----
    python3 tools/check_badges.py              # check README.md, exit 1 on findings
    python3 tools/check_badges.py --warn-only  # report only, always exit 0
    python3 tools/check_badges.py path/to.md   # check another Markdown file

It never edits anything; removing or merging a duplicate badge is a
deliberate, reviewed change. See docs/BADGE_DEDUPLICATION.md for the
canonical badge set and the current audit.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import unquote, urlparse

IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")
TEST_BADGE_RE = re.compile(r"tests-(\d+)(?:%20|\s|_)?passing", re.IGNORECASE)
# Only total-count statements, not "adds 12 tests on top of the original 9".
TEST_COUNT_RES = [
    re.compile(r"\b(\d+)\s+tests\s+in\s+total\b", re.IGNORECASE),
    re.compile(r"\bsuite\s+contains\s+(\d+)\s+tests\b", re.IGNORECASE),
    re.compile(r"\b(\d+)\s+tests\s+in\s+the\s+suite\b", re.IGNORECASE),
]


def semantic_key(url: str) -> str | None:
    """Normalise a shields.io badge URL to its label/message meaning.

    ``https://img.shields.io/badge/Python-3.10%2B-blue`` and
    ``https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat&logo=python``
    both become ``python|3.10+``: style, colour, and logo parameters are
    presentation, not meaning. A badge with an empty label
    (``badge/-Python-3776AB``) becomes ``|python``.
    """
    parsed = urlparse(url)
    if "img.shields.io" not in parsed.netloc or "/badge/" not in parsed.path:
        return None
    slug = unquote(parsed.path.split("/badge/", 1)[1])
    slug = slug.replace("--", "\0").replace("__", "\1")
    parts = [p.replace("\0", "-").replace("\1", "_") for p in slug.split("-")]
    if len(parts) >= 3:
        label, message = parts[0], "-".join(parts[1:-1])
    elif len(parts) == 2:
        label, message = "", parts[0]
    else:
        return None
    return f"{label.strip().lower()}|{message.strip().lower()}"


def check(text: str) -> list[str]:
    findings: list[str] = []
    images = IMAGE_RE.findall(text)
    badges = [(alt, url) for alt, url in images if "img.shields.io" in url]

    for url, count in sorted(Counter(url for _, url in badges).items()):
        if count > 1:
            findings.append(f"exact duplicate badge URL x{count}: {url}")

    by_key: dict[str, list[str]] = defaultdict(list)
    for _alt, url in badges:
        key = semantic_key(url)
        if key:
            by_key[key].append(url)
    for key, urls in sorted(by_key.items()):
        if len(urls) > 1 and len(set(urls)) > 1:
            findings.append(
                f"semantic duplicate badge '{key}' x{len(urls)} "
                f"(same label/message, different styling): {sorted(set(urls))}"
            )

    for alt, count in sorted(Counter(alt for alt, _ in badges).items()):
        if alt and count > 1:
            findings.append(f"repeated badge alt text x{count}: {alt!r}")

    badge_counts = {int(n) for n in TEST_BADGE_RE.findall(text)}
    body_counts = {int(n) for rx in TEST_COUNT_RES for n in rx.findall(text)}
    for n in sorted(badge_counts):
        newer = sorted(c for c in body_counts if c != n)
        if newer:
            findings.append(
                f"stale test badge: badge says {n} passing, "
                f"README body also states {newer} tests"
            )
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("path", nargs="?", default="README.md")
    parser.add_argument("--warn-only", action="store_true",
                        help="report findings but exit 0")
    args = parser.parse_args(argv)

    text = Path(args.path).read_text(encoding="utf-8")
    findings = check(text)
    if not findings:
        print(f"{args.path}: no badge duplication found")
        return 0
    print(f"{args.path}: {len(findings)} badge finding(s)")
    for finding in findings:
        print(f"  - {finding}")
    return 0 if args.warn_only else 1


if __name__ == "__main__":
    sys.exit(main())
