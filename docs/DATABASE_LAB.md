# Database lab — lectures, questions, and citations in SQLite

![SQLite](https://img.shields.io/badge/SQLite-Python%20stdlib%20sqlite3-003B57?logo=sqlite&logoColor=white)

The core engine is deliberately database-free: chunks live in memory, and
[`examples/persistent_index.py`](../examples/persistent_index.py) saves the
index as plain JSON. This lab adds the relational view of the same data —
useful for auditing which chunks get cited, how often the assistant refuses,
and whether every citation still points at a real chunk — using only the
Python standard library [`sqlite3`](https://docs.python.org/3/library/sqlite3.html)
module over [SQLite](https://www.sqlite.org/). No new dependency, no server,
fully offline.

Run it:

```bash
python3 examples/database_lab.py
```

## Schema

| Table | One row per | Key columns |
|---|---|---|
| `chunks` | indexed lecture chunk | `chunk_id` (PK, e.g. `sample_lecture.txt#2`), `source`, `heading`, `text`, `start_char` |
| `questions` | asked question, refusals included | `question_id` (PK), `question`, `answer_text`, `confident` (0/1, `CHECK`-constrained) |
| `citations` | citation on an answer | (`question_id`, `chunk_id`) composite PK, `score`, `excerpt` |

Design notes:

- **Citations are a junction table.** One question cites several chunks and
  one chunk is cited by many questions, so the score and excerpt — facts
  about the *pair*, not about either side alone — live on the link row.
- **Foreign keys are enforced** (`PRAGMA foreign_keys = ON`): a citation
  cannot reference a chunk or question that does not exist.
- **Refusals are data, not absence of data.** An out-of-scope question is
  stored with `confident = 0` and zero citation rows, which makes the
  refusal rate queryable instead of invisible.
- **Indexes** on `chunks(heading)` and `citations(chunk_id)` cover the two
  access paths the report uses: grouping by section and ranking cited
  chunks.
- All inserts use **parameterized queries** (`?` placeholders); lecture text
  and questions are never interpolated into SQL strings.

## Queries the lab runs

1. **Chunks per heading** — `GROUP BY heading` shows how the material is
   distributed across lecture sections.
2. **Refusal count** — `SUM(confident = 0)` over `questions`. A rising
   refusal rate usually means missing lecture material or a `min_score`
   threshold set too strictly (see `examples/custom_threshold.py`).
3. **Most-cited chunks** — a `citations JOIN chunks` grouped by chunk,
   ordered by citation count then best cosine score. Chunks never cited are
   candidates for better headings or removal from the corpus.
4. **Integrity audits** — refusals carrying citations must be `0`, and
   `PRAGMA foreign_key_check` must return no rows. These turn the project's
   grounding rules ("a refusal has no citations", "every citation points at
   a real chunk", as in `examples/citation_audit.py`) into SQL-checkable
   invariants.

## JSON index or SQLite?

| Need | Use |
|---|---|
| Reload the TF-IDF index in a later process | JSON (`index.save` / `TfidfIndex.load`) |
| Audit citations, refusals, and coverage over time | SQLite (this lab) |
| Rank chunks by similarity | The in-memory TF-IDF index — SQLite stores the audit trail, it does not replace retrieval |

The lab writes to a temporary database so it never leaves files behind;
point `build_database(...)` at a real path to keep a history across runs.
