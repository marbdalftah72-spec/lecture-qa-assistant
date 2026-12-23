# CogitoLearn integration — grounded lecture answers for a talking learning assistant

<p align="center">
  <img alt="Python" src="https://cdn.simpleicons.org/python" width="40" height="40">
  <img alt="JavaScript" src="https://cdn.simpleicons.org/javascript" width="40" height="40">
  <img alt="HTML5" src="https://cdn.simpleicons.org/html5" width="40" height="40">
</p>

CogitoLearn is a talking learning-assistant concept: a learner asks a question
by voice or text, and an on-screen character answers in voice and text. This
repository supplies the part that keeps such an assistant honest — a grounded
retrieval layer over the actual lecture material, so spoken answers come from
the course text with citations instead of being improvised.

This page documents how the two pieces fit together. It describes an
integration pattern, not a merged codebase: `lecture-qa-assistant` stays a
standalone, standard-library-only Python package, and a CogitoLearn front end
(HTML/CSS/JavaScript) consumes its answers.

## Why grounding matters for a spoken assistant

A text chatbot that invents an answer is bad; a talking character that speaks
an invented answer with confidence is worse, because voice carries authority.
The contract in this repository is built for exactly that risk:

| Risk in a talking assistant | Guard in this repository |
|---|---|
| Answering beyond the lecture | `LectureQA.ask()` returns a refusal (`confident=False`, no citations) when no chunk reaches `min_score` (default `0.08`) |
| Learner cannot check the source | Every confident answer carries `[n]` markers and `Citation` records with `source`, `heading`, `chunk_id`, `score`, and `excerpt` |
| Mixed Arabic / English lectures | Tokenization keeps Unicode word tokens, so Arabic lecture text is indexed and answered with citations (see `examples/arabic_lecture.py`) |
| Hidden state the teacher cannot inspect | The index saves to plain JSON (`TfidfIndex.save()`), so exactly what was indexed can be opened and read |

## Integration flow

```text
Lecture files (text / Markdown, Arabic or English)
        |
        v
LectureQA.ingest_file()  ->  heading-aware chunks (700 chars, 120 overlap)
        |
        v
TfidfIndex  (1 + log(tf), smoothed IDF, cosine ranking, saved as JSON)
        |
        v
Learner question (voice transcript or typed text)
        |
        v
LectureQA.ask(question, k=3)
        |
        +-- confident=True   -> speak answer.text, show citations on screen
        |
        +-- confident=False  -> speak the refusal, invite a question
                                covered by the lecture material
```

The character layer only ever speaks `answer.text`. It never composes its own
course content, which keeps one source of truth: the lecture files the teacher
provided.

## Minimal bridge example

The Python side is the documented API from [`API.md`](API.md); the front end
receives a small JSON-shaped payload it can render and speak:

```python
import json
from lecture_qa import LectureQA

qa = LectureQA(min_score=0.08)
qa.ingest_file("week1_lecture.md")
qa.ingest_file("week2_lecture.md")

def answer_for_avatar(question: str) -> str:
    """Return the payload a CogitoLearn front end speaks and displays."""
    answer = qa.ask(question, k=3)
    payload = {
        "question": answer.question,
        "speak": answer.text,          # the only text the character says
        "confident": answer.confident, # False -> refusal wording, no sources
        "citations": [
            {
                "source": c.source,
                "heading": c.heading,
                "chunk_id": c.chunk_id,
                "score": c.score,
                "excerpt": c.excerpt,
            }
            for c in answer.citations
        ],
    }
    return json.dumps(payload, ensure_ascii=False)
```

Front-end responsibilities stay deliberately thin:

- Send the learner's question (typed, or transcribed from voice) unchanged.
- Speak `speak` and display the same text, so voice and screen never diverge.
- When `confident` is true, list the citations under the answer; when it is
  false, show no sources and offer example questions from the lecture.
- Keep follow-up questions as new `ask()` calls against the same index, so
  every turn is grounded independently.

## Honest limits

- Retrieval is extractive TF-IDF, not a trained model: answers are assembled
  from lecture sentences. Paraphrased questions that share no vocabulary with
  the lecture can be refused even when the material covers the topic.
- There is no speech recognition or synthesis in this repository; voice input
  and output belong to the CogitoLearn front end.
- No accuracy or latency figure is claimed here. Measure on your own lecture
  set with the protocol in [`EVALUATION.md`](EVALUATION.md) and the checks in
  [`TESTING.md`](TESTING.md) before quoting any number.
- The saved index is in-memory/JSON scale, suited to a course's lecture set,
  not a large document corpus.

## Related pages

- [`API.md`](API.md) — `LectureQA`, `Answer`, `Citation`, `TfidfIndex`
- [`ARCHITECTURE.md`](ARCHITECTURE.md) — pipeline design
- [`EVALUATION.md`](EVALUATION.md) — how answer quality is checked
- [`MODEL_CARD.md`](MODEL_CARD.md) — scope note: deterministic retrieval, no trained weights
