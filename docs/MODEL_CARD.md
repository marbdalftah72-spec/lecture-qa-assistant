# Model Card — Lecture QA Assistant (retrieval system)

> Honest scope note: this project ships **no trained model weights**.
> There is no training run, no checkpoint, and no learned parameters to
> download. The "model" documented here is a deterministic, extractive
> retrieval system, so this card describes its behaviour, inputs,
> outputs, and failure modes the way a model card would — without
> inventing benchmark numbers that were never measured.

## System summary

| Field | Value |
|---|---|
| Task | Extractive question answering over user-supplied lecture material |
| Approach | Heading-aware chunking, TF-IDF vectorisation, cosine-similarity search, extractive answer assembly |
| Arabic support | Arabic lecture example and tests; a separate Arabic BM25 retrieval module lives in `arabic-lecture-bm25-retrieval/` |
| Runtime | Python 3.10+, standard library only for the core; fully offline, no API key |
| Optional bridge | LangChain `Document` integration (optional; not required by the core path) |
| Interface | Python API (`LectureQA.ingest_file` / `ask`) and CLI (`demo` / `ask` / `ingest` / `chat`) |
| Licence | MIT (see `LICENSE`) |

## Intended use

- Answering questions whose answers are **present in the ingested
  lecture text**, with citations (source file, heading, chunk id, and
  retrieval score) attached to every confident answer.
- Study and revision over your own course material, including Arabic
  lectures, without sending that material to an external service.

## Out of scope

- General-knowledge questions: if nothing in the indexed lectures
  passes the `min_score` confidence threshold, the system **refuses**
  instead of guessing. A refusal is correct behaviour, not a bug.
- Generative summarisation or paraphrasing: answers are extracted
  sentences from retrieved chunks, not newly written text.
- Material you do not have the right to use: never ingest or commit
  private or copyrighted lecture files you cannot share.

## Inputs and outputs

- **Input:** lecture files ingested with `ingest_file`, then a natural
  language question passed to `ask`.
- **Output:** an answer object exposing `confident` (whether the
  retrieval passed `min_score`) and `citations` (chunk ids and scores).
  When `confident` is false, treat the result as "not in the lectures",
  not as a low-quality answer.

## How it works

1. Lectures are split into heading-aware chunks so citations can point
   at a section, not just a file.
2. Chunks are TF-IDF vectorised; the question is scored against them
   with cosine similarity.
3. The best chunks above `min_score` contribute extracted sentences to
   the answer, each carrying its citation.
4. Below `min_score`, the system abstains.

## Evaluation

No accuracy, latency, or benchmark figure is claimed on this card,
because none has been measured on a labelled set for publication.
[`EVALUATION.md`](EVALUATION.md) defines how to measure Recall@k, MRR,
citation coverage, abstention accuracy, and latency on your own
labelled questions, and how to use that set as a regression gate before
changing chunking, tokenisation, TF-IDF weighting, or `min_score`.
Report numbers only with the labelled set and method that produced
them.

## Limitations and failure modes

- **Lexical matching:** TF-IDF rewards shared wording. A question
  phrased with synonyms absent from the lecture may retrieve weakly
  and be refused even when the lecture covers the topic.
- **Chunk boundaries:** an answer split across two chunks may be
  cited incompletely; heading-aware chunking reduces but does not
  eliminate this.
- **Threshold sensitivity:** raising `min_score` increases refusals
  (safer, less coverage); lowering it risks answering from a weakly
  related chunk. Tune it only against a labelled set.
- **No reasoning:** the system cannot combine facts across lectures,
  do arithmetic, or infer anything not stated in the text.
- **Language coverage:** Arabic handling is covered by the Arabic
  example/tests and the BM25 module; other languages are untested and
  should not be assumed to work.

## Data and privacy

The core runs fully offline on material you supply; nothing is sent to
an external API. Keep private course material out of version control —
use small synthetic excerpts you wrote yourself for tests and demos.

## Maintenance

Behaviour changes to ranking, refusal, or citations should update this
card and [`EVALUATION.md`](EVALUATION.md) together, with labelled-set
results (including regressions) recorded in the pull request.
