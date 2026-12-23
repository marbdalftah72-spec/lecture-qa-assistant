# Badge deduplication audit

Badges were added to the README in several passes, so the same fact is now
shown more than once and one badge has drifted out of date. This page records
the audit, the canonical badge set to keep, and a checker that stops the
duplication from coming back. Nothing was removed to produce this page:
merging the duplicates below is a deliberate follow-up change for the
repository owner to approve, because it edits existing README lines.

Run the checker any time (standard library only, reads, never edits):

```bash
python3 tools/check_badges.py              # exit 1 while findings remain
python3 tools/check_badges.py --warn-only  # report only
```

## Findings in the current README

| # | Finding | Where |
|---|---|---|
| 1 | Semantic duplicate: `Python 3.10+` badge appears twice with different styling (plain blue in the header, Python-logo version later) | header badge row, and "Logo and additional examples" |
| 2 | Exact duplicate: the icon-only Python badge URL appears twice, once per example row | the two example rows in "Logo and additional examples" |
| 3 | Repeated alt text: `Python` is the alt text of four badge images, which is noisy for screen readers | header, logo section, both example rows |
| 4 | Stale count: the header badge says `tests-21 passing`, while the README body states the suite contains 23 tests | header badge row vs. "Logo and additional examples" |

All eight distinct badge URLs above were checked live and returned HTTP 200,
so none of this is a broken-image problem; it is purely duplication and one
out-of-date number. The four "Featured projects" badges are not duplicates:
each one links to a different project. The GitHub and LinkedIn badges each
appear once. `docs/ASSETS.md` inventories the logo and social-preview
assets; this page covers only badge duplication.

## Canonical badge set (keep one of each)

Header row — the single place for project facts:

- Python version (`Python 3.10+`), one copy, preferably the logo version
- License (`MIT`)
- Core dependencies (`zero`)
- Tests, with the count matching the suite as stated in the README body

Elsewhere:

- GitHub and LinkedIn profile badges: one copy each, in the logo section
- Example rows: no per-row Python icon badge; the example filename already
  says it is Python, and the header badge covers the version
- Featured projects: one linked badge per project, as now

## Ready cleanup, awaiting owner approval

Applied exactly as written, this removes only the duplicate badge images and
corrects the stale count; no other README text changes:

1. Header: keep one `Python 3.10+` badge (logo version) and update the test
   badge from `tests-21 passing` to the current suite count stated in the
   body (23 at audit time; re-check before applying).
2. "Logo and additional examples": drop the second `Python 3.10+` badge,
   keep the GitHub and LinkedIn badges.
3. Example rows: drop the icon-only Python badge from both rows, keep the
   example links and descriptions.
4. Re-run `python3 tools/check_badges.py`; it should report
   `no badge duplication found` and exit 0.

## Rule for future badges

Before adding a badge, run the checker and search the README for the same
label. A new badge must state a fact no existing badge states, carry alt
text that differs from every other badge, and — for counts — match the
number stated in the README body. If a fact changes (test count, Python
version), update the one canonical badge instead of adding another.
