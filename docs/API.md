# Python API

Everything below is standard-library only. Import from the repository root
(or add the root to `sys.path`, as the examples do).

```python
from lecture_qa import LectureQA, TfidfIndex, Chunk, chunk_text, Answer
```

## `LectureQA`

```python
LectureQA(index=None, min_score=0.08)
```

| Parameter | Meaning |
|---|---|
| `index` | An existing `TfidfIndex` (for example one loaded from JSON). A new empty index is created when omitted. |
| `min_score` | Confidence threshold. Chunks scoring below it are ignored; if none pass, `ask()` returns a refusal. Higher = stricter grounding. |

### `ingest_text(text, source="lecture.txt", **chunk_kwargs) -> int`

Chunks `text`, adds the chunks to the index, and returns how many chunks were
added. `source` is the label shown in citations. Extra keyword arguments are
forwarded to `chunk_text` (`max_chars`, `overlap`).

### `ingest_file(path, **chunk_kwargs) -> int`

Reads a UTF-8 text/Markdown file and ingests it. The citation source label is
the file's base name.

### `ask(question, k=3) -> Answer`

Searches the top `k` chunks, keeps those at or above `min_score`, ranks their
sentences by question-term overlap, de-duplicates, and assembles up to three
sentences with `[n]` citation markers.

- Raises `ValueError` for an empty or whitespace-only question.
- Returns a refusal `Answer` (`confident=False`, no citations) when nothing
  in the material passes the threshold.

## `Answer` and `Citation`

```python
answer = qa.ask("How does regularization help with overfitting?")
answer.question    # the question as asked
answer.text        # extractive answer with [1] markers (or the refusal text)
answer.confident   # True when grounded in the lectures, False on refusal
answer.citations   # list[Citation], in [n] marker order
answer.render()    # text + "Sources:" block, as printed by the CLI
```

Each `Citation` carries `chunk_id` (for example `sample_lecture.txt#2`),
`source`, `heading`, `score` (cosine similarity, rounded to 4 decimals), and
`excerpt` (the sentence taken from that chunk).

## `chunk_text(text, source="lecture.txt", max_chars=700, overlap=120) -> list[Chunk]`

Heading- and paragraph-aware splitting:

- `#` … `######` headings set the current section; text before the first
  heading belongs to `Introduction`.
- Paragraphs are packed into chunks up to `max_chars`; very long paragraphs
  are hard-split on sentence boundaries.
- Neighbouring chunks in the same section share an `overlap`-character tail
  so context is not lost at the seams.
- Raises `ValueError` when `max_chars < 100` or `overlap` is not in
  `[0, max_chars)`.

Each `Chunk` has `id` (`<source>#<n>`, 1-based), `source`, `heading`, `text`,
and `start_char`, plus `to_dict()` / `Chunk.from_dict(d)` for serialization.

## `TfidfIndex`

```python
index = TfidfIndex(chunks=None)
index.add(chunks)                 # extend and rebuild TF-IDF statistics
index.search(query, k=3)          # -> list[(score, Chunk)], best first
index.save("course.json")         # JSON: {"version": 1, "chunks": [...]}
index = TfidfIndex.load("course.json")
```

- Tokenization lowercases, keeps Unicode word tokens longer than one
  character, and removes English stopwords — Arabic lecture text works
  (see [`examples/arabic_lecture.py`](../examples/arabic_lecture.py)).
- Weighting is `1 + log(tf)` with smoothed IDF; ranking is cosine similarity.
- `search` returns `[]` for an empty index or a query with no known terms,
  and raises `ValueError` when `k < 1`.
- The saved JSON is plain and inspectable: open it to see exactly what was
  indexed.

## Optional LangChain bridge

```python
from lecture_qa.langchain_adapter import to_langchain_documents

docs = to_langchain_documents(qa.index.chunks)
# [Document(page_content=..., metadata={"source": ..., "heading": ..., "chunk_id": ...})]
```

Requires `pip install langchain-core`; without it the function raises
`RuntimeError` with that instruction. The core engine never depends on it.

## Worked examples

| Example | Shows |
|---|---|
| [`examples/basic_usage.py`](../examples/basic_usage.py) | Ingest, ask, read citations, handle a refusal |
| [`examples/persistent_index.py`](../examples/persistent_index.py) | Save the index to JSON and reload it |
| [`examples/custom_threshold.py`](../examples/custom_threshold.py) | Tune `min_score`, `max_chars`, and `overlap` |
| [`examples/multi_lecture.py`](../examples/multi_lecture.py) | Several sources in one index, citations per source |
| [`examples/arabic_lecture.py`](../examples/arabic_lecture.py) | Arabic lecture text, answered with citations |
