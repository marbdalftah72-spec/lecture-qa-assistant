# Assets and logos

Visual identity for Lecture Q&A Assistant. Everything here is additive
documentation of assets that already live in this repository, plus one new
social-preview source file. Nothing in the README was changed to add this page.

## Logo

![Lecture Q&A Assistant logo](../assets/logo.svg)

- File: [`assets/logo.svg`](../assets/logo.svg) (640 x 220, SVG)
- Motif: an open lecture book with a magnifier, matching what the tool does —
  search the lecture material and cite what it finds.
- Alt text used in the README: `Lecture Q&A Assistant logo`.
- The SVG carries `role="img"` and an `aria-label`, so screen readers announce
  it as an image with a name instead of reading path data.

## Social preview

- File: [`assets/social-preview.svg`](../assets/social-preview.svg)
  (1280 x 640, the size GitHub recommends for repository social previews)
- Same palette and book/magnifier motif as the logo, scaled up, with the
  project name, a one-line description, and the repository address.
- GitHub's social preview is set in repository Settings and accepts PNG, JPG,
  or GIF (under 1 MB), not SVG. To use this file there, export it to PNG at
  1280 x 640 first, for example:

  ```bash
  # with rsvg-convert (librsvg) installed
  rsvg-convert -w 1280 -h 640 assets/social-preview.svg -o social-preview.png
  ```

  Then upload `social-preview.png` under Settings -> Social preview.
  Until that upload is done, link previews keep using GitHub's default card;
  this file is the ready-to-export source, not a claim that the upload happened.

## Palette

Taken from `assets/logo.svg`, reused unchanged in the social preview:

| Role | Hex |
|---|---|
| Background navy | `#0f2a43` |
| Accent blue (text lines, border) | `#2563eb` |
| Accent amber (magnifier) | `#f59e0b` |
| Page white | `#ffffff` |
| Page tint | `#dbeafe` |
| Subtitle blue | `#bfdbfe` |

## Badges already in the README

These shields.io badges are already present in `README.md` and are listed
here only as an inventory — do not add a second copy:

| Badge | Where |
|---|---|
| Python 3.10+ | README header and logo section |
| License: MIT | README header |
| Core dependencies: zero | README header |
| Tests passing | README header |
| GitHub repository | README logo section |
| LinkedIn (Ammar) | README logo section |

Badge logos (`logo=python`, `logo=github`, `logo=linkedin`) are the official
brand marks served by shields.io / Simple Icons; no brand artwork is copied
into this repository.

## Usage notes

- Prefer the SVG logo in docs and slides; it scales without blurring.
- Keep the navy background behind the logo — the book pages are white and
  disappear on a white page without it.
- Do not recolor the amber magnifier; it is the one warm accent that makes
  the mark recognizable at small sizes.
