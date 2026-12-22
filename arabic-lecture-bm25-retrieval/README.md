# Arabic Lecture BM25 Retrieval

Offline, key-free lexical retrieval over Arabic and English lecture files,
built with the Python standard library only. No network, no API key, no
embeddings, and no language model.

This is **lexical BM25 retrieval with extractive, cited answers** — it is not
semantic search. Every returned sentence is copied verbatim from the source
lecture and carries its provenance (file, page or chunk, character offsets).
When the evidence is weak or the question is out of scope, the system abstains
with a stated reason instead of guessing.

## Features

- Arabic normalisation: diacritics and tatweel removal, alef/ya/ta-marbuta
  unification.
- Sentence-aware chunking (about 600 characters, one-sentence overlap).
- BM25 ranking (k1=1.5, b=0.75) with an exact-phrase bonus and a
  question-coverage factor.
- File loading for TXT/MD (UTF-8, then Windows-1256 for older Arabic files)
  and DOCX via the standard library; PDF only when `pypdf` is installed,
  otherwise an explicit error.
- Full provenance on every answer and an honest `mode` label in each response:
  `local-lexical-bm25-extractive (no API key, no embeddings, no LLM)`.

## Run

```bash
python3 -m unittest test_local_retrieval -v   # 12 tests
python3 benchmark.py                          # synthetic benchmark
```

A small Arabic demo lecture is included in `demo_lecture_ar.txt`.

## Limits

A paraphrase that shares no words with the lecture will not match. That is a
declared limit of lexical retrieval, and the abstention gate exists for
exactly that case.

## Topics

arabic-nlp, bm25, information-retrieval, lecture-qa, offline, python,
extractive-qa, provenance
