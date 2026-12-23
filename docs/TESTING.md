# Testing and Validation Guide

This guide explains how to validate Lecture QA Assistant locally: what the
existing test suite covers, which invariants must never regress, and how to
add a test when behaviour changes. For measuring retrieval quality on a
labelled question set (recall, citation coverage, abstention accuracy), see
[EVALUATION.md](EVALUATION.md) instead — this page is about correctness
checks, not quality metrics.

## Run the suite

The core is pure Python standard library, and the tests use `unittest`, so
no installation step is needed. From the repository root:

```bash
python3 -m unittest discover -s tests -v
```

Run one file while iterating:

```bash
python3 -m unittest tests.test_lecture_qa -v
python3 -m unittest tests.test_lecture_qa_extended -v
python3 -m unittest tests.test_additional_examples -v
```

A green run means every discovered test passed. Do not hard-code a test
count in documentation or badges without re-running discovery first: the
count changes whenever a test is added.

## What each test file covers

| File | Coverage |
|---|---|
| `tests/test_lecture_qa.py` | Heading preservation and chunk-id format, long-text splitting, invalid chunking arguments, ingest, a cited in-scope answer, out-of-scope refusal, empty-question error, index save/load round-trip, stopword removal in `tokenize` |
| `tests/test_lecture_qa_extended.py` | Multi-source citations carrying the right source and heading, chunk-id uniqueness across sources, the three-sentence answer cap, Arabic question answered with citation, Arabic out-of-scope refusal, empty-index refusal, very-high `min_score` refusal, invalid `k` in search, empty-index search, alphanumeric tokens such as `l2`, chunking never merging across headings, saved index preserving source and heading |
| `tests/test_additional_examples.py` | The exam-review example separating answered from refused questions, and the citation-audit example passing for a grounded answer |

## Invariants that must never regress

These are the behaviours the suite exists to protect. A change that breaks
any of them is a failure, not a trade-off:

1. **Grounded answers only.** A confident answer is extractive text from the
   ingested lectures, with `[1]`-style citation markers in the text.
2. **Citations attached.** Every confident answer carries citations with
   source file, heading, chunk id, and score; the first citation points at
   the material the answer came from.
3. **Honest refusal.** An out-of-scope question, an empty index, or a
   `min_score` threshold nothing can pass all produce
   `answer.confident == False` and an empty citation list — never a guess.
4. **Chunk integrity.** Headings are preserved, chunks never merge across
   headings, and chunk ids stay unique across multiple ingested sources.
5. **Persistence fidelity.** Saving the TF-IDF index to JSON and loading it
   back preserves chunks, sources, and headings, and search still works.
6. **Input validation.** Empty questions, invalid chunking arguments, and
   invalid search `k` raise `ValueError` instead of failing silently.
7. **Arabic parity.** Arabic lecture text is answered with citations, and
   an Arabic out-of-scope question is refused, exactly like English.

## Manual validation (two minutes)

Automated tests cover the API; also sanity-check the CLI end to end:

```bash
# Demo: two cited answers, then a deliberate refusal
python3 main.py demo

# In-scope question against the sample lecture
python3 main.py ask "What does the learning rate control?" --file data/sample_lecture.txt

# Out-of-scope question: must refuse, not answer from general knowledge
python3 main.py ask "What is the capital of France?" --file data/sample_lecture.txt
```

Check that each confident answer lists its sources with heading, chunk id,
and score, and that the out-of-scope question returns the refusal message
with no sources.

## Adding a test

- Use small synthetic lecture text written for the test (see the `TREES`,
  `FORESTS`, and `ARABIC` fixtures in `tests/test_lecture_qa_extended.py`).
  Never commit private or copyrighted course material as a fixture.
- Test both sides of answering: any new in-scope case needs a matching
  refusal case, so abstention cannot silently regress.
- Arabic text handling changes need at least one Arabic test case, not
  only English ones.
- Assert on the public contract (`answer.confident`, `answer.citations`,
  citation source/heading), not on exact similarity scores, which may
  legitimately shift when ranking is tuned.
- A ranking or `min_score` change also needs an evaluation run per
  [EVALUATION.md](EVALUATION.md); unit tests alone cannot show whether
  retrieval got better or worse.

## Troubleshooting

- **`ModuleNotFoundError: lecture_qa`** — run from the repository root, or
  use discovery (`-s tests`) so the tests' own path setup applies.
- **A refusal test starts answering** — treat it as a real regression:
  check whether `min_score`, tokenisation, or chunking changed before
  touching the test. Weakening a refusal assertion to make the suite green
  hides exactly the failure this project is built to prevent.
- **Scores differ from the README demo** — scores depend on the ingested
  material and chunking settings; validate behaviour (confident/refused,
  correct citation), not exact score values.
