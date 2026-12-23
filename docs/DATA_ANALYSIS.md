# Corpus data analysis

Retrieval quality starts with the data being indexed. Before tuning
`min_score` or chunk sizes, inspect the lecture corpus itself with
[`analysis/corpus_report.py`](../analysis/corpus_report.py) — standard
library only, using the same `chunk_text`, `tokenize`, and TF-IDF
statistics (`TfidfIndex.df` / `TfidfIndex.idf`) as the search index,
so the numbers describe exactly what retrieval sees.

## Run it

From the repository root:

    python3 analysis/corpus_report.py
    python3 analysis/corpus_report.py lecture1.txt lecture2.md --csv chunks.csv

With no arguments it analyses `data/sample_lecture.txt`. The optional
CSV has one row per chunk (`chunk_id, source, heading, chars, tokens`)
for plotting or spreadsheet work.

## What it reports

| Statistic | Why it matters |
|---|---|
| Chars and chunks per source, headings found | A lecture with one heading or very few chunks gives weak citations; split it with `#` headings. |
| Chunk length min / median / max | Very long chunks dilute cosine scores; very short ones lose context. Compare against `max_chars=700` / `overlap=120` defaults. |
| Tokens, vocabulary, type-token ratio | A low ratio means heavy term repetition; a very high ratio on a large corpus can mean OCR noise or mixed languages. |
| Hapax terms (seen exactly once) | Terms that occur once can only match one chunk — useful for spotting typos and one-off jargon. |
| Most widespread terms (document frequency) | Terms in nearly every chunk carry little ranking signal, however often they appear. |
| Most discriminative repeated terms (IDF) | The terms that actually separate one lecture section from another; good question vocabulary. |

## Sample run

Output on the bundled `data/sample_lecture.txt` (computed by the
script, not hard-coded — rerun it to reproduce):

```
sample_lecture.txt: 1421 chars -> 4 chunks, 4 headings ['Gradient Descent', 'Introduction to Machine Learning', 'Overfitting and Regularization', 'Train, Validation and Test Sets']
Chunks: 4 (chars min/median/max = 266/324.0/375)
Tokens: 153  Vocabulary: 97  Type-token ratio: 0.634  Hapax terms (seen once): 70
Most widespread terms (term, chunks containing it):
  learning=4, training=4, data=3, model=3, patterns=2, new=2, unseen=2, while=2, used=2, loss=2
Most discriminative repeated terms (term, IDF):
  patterns=1.51, new=1.51, unseen=1.51, while=1.51, used=1.51, loss=1.51, function=1.51, parameters=1.51, rate=1.51, large=1.51
```

Reading it: the sample is small (4 chunks), so most terms are hapax
and IDF ties are expected. On a real course corpus, watch instead for
headings that produce a single oversized chunk, widespread terms that
dominate every section, and vocabulary growth as lectures are added.

For measuring answer quality after this data check, see
[`docs/EVALUATION.md`](EVALUATION.md); for the API surface used here,
see [`docs/API.md`](API.md).
