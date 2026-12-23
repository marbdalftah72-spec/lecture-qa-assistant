# Evaluation

How to measure whether Lecture Q&A Assistant actually works — instead of
eyeballing a few answers. The system is extractive by construction, so
evaluation focuses on three questions: does it retrieve the right chunk,
does it cite it, and does it refuse when the lecture has no answer?

## What to measure

| Metric | Question it answers | How to compute it |
|---|---|---|
| Recall@k | Is the gold chunk in the top-k retrieved chunks? | Fraction of questions whose expected chunk id appears in the top k |
| MRR | How high does the gold chunk rank? | Mean of 1 / rank of the first relevant chunk |
| Citation coverage | Does every answer sentence carry a source? | Cited sentences / total answer sentences |
| Abstention accuracy | Does it refuse out-of-scope questions and answer in-scope ones? | Correct answer/refuse decisions / all labelled questions |
| Latency | Is it fast enough interactively? | Median and p95 wall-clock time per `ask()` call |

## Build a labelled set

Write questions against your own lectures first, then label each one with
the chunk that should answer it — or mark it out of scope. One JSON object
per line:

```json
{"question": "What does the learning rate control?", "expected_chunk": "sample_lecture.txt#2", "in_scope": true}
{"question": "How does regularization help with overfitting?", "expected_chunk": "sample_lecture.txt#3", "in_scope": true}
{"question": "What is the capital of France?", "expected_chunk": null, "in_scope": false}
```

Include deliberate out-of-scope questions. A lecture assistant that never
refuses is not grounded; it is guessing with citations attached.

## Run it

```python
import json, time
from lecture_qa import LectureQA

qa = LectureQA()
qa.ingest_file("data/sample_lecture.txt")

rows = [json.loads(line) for line in open("eval/questions.jsonl", encoding="utf-8")]
correct_decisions = 0
latencies = []

for row in rows:
    start = time.perf_counter()
    answer = qa.ask(row["question"])
    latencies.append(time.perf_counter() - start)
    if answer.confident == row["in_scope"]:
        correct_decisions += 1
    cited = {c.chunk_id for c in answer.citations}
    hit = row["expected_chunk"] in cited if row["in_scope"] else not answer.confident
    print(row["question"], "->", "hit" if hit else "miss", sorted(cited))

print(f"Abstention accuracy: {correct_decisions}/{len(rows)}")
print(f"Median latency: {sorted(latencies)[len(latencies)//2]*1000:.1f} ms")
```

## Quality gate

Treat the labelled set as a regression gate, not a one-off report:

1. Run it before and after any change to chunking, tokenization, TF-IDF
   weighting, or the `min_score` threshold.
2. A change that raises recall but breaks abstention is a regression —
   refusing out-of-scope questions is a core feature, not a side effect.
3. Tune `min_score` on the labelled set (see `examples/custom_threshold.py`),
   never by feel: sweep a few values and keep the one with the best
   abstention accuracy at acceptable recall.
4. Grow the set whenever a real question fails. Every miss becomes a new
   labelled row, so the same failure cannot silently return.

## Honest limits

- TF-IDF matches words, not meaning: a question phrased with synonyms the
  lecture never uses can miss. That is the trade-off for zero dependencies
  and full offline operation; the optional LangChain bridge is the path to
  embedding-based retrieval when that trade-off stops being acceptable.
- Metrics above measure retrieval and refusal behaviour on *your* labelled
  set. They do not transfer automatically to a different course or language.
- Extractive answers cannot invent facts, but they can still be incomplete
  if the relevant sentences rank below the cut. Citation scores in every
  answer make that visible instead of hiding it.

Built by **Ammar** — AI/ML and NLP software, Egypt.
[GitHub](https://github.com/marbdalftah72-spec)
