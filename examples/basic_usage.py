#!/usr/bin/env python3
"""Basic usage: ingest a lecture, ask questions, inspect citations.

Run from the repository root:
    python3 examples/basic_usage.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lecture_qa import LectureQA


def main():
    qa = LectureQA()
    n = qa.ingest_file(
        os.path.join(os.path.dirname(__file__), "..", "data", "sample_lecture.txt")
    )
    print(f"Indexed {n} chunks.\n")

    for question in [
        "What does the learning rate control?",
        "What is the difference between validation and test sets?",
        "Who won the football match yesterday?",  # out of scope -> refusal
    ]:
        answer = qa.ask(question)
        print(f"Q: {question}")
        print(answer.render())
        print(f"(confident={answer.confident}, citations={len(answer.citations)})\n")


if __name__ == "__main__":
    main()
