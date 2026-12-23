#!/usr/bin/env python3
"""Batch-ingest a folder of lecture files exported from Google Drive.

Download or export a Drive folder of lecture notes to a local directory
(plain-text ``.txt`` or Markdown ``.md`` files), then point this example at
that directory. Every supported file is ingested into one ``LectureQA``
index in sorted order, so citations keep the original file name as their
source label. Unsupported or empty files are reported and skipped, never
silently swallowed.

This example makes no Google Drive API calls and needs no credentials or
network access: it works on the local folder you exported, which keeps the
core dependency-free and fully offline, like the rest of the project.

Run from the repository root:
    python3 examples/drive_batch_ingest.py path/to/exported_lectures
    python3 examples/drive_batch_ingest.py path/to/exported_lectures \
        "How does a random forest reduce variance?"
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lecture_qa import LectureQA

SUPPORTED_SUFFIXES = (".md", ".txt")


def iter_lecture_files(folder):
    """Yield supported lecture files under *folder* in sorted order."""
    for root, dirs, files in os.walk(folder):
        dirs.sort()
        for name in sorted(files):
            if name.lower().endswith(SUPPORTED_SUFFIXES):
                yield os.path.join(root, name)


def ingest_folder(qa, folder):
    """Ingest every supported file in *folder* into *qa*.

    Returns ``(ingested, skipped)``: lists of ``(path, chunk_count)`` and
    ``(path, reason)`` so the caller can report exactly what happened to
    each file in the batch.
    """
    ingested, skipped = [], []
    for path in iter_lecture_files(folder):
        with open(path, encoding="utf-8", errors="replace") as handle:
            text = handle.read()
        if not text.strip():
            skipped.append((path, "empty file"))
            continue
        chunks = qa.ingest_text(text, source=os.path.basename(path))
        ingested.append((path, chunks))
    return ingested, skipped


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    folder = argv[1]
    if not os.path.isdir(folder):
        print(f"Not a directory: {folder}")
        return 2

    qa = LectureQA()
    ingested, skipped = ingest_folder(qa, folder)
    for path, chunks in ingested:
        print(f"Indexed {chunks} chunk(s) from {os.path.basename(path)}")
    for path, reason in skipped:
        print(f"Skipped {os.path.basename(path)}: {reason}")
    print(f"Batch done: {len(ingested)} file(s) indexed, "
          f"{len(skipped)} skipped.")

    if len(argv) > 2:
        question = " ".join(argv[2:])
        answer = qa.ask(question)
        print(f"\nQ: {question}")
        print(answer.render())
        print(f"(confident={answer.confident}, "
              f"sources={[c.source for c in answer.citations]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
