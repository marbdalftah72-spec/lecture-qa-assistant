#!/usr/bin/env python3
"""Citation audit: verify every citation points at a real indexed chunk.

For each citation this checks that the chunk id exists in the index, that
the source and heading match that chunk, and that the quoted excerpt is
present in the chunk text.

Run from the repository root:
    python3 examples/citation_audit.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lecture_qa import LectureQA


def audit_answer(qa, answer):
    """Return a list of problems; an empty list means the audit passed."""
    chunks = {chunk.id: chunk for chunk in qa.index.chunks}
    problems = []
    for number, citation in enumerate(answer.citations, start=1):
        chunk = chunks.get(citation.chunk_id)
        if chunk is None:
            problems.append(f"[{number}] unknown chunk {citation.chunk_id}")
            continue
        if citation.source != chunk.source:
            problems.append(f"[{number}] source does not match {chunk.id}")
        if citation.heading != chunk.heading:
            problems.append(f"[{number}] heading does not match {chunk.id}")
        if citation.excerpt not in chunk.text:
            problems.append(f"[{number}] excerpt not found in {chunk.id}")
        if f"[{number}]" not in answer.text:
            problems.append(f"[{number}] marker missing from answer text")
    return problems


def main():
    qa = LectureQA()
    qa.ingest_file(
        os.path.join(os.path.dirname(__file__), "..", "data", "sample_lecture.txt")
    )
    answer = qa.ask("How does regularization help with overfitting?")
    print(answer.render())
    problems = audit_answer(qa, answer)
    print("\nCitation audit:", "PASS" if not problems else "FAIL")
    for problem in problems:
        print(f"  - {problem}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
