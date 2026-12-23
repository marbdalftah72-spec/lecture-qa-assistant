#!/usr/bin/env python3
"""Corpus data analysis for lecture material (standard library only).

Before trusting retrieval answers, look at the data being indexed:
how many chunks each lecture produced, how long they are, how wide the
vocabulary is, and which terms are most/least discriminative under the
same TF-IDF statistics the search index uses.

Run from the repository root:
    python3 analysis/corpus_report.py [lecture.txt ...] [--csv out.csv]

With no lecture arguments it analyses data/sample_lecture.txt.
Every number printed is computed from the files given; nothing is
hard-coded, so the report stays honest for any lecture set.
"""
import argparse
import csv
import os
import statistics
import sys
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lecture_qa import TfidfIndex, chunk_text
from lecture_qa.index import tokenize


def analyse(paths):
    chunks = []
    per_source = {}
    for path in paths:
        with open(path, encoding="utf-8") as f:
            text = f.read()
        source = os.path.basename(path)
        made = chunk_text(text, source=source)
        chunks.extend(made)
        per_source[source] = {
            "chars": len(text),
            "chunks": len(made),
            "headings": sorted({c.heading for c in made}),
        }
    index = TfidfIndex(chunks)
    lengths = [len(c.text) for c in chunks]
    tokens = [t for c in chunks for t in tokenize(c.heading + " " + c.text)]
    vocab = Counter(tokens)
    hapax = sum(1 for n in vocab.values() if n == 1)
    # Most discriminative = highest IDF among terms seen in >1 chunk;
    # most widespread = highest document frequency.
    repeated = {t: index.idf[t] for t, d in index.df.items() if d > 1}
    return {
        "sources": per_source,
        "chunks": len(chunks),
        "chunk_chars_min": min(lengths) if lengths else 0,
        "chunk_chars_median": statistics.median(lengths) if lengths else 0,
        "chunk_chars_max": max(lengths) if lengths else 0,
        "tokens": len(tokens),
        "vocabulary": len(vocab),
        "type_token_ratio": round(len(vocab) / len(tokens), 4) if tokens else 0.0,
        "hapax_terms": hapax,
        "most_widespread": index.df.most_common(10),
        "most_discriminative": sorted(repeated.items(), key=lambda kv: -kv[1])[:10],
        "rows": [
            {"chunk_id": c.id, "source": c.source, "heading": c.heading,
             "chars": len(c.text), "tokens": len(tokenize(c.text))}
            for c in chunks
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("lectures", nargs="*", help="UTF-8 .txt/.md lecture files")
    parser.add_argument("--csv", metavar="PATH", help="also write per-chunk rows to CSV")
    args = parser.parse_args()
    paths = args.lectures or [
        os.path.join(os.path.dirname(__file__), "..", "data", "sample_lecture.txt")]
    report = analyse(paths)
    for source, info in report["sources"].items():
        print(f"{source}: {info['chars']} chars -> {info['chunks']} chunks, "
              f"{len(info['headings'])} headings {info['headings']}")
    print(f"Chunks: {report['chunks']} "
          f"(chars min/median/max = {report['chunk_chars_min']}/"
          f"{report['chunk_chars_median']}/{report['chunk_chars_max']})")
    print(f"Tokens: {report['tokens']}  Vocabulary: {report['vocabulary']}  "
          f"Type-token ratio: {report['type_token_ratio']}  "
          f"Hapax terms (seen once): {report['hapax_terms']}")
    print("Most widespread terms (term, chunks containing it):")
    print("  " + ", ".join(f"{t}={d}" for t, d in report["most_widespread"]))
    print("Most discriminative repeated terms (term, IDF):")
    print("  " + ", ".join(f"{t}={v:.2f}" for t, v in report["most_discriminative"]))
    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f, fieldnames=["chunk_id", "source", "heading", "chars", "tokens"])
            writer.writeheader()
            writer.writerows(report["rows"])
        print(f"Wrote {len(report['rows'])} per-chunk rows to {args.csv}")


if __name__ == "__main__":
    main()
