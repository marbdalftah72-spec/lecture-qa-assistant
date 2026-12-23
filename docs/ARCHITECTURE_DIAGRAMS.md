# Architecture Diagrams

Visual companion to [ARCHITECTURE.md](ARCHITECTURE.md). The diagrams below
render natively on GitHub (Mermaid) and describe the same pipeline the text
document explains: heading-aware chunking, a transparent TF-IDF index,
extractive answering with citations, and an honest refusal when retrieval
confidence is too low. Every parameter shown is a real default from the
codebase, not an illustration.

## Pipeline overview

```mermaid
flowchart TD
    A["lecture .txt / .md"] --> B["lecture_qa/chunking.py<br/>heading/paragraph-aware chunks<br/>max_chars 700, overlap 120"]
    B --> C["Chunk(id, source, heading, text, start_char)"]
    C --> D["lecture_qa/index.py<br/>TF-IDF vectors: 1 + log(tf), smoothed IDF<br/>precomputed norms, cosine search"]
    D --> E["TfidfIndex.search(query, k)<br/>returns score + Chunk pairs"]
    E --> F{"any chunk at or above<br/>min_score (default 0.08)?"}
    F -- "no" --> G["Answer(confident=False)<br/>no citations, honest refusal"]
    F -- "yes" --> H["lecture_qa/qa.py<br/>sentence ranking by question-term overlap<br/>de-duplication, at most 3 sentences"]
    H --> I["Answer(text, citations, confident=True)"]
    I --> J["main.py CLI<br/>demo | ask | ingest | chat"]
    G --> J
    C -. "optional adapter" .-> K["lecture_qa/langchain_adapter.py<br/>chunks to LangChain Documents"]
    D -. "persistence" .-> L["course.json<br/>{version: 1, chunks: [...]}<br/>TF-IDF rebuilt on load"]
```

## Ask sequence

```mermaid
sequenceDiagram
    actor User
    participant CLI as main.py CLI
    participant QA as LectureQA (qa.py)
    participant Index as TfidfIndex (index.py)
    User->>CLI: ask "question"
    CLI->>QA: ask(question)
    QA->>Index: search(query, k)
    Index-->>QA: [(score, Chunk), ...]
    alt top score below min_score (0.08)
        QA-->>CLI: Answer(confident=False, citations=[])
        CLI-->>User: refusal instead of a guess
    else at least one chunk above threshold
        QA->>QA: rank sentences, drop duplicates, keep at most 3
        QA-->>CLI: Answer(text, citations, confident=True)
        CLI-->>User: extractive answer + citations<br/>(source file, heading, chunk id, score)
    end
```

## Invariants the diagrams encode

| Invariant | Where it is enforced | Why it matters |
|---|---|---|
| Chunks never merge across a heading boundary | `chunking.py` | The heading in every citation points at the right section |
| Answers are extracted sentences, never generated | `qa.py` | The assistant cannot invent facts outside the lectures |
| Below `min_score` the result is `confident=False` with no citations | `qa.py` threshold filter | A refusal is visibly different from a grounded answer |
| Persistence stores chunks only (`version: 1`); TF-IDF is rebuilt on load | `index.py` | The saved index stays small, readable, and diffable |
| Core is Python 3.10+ standard library only | whole `lecture_qa/` package | LangChain stays an optional adapter, never a requirement |

## Reading guide

- Start with the pipeline overview for the shape of the system.
- Use the ask sequence to trace one question, including the refusal branch.
- For design rationale, limits, and test coverage, see
  [ARCHITECTURE.md](ARCHITECTURE.md); for measuring retrieval quality, see
  [EVALUATION.md](EVALUATION.md).
