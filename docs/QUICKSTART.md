# Quick start

Lecture Q&A Assistant answers questions **only** from lecture text you give
it, with a citation for every sentence, and refuses questions the material
does not cover. The core is Python 3.10+ standard library only: no install
step, no API key, fully offline.

## 60 seconds

```bash
git clone https://github.com/marbdalftah72-spec/lecture-qa-assistant.git
cd lecture-qa-assistant

# Built-in demo: two answered questions, one refused on purpose
python3 main.py demo

# Ask about the bundled sample lecture
python3 main.py ask "What does the learning rate control?" --file data/sample_lecture.txt

# Run the test suite
python3 -m unittest discover -s tests -v
```

## Your own lectures

Lecture files are plain text or Markdown. Mark sections with `#` headings —
headings are preserved and shown in citations.

```bash
# One or more files at once (repeat --file)
python3 main.py ask "What is dropout?" --file week1.md --file week2.md

# Build a reusable JSON index once, then query it without the source files
python3 main.py ingest lectures/week1.md lectures/week2.md --index course.json
python3 main.py ask "How is the test set used?" --index course.json

# Interactive session over lecture files
python3 main.py chat --file lectures/week1.md --file lectures/week2.md
```

## CLI reference

| Command | What it does |
|---|---|
| `python3 main.py demo [--file F ...]` | Runs three fixed questions (the third is out of scope and refused) |
| `python3 main.py ask "question" [--file F ...] [--index index.json]` | Answers one question; defaults to `data/sample_lecture.txt` |
| `python3 main.py ingest F [F ...] [--index index.json]` | Chunks and indexes files, saves the index as JSON |
| `python3 main.py chat [--file F ...]` | Interactive question loop; `quit`, `exit`, or an empty line ends it |

## Reading an answer

```text
The learning rate controls the size of each step ... [1]

Sources:
  [1] sample_lecture.txt — Gradient Descent (sample_lecture.txt#2, score 0.54)
```

- `[n]` markers map to the numbered sources.
- Each source shows the file, the lecture heading, the chunk id, and the
  TF-IDF cosine similarity score.
- A refusal (`I could not find this in the lecture material...`) means no
  chunk passed the confidence threshold (`min_score=0.08` by default). It is
  a feature: the assistant never answers from general knowledge.

## Tuning in one line

```python
from lecture_qa import LectureQA

qa = LectureQA(min_score=0.20)   # stricter: more refusals, tighter grounding
qa.ingest_file("week1.md", max_chars=300, overlap=60)  # smaller, more precise chunks
```

See [`examples/custom_threshold.py`](../examples/custom_threshold.py) for the
effect of each knob, and [API.md](API.md) for the full Python interface.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Every question is refused | Question wording shares few terms with the lecture, or `min_score` is too high | Rephrase using the lecture's own terms, or lower `min_score` |
| Answer cites the wrong section | Chunks are large and mix topics | Ingest with smaller `max_chars`, and use `#` headings per topic |
| `FileNotFoundError` on `--index` | Index was never built, or path is wrong | Run `ingest` first; `ask` falls back to `--file` sources if the index file is missing |
| Arabic lecture text | Supported: tokenization is Unicode-aware | See [`examples/arabic_lecture.py`](../examples/arabic_lecture.py) |
