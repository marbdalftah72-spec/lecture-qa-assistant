#!/usr/bin/env python3
"""Persistent index: build once, save to JSON, reload and query.

Run from the repository root:
    python3 examples/persistent_index.py
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lecture_qa import LectureQA
from lecture_qa.index import TfidfIndex


def main():
    lecture = os.path.join(
        os.path.dirname(__file__), "..", "data", "sample_lecture.txt"
    )

    # Build and save
    qa = LectureQA()
    qa.ingest_file(lecture)
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "course_index.json")
        qa.index.save(path)
        print(f"Saved {len(qa.index.chunks)} chunks -> {path} "
              f"({os.path.getsize(path)} bytes)")

        # Reload in a fresh LectureQA, as a later process would
        restored = LectureQA(index=TfidfIndex.load(path))
        answer = restored.ask("How does dropout reduce overfitting?")
        print("\nQ: How does dropout reduce overfitting?")
        print(answer.render())


if __name__ == "__main__":
    main()
