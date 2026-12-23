#!/usr/bin/env python3
"""Multiple lectures in one index: citations keep their source labels.

Two short lecture notes are ingested under different source names. A question
that spans both returns sentences from each, and every citation says which
file and heading it came from.

Run from the repository root:
    python3 examples/multi_lecture.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lecture_qa import LectureQA

TREES = """# Decision Trees

A decision tree splits the data using feature thresholds chosen to reduce
impurity. Limiting the maximum depth of a tree reduces overfitting, because
a shallow tree cannot memorize individual training examples.
"""

FORESTS = """# Random Forests

A random forest averages many decision trees, each trained on a bootstrap
sample of the data with a random subset of features at every split.
Averaging many decorrelated trees reduces variance without increasing bias
very much.
"""


def main():
    qa = LectureQA()
    n_trees = qa.ingest_text(TREES, source="week3_trees.md")
    n_forests = qa.ingest_text(FORESTS, source="week4_forests.md")
    print(f"Indexed {n_trees} chunk(s) from week3_trees.md and "
          f"{n_forests} chunk(s) from week4_forests.md.\n")

    for question in [
        "How does a random forest reduce variance?",
        "How does limiting depth affect overfitting in a decision tree?",
        "What is the boiling point of water?",  # not in either lecture
    ]:
        answer = qa.ask(question)
        print(f"Q: {question}")
        print(answer.render())
        print(f"(confident={answer.confident}, "
              f"sources={[c.source for c in answer.citations]})\n")


if __name__ == "__main__":
    main()
