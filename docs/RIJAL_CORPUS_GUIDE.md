# Using Lecture QA Assistant over a Rijal (narrator-biography) corpus

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)

Rijal material — biographies of hadith narrators, their teachers and
students, and the evaluations recorded about them — is a demanding
retrieval corpus: thousands of short, similarly structured Arabic
entries, many shared names, and answers that are only trustworthy when
they point back to the exact entry they came from. This guide shows how
to index such a corpus with this project's extractive TF-IDF engine
without inventing anything the source does not say. It complements
[`docs/API.md`](API.md) (the API used below),
[`examples/arabic_lecture.py`](../examples/arabic_lecture.py) (Arabic
text end to end), and [`docs/EVALUATION.md`](EVALUATION.md) (how to
measure quality before claiming any number).

## 1. One heading per narrator

The chunker is heading-aware: `#` … `######` headings set the current
section, and every citation carries that heading. So give each narrator
entry its own heading with a stable identifier, and keep the entry body
under it:

```markdown
## 0001 — <full narrator name as written in the source>
<entry text: lineage, kunya, teachers, students, evaluations,
death year — copied from the source, not paraphrased from memory>

## 0002 — <next narrator>
<entry text>
```

Why this matters:

- **Provenance.** A citation then names the narrator entry itself
  (heading + chunk id + score), so a reader can open the source entry
  and check the sentence the answer was taken from.
- **Disambiguation.** Narrators frequently share a first name or a
  kunya. The numeric id in the heading keeps two same-named entries
  distinct in citations even when their body text overlaps.
- **No silent merging.** One entry per heading prevents sentences from
  two different narrators being packed into one chunk and quoted as if
  they described the same person. Keep `max_chars` modest (the default
  is 700) so a long entry splits within its own heading, never across
  narrators.

## 2. Ingest and ask

```python
from lecture_qa import LectureQA

qa = LectureQA(min_score=0.08)          # raise it for stricter grounding
qa.ingest_file("rijal_entries.md")      # citation source = file base name

answer = qa.ask("من روى عن <اسم الراوي>؟")   # "Who narrated from <name>?"
if answer.confident:
    print(answer.render())              # extractive text + Sources block
    for c in answer.citations:
        print(c.chunk_id, c.heading, c.score)
else:
    print("No entry in the indexed corpus supports an answer.")
```

Notes grounded in the current API:

- Answers are **extractive**: sentences are taken from retrieved
  chunks and marked `[1]`, `[2]`, … — the system does not generate a
  narrator evaluation of its own. If the corpus does not contain the
  information, the correct output is the refusal
  (`answer.confident is False`, no citations), not a guess.
- Tokenization keeps Unicode word tokens, so Arabic entry text is
  indexed as written; English stopword removal does not remove Arabic
  terms. Diacritics and spelling variants in the source stay distinct
  tokens, so keep the source spelling consistent when preparing the
  corpus file, and include the name forms a question is likely to use
  (full name, kunya, nisba) inside the entry heading/body.
- For a large corpus, persist the index once and reload it:
  `qa.index.save("rijal.json")`, then
  `LectureQA(index=TfidfIndex.load("rijal.json"))` — the saved JSON is
  plain and inspectable, so exactly what was indexed can be audited.

## 3. Corpus-preparation checklist

- [ ] Every entry has a unique, stable id in its heading; ids are never
      reused or renumbered between corpus versions, so old citations
      keep pointing at the same narrator.
- [ ] Entry text is copied from the source edition being indexed, with
      the edition named in the file (for example in a top-level `#`
      heading) — evaluations differ between works, and a citation is
      only meaningful against a named source.
- [ ] Teachers/students lists stay inside the narrator's own entry;
      cross-references use the target entry's id so a reader can follow
      them, instead of repeating another narrator's biography inline.
- [ ] Same-name narrators are separate entries with distinct ids; never
      merge them to "clean up" the corpus.
- [ ] Nothing is added that the source does not state — no inferred
      reliability grade, death year, or teacher/student link. If the
      source is silent, the entry stays silent and the assistant will
      refuse, which is the honest behaviour.

## 4. Evaluate before reporting numbers

Build a small labelled question set from entries you have checked by
hand — including same-name traps and questions the corpus cannot
answer — and measure retrieval recall, citation coverage, and
abstention accuracy as defined in
[`docs/EVALUATION.md`](EVALUATION.md). Report only numbers measured
that way, with the corpus version and `min_score` used. This guide
claims no accuracy figure for any Rijal corpus.
