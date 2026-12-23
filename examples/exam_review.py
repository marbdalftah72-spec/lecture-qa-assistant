#!/usr/bin/env python3
"""Exam review: ask a batch of questions and report lecture coverage.

Answered questions keep their citations. Refused questions are listed
separately, which makes gaps in the lecture material visible instead of
hiding them behind a guessed answer.

Run from the repository root:
    python3 examples/exam_review.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lecture_qa import LectureQA

QUESTIONS = [
    "What does the learning rate control?",
    "How does dropout reduce overfitting?",
    "What is the test set used for?",
    "What is the capital of France?",
]


def review_questions(qa, questions):
    """Return (answered, refused) lists of (question, Answer) pairs."""
    answered, refused = [], []
    for question in questions:
        answer = qa.ask(question)
        (answered if answer.confident else refused).append((question, answer))
    return answered, refused


def main():
    qa = LectureQA()
    qa.ingest_file(
        os.path.join(os.path.dirname(__file__), "..", "data", "sample_lecture.txt")
    )
    answered, refused = review_questions(qa, QUESTIONS)
    print(f"Answered from the lectures: {len(answered)}/{len(QUESTIONS)}")
    for question, answer in answered:
        print(f"\nQ: {question}\n{answer.render()}")
    print(f"\nNot covered by the lectures: {len(refused)}")
    for question, _answer in refused:
        print(f"  - {question}")


if __name__ == "__main__":
    main()
