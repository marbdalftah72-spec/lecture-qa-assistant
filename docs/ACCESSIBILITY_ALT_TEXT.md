# Accessibility: alternative text for images

Every image in this repository carries alternative text, so the project
pages stay understandable with a screen reader, with images disabled, or
when a badge service is unreachable. This page records the verified
inventory and the rules for adding new images. A checker and a test keep
the inventory honest:

```bash
python3 tools/check_alt_text.py          # exit 0 = every image described
python3 -m unittest tests.test_alt_text -v
```

## Verified inventory (2026-12-23)

| Surface | Images | Alt text in place |
| --- | ---: | --- |
| `README.md` | 19 | 4 header badges (Python, License: MIT, Dependencies, Tests), the project logo (`Lecture Q&A Assistant logo`), 3 profile badges (Python, GitHub, LinkedIn), 2 example-row Python badges, 4 linked featured-project badges (Arabic AI Support, Arabic AI Research, Translation Memory, Portfolio), 5 tech-stack badges (LangChain, Markdown, JSON, GNU Bash, GitHub Actions) |
| `web/README.md` | 4 | Python, HTML5, CSS3, JavaScript badges |
| `docs/ASSETS.md` | 1 | `Lecture Q&A Assistant logo` |
| `docs/index.html` | 5 | Logo described with its motif (`Lecture Q&A Assistant logo — an open book with a magnifying glass`) plus 4 badges with their values (`Python 3.10+`, `License: MIT`, `Zero core dependencies`, `21 tests passing`) |
| `assets/logo.svg`, `assets/social-preview.svg` | 2 | `role="img"` with `aria-label` naming each graphic |

That is 31 image instances, none with empty or missing alternative text.
The logo and social-preview graphics were also rendered and inspected:
both show an open book with a magnifying glass beside the project name,
which is what their labels describe.

`docs/index.html` is the model to copy: its badge alts carry the badge
value, not just the badge topic. A few README badge alts are shorter
(`Dependencies`, `Tests`, repeated `Python`); they are never empty, and
future badge additions should follow the `docs/index.html` pattern and
include the value.

## Rules for new images

- **Informative images** (logo, diagrams, screenshots): alt text says
  what the image shows and why it is there, in one short sentence.
  Do not start with "image of" — the screen reader already says that.
- **Badges**: alt text carries the value, e.g. `Python 3.10+`, not only
  the topic. A badge that is also a link names its destination, e.g.
  the featured-project badges name the project they open.
- **Decorative images** (dividers, spacers): empty alt plus an explicit
  marker, `<img src="..." alt="" role="presentation">`, so the checker
  can tell intent from omission. Markdown cannot express this, so
  decorative graphics belong in HTML, not Markdown.
- **SVG files**: give the root element `role="img"` and an
  `aria-label`, as `assets/logo.svg` does, or a `<title>` child.
- **Arabic content**: alt text follows the language of the surrounding
  page. On an Arabic page write the alt in Arabic and keep the page
  `lang="ar" dir="rtl"` so the screen reader pronounces it correctly;
  keep proper names (Python, GitHub) in their usual spelling.

## What the checker enforces

`tools/check_alt_text.py` (standard library only) scans the surfaces in
the table above and fails on Markdown images with empty alt, HTML
`<img>` tags with no `alt` attribute or an unmarked empty alt, and SVG
graphics with `role="img"` but no accessible name. When a new surface
starts carrying images, add its path to `DEFAULT_PATHS` in the checker
and a row to the inventory table here, in the same change.
