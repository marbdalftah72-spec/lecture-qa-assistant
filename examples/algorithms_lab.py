"""Algorithms lab: hands-on experiments with the retrieval pipeline.

Run from the repository root:

    python examples/algorithms_lab.py

Each experiment changes ONE knob of the real pipeline (chunk size,
overlap, ``min_score``, ``k``) on a small synthetic lecture written for
this lab, and prints what the actual ``lecture_qa`` code returns.
Nothing here is a benchmark: scores are shown so you can see how the
TF-IDF cosine ranking behaves, not to claim accuracy. For measuring
quality on your own labelled questions see ``docs/EVALUATION.md``;
for the formulas and complexity notes see ``docs/ALGORITHMS_LAB.md``.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lecture_qa import LectureQA, TfidfIndex, chunk_text  # noqa: E402

LECTURE = """# Sorting

Bubble sort repeatedly swaps adjacent elements that are out of order.
Its worst case running time is quadratic in the number of elements.

# Searching

Binary search halves a sorted array at every step, so it needs a
logarithmic number of comparisons. Binary search only works when the
array is already sorted.

# Graphs

Breadth first search explores a graph level by level using a queue.
Depth first search follows one path as far as possible using a stack.
"""

QUESTIONS = [
    "How does binary search work?",
    "Which search uses a queue?",
    "What is the capital of France?",  # not in the lecture: expect refusal
]


def experiment_chunking() -> None:
    print("== 1. Chunking: max_chars and overlap ==")
    for max_chars, overlap in [(700, 120), (120, 0), (120, 40)]:
        chunks = chunk_text(LECTURE, source="lab.txt",
                            max_chars=max_chars, overlap=overlap)
        print(f"max_chars={max_chars} overlap={overlap}: "
              f"{len(chunks)} chunks, headings="
              f"{[c.heading for c in chunks]}")
    print()


def experiment_ranking() -> None:
    print("== 2. TF-IDF cosine ranking (raw index scores) ==")
    index = TfidfIndex(chunk_text(LECTURE, source="lab.txt"))
    for question in QUESTIONS:
        hits = index.search(question, k=3)
        shown = ", ".join(f"{c.heading}={score:.3f}" for score, c in hits)
        print(f"{question!r} -> {shown or 'no positive-score chunk'}")
    print()


def experiment_threshold() -> None:
    print("== 3. min_score: when does the assistant refuse? ==")
    for min_score in (0.0, 0.08, 0.5):
        qa = LectureQA(min_score=min_score)
        qa.ingest_text(LECTURE, source="lab.txt")
        for question in QUESTIONS:
            answer = qa.ask(question)
            print(f"min_score={min_score} {question!r} "
                  f"confident={answer.confident} "
                  f"citations={len(answer.citations)}")
    print()


def experiment_k() -> None:
    print("== 4. k: how many chunks may support one answer? ==")
    qa = LectureQA()
    qa.ingest_text(LECTURE, source="lab.txt")
    for k in (1, 3):
        answer = qa.ask("How does search work in sorted arrays and graphs?",
                        k=k)
        print(f"k={k} citations="
              f"{[c.heading for c in answer.citations]}")
    print()
    print("Try it yourself: edit LECTURE above, or point LectureQA at")
    print("your own lecture file with ingest_file(), then re-run.")


if __name__ == "__main__":
    experiment_chunking()
    experiment_ranking()
    experiment_threshold()
    experiment_k()
