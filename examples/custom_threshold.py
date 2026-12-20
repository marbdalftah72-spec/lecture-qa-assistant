#!/usr/bin/env python3
"""Tuning: confidence threshold and chunking parameters.

A higher min_score = stricter grounding (more refusals).
Smaller chunks = more precise citations; larger overlap = more context.

Run from the repository root:
    python3 examples/custom_threshold.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lecture_qa import LectureQA

LECTURE = os.path.join(
    os.path.dirname(__file__), "..", "data", "sample_lecture.txt"
)
QUESTION = "How are hyperparameters tuned?"


def main():
    for min_score in (0.02, 0.08, 0.30):
        qa = LectureQA(min_score=min_score)
        qa.ingest_file(LECTURE)
        answer = qa.ask(QUESTION)
        top = answer.citations[0].score if answer.citations else None
        print(f"min_score={min_score:<5} confident={answer.confident} "
              f"top_score={top}")

    print()
    qa = LectureQA()
    n = qa.ingest_file(LECTURE, max_chars=300, overlap=60)
    print(f"With max_chars=300, overlap=60 the lecture becomes {n} chunks "
          f"(default chunking gives fewer, larger chunks).")
    print(qa.ask(QUESTION).render())


if __name__ == "__main__":
    main()
