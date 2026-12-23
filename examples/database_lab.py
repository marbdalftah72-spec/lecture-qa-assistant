#!/usr/bin/env python3
"""Database lab: persist lectures, questions, and citations in SQLite.

The core engine keeps its TF-IDF index in memory (or as JSON, see
``examples/persistent_index.py``). This lab shows the relational view of the
same data with the Python standard library ``sqlite3`` module — no extra
dependency, fully offline:

* ``chunks``    — one row per indexed chunk (id, source, heading, text)
* ``questions`` — one row per asked question, including honest refusals
* ``citations`` — many-to-many link from a question to the chunks it cited,
  with the cosine score recorded at answer time

Run from the repository root:
    python3 examples/database_lab.py

See ``docs/DATABASE_LAB.md`` for the schema rationale and query walkthrough.
"""
import os
import sqlite3
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lecture_qa import LectureQA

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE chunks (
    chunk_id   TEXT PRIMARY KEY,
    source     TEXT NOT NULL,
    heading    TEXT NOT NULL,
    text       TEXT NOT NULL,
    start_char INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE questions (
    question_id INTEGER PRIMARY KEY,
    question    TEXT NOT NULL,
    answer_text TEXT NOT NULL,
    confident   INTEGER NOT NULL CHECK (confident IN (0, 1))
);
CREATE TABLE citations (
    question_id INTEGER NOT NULL REFERENCES questions(question_id),
    chunk_id    TEXT NOT NULL REFERENCES chunks(chunk_id),
    score       REAL NOT NULL,
    excerpt     TEXT NOT NULL,
    PRIMARY KEY (question_id, chunk_id)
);
CREATE INDEX idx_chunks_heading ON chunks(heading);
CREATE INDEX idx_citations_chunk ON citations(chunk_id);
"""


def build_database(qa, questions, db_path):
    """Store the index chunks and every answer (refusals included)."""
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA)
    conn.executemany(
        "INSERT INTO chunks VALUES (?, ?, ?, ?, ?)",
        [(c.id, c.source, c.heading, c.text, c.start_char)
         for c in qa.index.chunks],
    )
    for question in questions:
        answer = qa.ask(question)
        cur = conn.execute(
            "INSERT INTO questions (question, answer_text, confident)"
            " VALUES (?, ?, ?)",
            (answer.question, answer.text, int(answer.confident)),
        )
        conn.executemany(
            "INSERT INTO citations VALUES (?, ?, ?, ?)",
            [(cur.lastrowid, cit.chunk_id, cit.score, cit.excerpt)
             for cit in answer.citations],
        )
    conn.commit()
    return conn


def report(conn):
    print("Chunks per heading:")
    for heading, n in conn.execute(
        "SELECT heading, COUNT(*) AS n FROM chunks"
        " GROUP BY heading ORDER BY n DESC, heading"
    ):
        print(f"  {heading}: {n}")

    total, refused = conn.execute(
        "SELECT COUNT(*), SUM(confident = 0) FROM questions"
    ).fetchone()
    print(f"\nQuestions: {total} asked, {refused} refused (out of scope)")

    print("\nMost-cited chunks (question -> chunk join):")
    for chunk_id, heading, times, best in conn.execute(
        "SELECT c.chunk_id, c.heading, COUNT(*) AS times, MAX(ci.score) AS best"
        " FROM citations ci JOIN chunks c ON c.chunk_id = ci.chunk_id"
        " GROUP BY c.chunk_id ORDER BY times DESC, best DESC"
    ):
        print(f"  {chunk_id} [{heading}] cited {times}x, best score {best}")

    # A refusal must never carry citations; the schema plus this check
    # make that invariant auditable in SQL.
    orphans = conn.execute(
        "SELECT COUNT(*) FROM citations ci"
        " JOIN questions q ON q.question_id = ci.question_id"
        " WHERE q.confident = 0"
    ).fetchone()[0]
    print(f"\nRefusals carrying citations (must be 0): {orphans}")
    print("Foreign-key violations:",
          conn.execute("PRAGMA foreign_key_check").fetchall() or "none")


def main():
    qa = LectureQA()
    lecture = os.path.join(
        os.path.dirname(__file__), "..", "data", "sample_lecture.txt"
    )
    print(f"Indexed {qa.ingest_file(lecture)} chunks.\n")
    questions = [
        "How does regularization help with overfitting?",
        "How does dropout reduce overfitting?",
        "Who won the football match yesterday?",  # refusal, still logged
    ]
    with tempfile.TemporaryDirectory() as tmp:
        conn = build_database(qa, questions, os.path.join(tmp, "lab.db"))
        report(conn)
        conn.close()


if __name__ == "__main__":
    main()
