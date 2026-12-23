# Lecture Q&A Assistant

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![License: MIT](https://img.shields.io/badge/License-MIT-green)
![Dependencies](https://img.shields.io/badge/core%20dependencies-zero-brightgreen)
![Tests](https://img.shields.io/badge/tests-21%20passing-brightgreen)

**Ask questions, get answers only from your own lecture material — with a citation for every sentence, and an honest refusal when the answer is not in the lectures.**

No API key. No cloud. No hallucinated facts. The core engine is pure Python standard library: heading-aware chunking, a TF-IDF index with cosine search, and extractive answer assembly that quotes the lecture itself. An optional bridge exports chunks as LangChain `Document` objects if you want to plug the same material into a LangChain retriever or chain.

Built by **Ammar** — AI/ML and NLP software, Egypt.
[LinkedIn](https://www.linkedin.com/in/ammar-abdelfttah-4279b0325/) · [GitHub](https://github.com/marbdalftah72-spec)

---

## Why this exists

Readers re-read whole lecture notes to find one definition. Generic chatbots answer from memory and sometimes invent details that were never in the course. This assistant takes the opposite approach:

- **Grounded by construction** — answers are sentences lifted from your lectures, never generated text, so they cannot invent facts.
- **Citations always** — every answer lists the source file, the lecture heading, the chunk id, and the similarity score, so you can verify it in seconds.
- **Refuses out-of-scope questions** — if nothing in the material passes the confidence threshold, it says so instead of guessing.
- **Runs anywhere** — Python 3.10+, zero dependencies, no API key, works fully offline.

## Quick start

```bash
git clone https://github.com/marbdalftah72-spec/lecture-qa-assistant.git
cd lecture-qa-assistant

# 1) Run the built-in demo (3 questions, the last one is refused on purpose)
python3 main.py demo

# 2) Ask your own question against the sample lecture
python3 main.py ask "What does the learning rate control?" --file data/sample_lecture.txt

# 3) Index your lectures once, then query the saved index
python3 main.py ingest data/sample_lecture.txt --index index.json
python3 main.py ask "What is overfitting?" --index index.json

# 4) Interactive chat over one or more lecture files
python3 main.py chat --file data/sample_lecture.txt
```

### Real demo output

```text
$ python3 main.py demo

Q: What is gradient descent and what does the learning rate control?
Gradient descent is an optimization algorithm used to minimize a loss function. [1]
The learning rate controls the size of each step: a learning rate that is too large
can overshoot the minimum, while a learning rate that is too small makes training
very slow. [1] The validation set is used to tune hyperparameters such as the
learning rate and to select the best model. [2]

Sources:
  [1] sample_lecture.txt — Gradient Descent (sample_lecture.txt#2, score 0.54)
  [2] sample_lecture.txt — Train, Validation and Test Sets (sample_lecture.txt#4, score 0.09)

Q: How does regularization help with overfitting?
L2 regularization penalizes large weights, and dropout randomly disables neurons
during training to reduce overfitting. [1] Overfitting happens when a model
memorizes the training data instead of learning general patterns, so it performs
well on training data but poorly on new data. [1] Regularization discourages
overly complex models by adding a penalty term to the loss function. [1]

Sources:
  [1] sample_lecture.txt — Overfitting and Regularization (sample_lecture.txt#3, score 0.47)

Q: What is the capital of France?
I could not find this in the lecture material. Try rephrasing, or add the
relevant lecture first.
```

That third answer is the point: the capital of France is not in the machine-learning lecture, so the assistant refuses rather than answering from general knowledge.

## Using your own lectures

Lecture files are plain text or Markdown. Use `#` headings to mark sections — headings are preserved and shown in citations:

```markdown
# Gradient Descent

Gradient descent is an optimization algorithm used to minimize a loss function...

# Overfitting and Regularization

Overfitting happens when a model memorizes the training data...
```

Then:

```bash
# Multiple files at once
python3 main.py ask "What is dropout?" --file week1.md --file week2.md

# Or build a reusable index from a whole folder of lectures
python3 main.py ingest lectures/week1.md lectures/week2.md lectures/week3.md --index course.json
python3 main.py ask "How is the test set used?" --index course.json
python3 main.py chat --file lectures/week1.md --file lectures/week2.md
```

## Python API

```python
from lecture_qa import LectureQA

qa = LectureQA()                                   # min_score=0.08 by default
qa.ingest_file("data/sample_lecture.txt")          # or qa.ingest_text(text, source="week1.md")

answer = qa.ask("How does regularization help with overfitting?")
print(answer.text)          # extractive answer with [1] citation markers
print(answer.confident)     # True — False when the question is out of scope
for c in answer.citations:
    print(c.source, c.heading, c.chunk_id, c.score)

print(answer.render())      # the formatted answer + Sources block used by the CLI
```

More runnable snippets live in [`examples/`](examples/):

| Example | What it shows |
|---|---|
| [`examples/basic_usage.py`](examples/basic_usage.py) | Ingest text, ask questions, read citations, handle a refusal |
| [`examples/persistent_index.py`](examples/persistent_index.py) | Save the TF-IDF index to JSON and reload it in a new process |
| [`examples/custom_threshold.py`](examples/custom_threshold.py) | Tune `min_score` and chunk size/overlap for stricter or looser matching |

## How it works

```text
lecture .txt/.md ──► chunking.py          heading/paragraph-aware chunks + overlap
                   ──► index.py           TF-IDF vectors, cosine search, JSON persistence
question ──────────► qa.py                sentence ranking, extractive answer, citations,
                                          confidence threshold → refuses out-of-scope
                   ──► langchain_adapter.py  optional: export chunks as LangChain Documents
main.py            CLI: demo | ask | ingest | chat
```

1. **Chunking** (`lecture_qa/chunking.py`) — splits lectures on headings and paragraphs, hard-splits very long paragraphs on sentence boundaries, and keeps a small overlap between neighbouring chunks so context is not lost at the seams. Every chunk carries its source file, heading, and a stable id like `sample_lecture.txt#2`.
2. **Indexing** (`lecture_qa/index.py`) — tokenizes with stopword removal, builds TF-IDF vectors (`1 + log(tf)` weighting, smoothed IDF), and ranks chunks by cosine similarity. The index saves/loads as plain JSON — inspectable, diffable, no binary format.
3. **Answering** (`lecture_qa/qa.py`) — takes the top chunks above the confidence threshold, ranks their sentences by question-term overlap, de-duplicates, and assembles up to three sentences with `[n]` markers mapped to full citations. Below threshold: a refusal, no citations, `confident=False`.

## Optional LangChain integration

The core needs nothing, but if you already use LangChain you can hand the same chunks to a LangChain retriever/chain:

```bash
pip install langchain-core
```

```python
from lecture_qa import LectureQA
from lecture_qa.langchain_adapter import to_langchain_documents

qa = LectureQA()
qa.ingest_file("data/sample_lecture.txt")
docs = to_langchain_documents(qa.index.chunks)
# docs: [Document(page_content=..., metadata={"source": ..., "heading": ..., "chunk_id": ...}), ...]
```

## Project structure

```text
lecture-qa-assistant/
├── main.py                     # CLI: demo | ask | ingest | chat
├── lecture_qa/
│   ├── __init__.py
│   ├── chunking.py             # heading-aware chunking with overlap
│   ├── index.py                # TF-IDF index, cosine search, JSON persistence
│   ├── qa.py                   # extractive answering + citations + refusal
│   └── langchain_adapter.py    # optional LangChain Document export
├── data/
│   └── sample_lecture.txt      # sample ML lecture used by the demo and tests
├── examples/
│   ├── basic_usage.py
│   ├── persistent_index.py
│   └── custom_threshold.py
├── tests/
│   └── test_lecture_qa.py      # 21 unit tests (two files, see below)
├── requirements.txt            # core: none; optional langchain-core noted inside
├── NOTICE.txt                  # attribution
└── LICENSE                     # MIT
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

```text
Ran 21 tests in 0.016s
OK
```

Coverage: heading preservation, long-text splitting, invalid chunk arguments, ingestion, cited answers, out-of-scope refusal, empty-question rejection, index save/load round-trip, and stopword tokenization.

## Design decisions

- **Extractive, not generative** — answers are sentences from the lectures, so they cannot invent facts. The trade-off (less fluent phrasing) is deliberate: for study material, verifiability beats fluency.
- **Citations always** — source file, heading, chunk id, and similarity score on every confident answer; no citations on a refusal, so the two cases can never be confused.
- **Confidence threshold** — `min_score=0.08` by default; raise it for stricter grounding, lower it for broader recall (see `examples/custom_threshold.py`).
- **Stdlib core** — runs anywhere with no API key and no install step; LangChain is an optional bridge, not a hard dependency.
- **Transparent index** — TF-IDF over embeddings keeps the whole pipeline inspectable: you can open `index.json` and see exactly what was indexed.

## Roadmap ideas

- PDF/DOCX ingestion alongside `.txt`/`.md`
- Optional embedding-based ranking behind the same `LectureQA` API
- Per-course index merging and incremental updates
- A small web UI over the same core engine

## Attribution & license

Original application code by **Ammar**, MIT License (see `LICENSE`).
Built to work with [LangChain](https://github.com/langchain-ai/langchain) (MIT); no upstream code is copied — the optional adapter only imports its public `Document` API. See `NOTICE.txt`.

## Documentation

| Document | What it covers |
|---|---|
| [`docs/QUICKSTART.md`](docs/QUICKSTART.md) | 60-second setup, CLI reference, reading citations, troubleshooting |
| [`docs/API.md`](docs/API.md) | `LectureQA`, `Answer`/`Citation`, `chunk_text`, `TfidfIndex`, LangChain bridge |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Pipeline design, data flow, stated limits |

Two more runnable examples:

| Example | What it shows |
|---|---|
| [`examples/multi_lecture.py`](examples/multi_lecture.py) | Several lecture sources in one index, citations labelled per source |
| [`examples/arabic_lecture.py`](examples/arabic_lecture.py) | Arabic lecture text answered with citations, out-of-scope refusal |

`tests/test_lecture_qa_extended.py` adds 12 tests on top of the original 9:
multi-source citations, unique chunk ids across sources, Arabic questions and
refusals, empty-index and high-threshold refusal, invalid search `k`,
alphanumeric tokenization, heading-boundary chunking, and index save/load
preserving source and heading — 21 tests in total, all passing with
`python3 -m unittest discover -s tests -v`.

The companion module in
[`arabic-lecture-bm25-retrieval/`](arabic-lecture-bm25-retrieval/) provides
offline BM25 retrieval over Arabic lecture text with its own tests and
benchmark.

## Logo and additional examples

![Lecture Q&A Assistant logo](assets/logo.svg)

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat&logo=python&logoColor=white)
![GitHub](https://img.shields.io/badge/GitHub-lecture--qa--assistant-181717?style=flat&logo=github&logoColor=white)
![LinkedIn](https://img.shields.io/badge/LinkedIn-Ammar-0A66C2?style=flat&logo=linkedin&logoColor=white)

| Example | What it shows |
|---|---|
| ![Python](https://img.shields.io/badge/-Python-3776AB?style=flat&logo=python&logoColor=white) [`examples/exam_review.py`](examples/exam_review.py) | Batch review questions with answered/refused coverage reporting |
| ![Python](https://img.shields.io/badge/-Python-3776AB?style=flat&logo=python&logoColor=white) [`examples/citation_audit.py`](examples/citation_audit.py) | Verify citations against the indexed chunks |

See [`docs/ADDITIONAL_EXAMPLES.md`](docs/ADDITIONAL_EXAMPLES.md) for how to
run them. Current LinkedIn profile:
[linkedin.com/in/ammar-abdelfattah-ai](https://www.linkedin.com/in/ammar-abdelfattah-ai/)

With `tests/test_additional_examples.py`, the suite contains 23 tests:
`python3 -m unittest discover -s tests -v`.

## Evaluation and repository guide

Two guides in `docs/` complete the picture above — how answer quality is
measured, and how this repository itself is organised on GitHub:

| Guide | What it covers |
|---|---|
| [`docs/EVALUATION.md`](docs/EVALUATION.md) | Measuring retrieval and refusal instead of eyeballing answers: Recall@k and MRR for whether the right chunk is found, citation coverage for whether every answer sentence carries a source, abstention accuracy for answering in-scope questions while refusing out-of-scope ones, and latency per `ask()` call. It also shows how to build a labelled question set and use it as a regression quality gate before and after changes to chunking, tokenization, TF-IDF weighting, or the `min_score` threshold. |
| [`docs/github-features.md`](docs/github-features.md) | What is set up in this repository for GitHub Actions, Issues, pull requests, Discussions, Wiki, and Projects, with links to each area. |

A change that raises recall but breaks abstention counts as a regression
here: refusing a question the lectures cannot answer is a core feature of
this assistant, not a side effect. Tune `min_score` on a labelled set
rather than by feel, and add every real failure as a new labelled row so
the same miss cannot silently return.

## Featured projects

Related NLP and retrieval work by Ammar, each with its own README, setup and limits:

| Project | What it does |
|---|---|
| [![Arabic AI Support](https://img.shields.io/badge/Arabic_AI_Support-0a0e17?style=flat-square&logo=python&logoColor=white)](https://github.com/marbdalftah72-spec/arabic-ai-support-platform) | Arabic AI customer-support platform in pure Python: TF-IDF retrieval, cited answers and human escalation |
| [![Arabic AI Research](https://img.shields.io/badge/Arabic_AI_Research-0a0e17?style=flat-square&logo=huggingface&logoColor=white)](https://github.com/marbdalftah72-spec/arabic-ai-research-platform) | Arabic NLP research workbench in pure Python: normalization, dialect ID, from-scratch embeddings/retrieval, RAG with citations, evaluation harness |
| [![Translation Memory](https://img.shields.io/badge/Translation_Memory-0a0e17?style=flat-square&logo=googletranslate&logoColor=white)](https://github.com/marbdalftah72-spec/translation-memory-platform) | Dependency-free translation memory platform in pure Python: fuzzy matching, glossary enforcement, linguistic QA, TMX-like exchange |
| [![Portfolio](https://img.shields.io/badge/Portfolio-0a0e17?style=flat-square&logo=githubpages&logoColor=white)](https://github.com/marbdalftah72-spec/portfolio) | Personal AI and systems engineering portfolio: interactive web showcase, architecture deck and project demos |

## Tools and formats

The core engine needs only the Python standard library (see the badges at the
top of this README). The tools and formats below are the rest of what this
repository actually uses, each with its official brand mark:

| Tool / format | Where it is used here |
|---|---|
| ![LangChain](https://img.shields.io/badge/LangChain-optional_bridge-1C3C3C?style=flat&logo=langchain&logoColor=white) | Optional only: `lecture_qa/langchain_adapter.py` exports chunks as LangChain `Document` objects; the core never imports it |
| ![Markdown](https://img.shields.io/badge/Markdown-lecture_input-000000?style=flat&logo=markdown&logoColor=white) | Lecture files may be Markdown; `#` headings mark sections and are preserved in citations |
| ![JSON](https://img.shields.io/badge/JSON-index_persistence-000000?style=flat&logo=json&logoColor=white) | The TF-IDF index saves and loads as plain, inspectable JSON (`index.json`) |
| ![GNU Bash](https://img.shields.io/badge/GNU_Bash-CLI_examples-4EAA25?style=flat&logo=gnubash&logoColor=white) | Every quick-start, ingest, ask and test command in this README is shown as a Bash session |
| ![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-repository_automation-2088FF?style=flat&logo=githubactions&logoColor=white) | Repository automation setup, documented in [docs/github-features.md](docs/github-features.md) |
