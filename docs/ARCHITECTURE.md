# Architecture

A small, inspectable retrieval pipeline. Every stage is plain Python with no
hidden state, so an answer can always be traced back to the exact lecture
sentence it came from.

```text
lecture .txt/.md
      │
      ▼
lecture_qa/chunking.py    heading/paragraph-aware chunks + overlap
      │                   Chunk(id, source, heading, text, start_char)
      ▼
lecture_qa/index.py       TF-IDF vectors, cosine search, JSON persistence
      │                   TfidfIndex.search(query, k) -> [(score, Chunk)]
      ▼
lecture_qa/qa.py          threshold filter, sentence ranking, de-duplication,
      │                   extractive answer + citations, or an honest refusal
      ▼
Answer(text, citations, confident)  ──►  main.py CLI (demo | ask | ingest | chat)

lecture_qa/langchain_adapter.py   optional: chunks -> LangChain Documents
arabic-lecture-bm25-retrieval/    companion module: offline Arabic BM25 retrieval
```

## Design choices

- **Extractive, not generative.** Answer sentences are lifted from the
  lectures, never generated, so the assistant cannot invent facts. The
  trade-off is plainer phrasing; for study material, verifiability wins.
- **Refusal over guessing.** If no chunk reaches `min_score` (default
  `0.08`), the result is `confident=False` with no citations — visibly
  different from a grounded answer.
- **TF-IDF over embeddings.** The whole index is transparent JSON. You can
  open `course.json`, read every chunk, and see why a question matched.
  Ranking quality is lexical: questions phrased with the lecture's own terms
  match best.
- **Headings are metadata, not decoration.** Chunking never merges across a
  heading boundary, and the heading travels into every citation, so a reader
  can jump straight to the right section.
- **Zero-dependency core.** Python 3.10+ standard library only. LangChain
  support is an optional adapter, not a requirement.

## Data flow details

1. **Chunking** splits on blank lines, tracks the current `#` heading, packs
   paragraphs up to `max_chars` (700 by default), hard-splits longer
   paragraphs on sentence boundaries, and carries an `overlap` tail (120
   characters by default) into the next chunk of the same section.
2. **Indexing** tokenizes heading + text (Unicode-aware, English stopwords
   removed), builds `1 + log(tf)` vectors with smoothed IDF, and precomputes
   vector norms for cosine search.
3. **Answering** takes the top-`k` chunks above threshold, scores each
   sentence by distinct question-term overlap (chunk score breaks ties),
   drops duplicate sentences, and keeps at most three sentences. Citation
   numbers follow first-use order of their chunks.
4. **Persistence** stores only chunks (`{"version": 1, "chunks": [...]}`);
   TF-IDF statistics are rebuilt on load, so the file stays small and
   diffable.

## Limits, stated plainly

- Lexical matching: synonyms that never appear in the lecture will not match.
- Sentence splitting is punctuation-based; heavily abbreviated text can split
  awkwardly.
- One index is in-memory; very large corpora would want an incremental or
  on-disk index behind the same `LectureQA` API.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

`tests/test_lecture_qa.py` covers the core contract (chunking, cited answers,
refusal, persistence). `tests/test_lecture_qa_extended.py` adds multi-source
citations, Arabic text, threshold behaviour, and index edge cases.
