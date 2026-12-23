# Algorithms Lab

A guided tour of the algorithms already inside this repository, with a
runnable companion: [`examples/algorithms_lab.py`](../examples/algorithms_lab.py).
Every formula below is read from the current source
(`lecture_qa/chunking.py`, `lecture_qa/index.py`, `lecture_qa/qa.py`),
not from a textbook variant. Run the lab, change one knob at a time,
and watch the real pipeline respond.

```bash
python examples/algorithms_lab.py
```

## 1. Chunking (`chunk_text`)

- The lecture is split into paragraphs; a Markdown heading line
  (`#` … `######`) attaches its title to the paragraphs that follow,
  and every chunk records that heading plus its source name.
- Paragraphs are packed into chunks of at most `max_chars`
  (default 700). A paragraph longer than the limit is hard-split,
  preferring a sentence boundary (`. `) past the halfway point.
- When a chunk is flushed because the next piece would overflow,
  the last `overlap` characters (default 120) are carried into the
  next chunk — but only within the same heading, so context never
  bleeds across sections.
- Chunk ids are `"<source>#<n>"`, which is what citations point at.

Lab experiment 1 shows the trade-off: smaller `max_chars` gives more,
more focused chunks (sharper citations, less context per chunk);
overlap preserves sentences that straddle a boundary at the cost of
duplicated text in the index.

## 2. TF-IDF index (`TfidfIndex`)

Tokenization lowercases the text, keeps alphanumeric tokens longer
than one character, and drops a small English stop-word list.
Each chunk (heading + text) becomes a sparse vector:

- term frequency, log-scaled: `tf(t) = 1 + log(count(t))`
- inverse document frequency, smoothed:
  `idf(t) = log((1 + n) / (1 + df(t))) + 1`, where `n` is the number
  of chunks and `df(t)` counts chunks containing `t`
- weight: `w(t) = tf(t) * idf(t)`

The `+1` smoothing means a term appearing in every chunk still gets
weight 1 instead of 0, and log-scaling means repeating a word ten
times matters far less than ten times as much.

Search builds the same vector for the question and scores every chunk
by cosine similarity, `dot(q, c) / (|q| * |c|)`, keeping only
positive scores and returning the top `k` (default 3). The scan is
linear in the number of chunks and in the number of distinct question
terms — simple and exact, which suits lecture-scale corpora; there is
no approximate-nearest-neighbour index to tune or misconfigure.

Lab experiment 2 prints the raw cosine scores, including the empty
result for a question whose terms never occur in the lecture.

## 3. Answer assembly and refusal (`LectureQA.ask`)

- Hits below `min_score` (default 0.08) are discarded. If none
  survive, the assistant refuses and asks for a rephrasing instead of
  guessing — experiment 3 shows how raising the threshold turns weak
  matches into refusals.
- Sentences inside surviving chunks are ranked first by how many
  distinct question terms they contain, then by their chunk's cosine
  score; duplicates are removed and at most three sentences are kept.
- Each kept sentence is emitted with a citation marker, and the
  citation list records chunk id, source, heading, and the rounded
  score — so every claim in an answer can be traced to its chunk.

Experiment 4 varies `k`: more chunks can support a broader answer,
but each extra chunk is also a chance to pull in off-topic sentences,
which is why the sentence-overlap ranking sits on top of the cosine
ranking rather than trusting chunk order alone.

## What this lab is not

The synthetic lecture in the lab script demonstrates behaviour; it
measures nothing. Accuracy, recall, and abstention quality on real
material belong in a labelled evaluation — see
[`docs/EVALUATION.md`](EVALUATION.md). Known limits of the approach:
matching is lexical, so a question using synonyms absent from the
lecture can be refused even when the topic is covered, and tables or
equations flattened into plain text lose their layout.
