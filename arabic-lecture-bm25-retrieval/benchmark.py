"""Declared synthetic benchmark: BM25 (this module) vs naive word-overlap
count (the style of the existing word-overlap reranker fallback).

12 lecture chunks, 12 questions, each question has exactly one gold chunk.
Reports Recall@1 and Recall@3 for both. Synthetic data — not real user data,
not a quality benchmark for the full system.
"""
from collections import Counter

from local_retrieval import LocalLectureIndex, tokenize

CHUNKS = [
    ("embeddings.txt", "Word embeddings represent words as dense vectors. "
     "Similar words end up close in the vector space. Word2Vec learns "
     "embeddings from surrounding context words."),
    ("attention.txt", "The attention mechanism lets a model focus on the "
     "most relevant words in a sentence. Self-attention computes weights "
     "between every pair of positions."),
    ("transformer.txt", "The Transformer architecture relies entirely on "
     "self-attention without recurrence or convolution. It uses positional "
     "encoding to inject word order information."),
    ("tokenization.txt", "Subword tokenization splits rare words into "
     "smaller pieces. Byte pair encoding merges frequent character pairs "
     "to build the vocabulary."),
    ("gradient.txt", "Gradient descent updates parameters to reduce the "
     "loss. The learning rate controls the step size of each update."),
    ("backprop.txt", "Backpropagation computes gradients using the chain "
     "rule, propagating error signals from the output layer backwards."),
    ("regularization.txt", "Dropout randomly disables neurons during "
     "training to prevent overfitting. Weight decay penalizes large "
     "parameter values."),
    ("evaluation.txt", "Precision measures how many retrieved items are "
     "relevant. Recall measures how many relevant items were retrieved. "
     "The F1 score is their harmonic mean."),
    ("rag.txt", "Retrieval augmented generation retrieves documents from "
     "a corpus and conditions the generated answer on them, reducing "
     "hallucination."),
    ("finetuning.txt", "Fine-tuning adapts a pretrained language model to "
     "a downstream task using labeled examples and a small learning rate."),
    ("الانتباه.txt", "آلية الانتباه تسمح للنموذج بالتركيز على الكلمات الأكثر "
     "صلة. الانتباه الذاتي يحسب أوزانا بين كل زوج من المواضع في الجملة."),
    ("التضمينات.txt", "التضمينات الكلمية تمثل الكلمات كمتجهات كثيفة. الكلمات "
     "المتشابهة في المعنى تكون قريبة في فضاء المتجهات."),
]

QUESTIONS = [  # (question, gold source)
    ("How does Word2Vec learn embeddings?", "embeddings.txt"),
    ("What does self-attention compute between positions?", "attention.txt"),
    ("How does the Transformer know word order?", "transformer.txt"),
    ("How does byte pair encoding build vocabulary?", "tokenization.txt"),
    ("What controls the step size in gradient descent?", "gradient.txt"),
    ("Which rule does backpropagation use to compute gradients?",
     "backprop.txt"),
    ("How does dropout prevent overfitting?", "regularization.txt"),
    ("What is the F1 score in evaluation?", "evaluation.txt"),
    ("How does retrieval augmented generation reduce hallucination?",
     "rag.txt"),
    ("What is fine-tuning a pretrained model?", "finetuning.txt"),
    ("كيف يحسب الانتباه الذاتي الأوزان؟", "الانتباه.txt"),
    ("كيف تمثل التضمينات الكلمية الكلمات؟", "التضمينات.txt"),
]


def naive_overlap_rank(idx, query, top_k=3):
    q = set(tokenize(query))
    scored = sorted(
        idx.chunks,
        key=lambda c: sum(Counter(c.tokens)[t] for t in q), reverse=True)
    return [c.source for c in scored[:top_k]]


def main():
    idx = LocalLectureIndex()
    for source, text in CHUNKS:
        idx.add_text(text, source)
    for name, ranker in [
        ("BM25+phrase+coverage (this module)",
         lambda q: [h.chunk.source for h in idx.search(q, top_k=3)]),
        ("naive word-overlap count (baseline)",
         lambda q: naive_overlap_rank(idx, q)),
    ]:
        r1 = r3 = 0
        for q, gold in QUESTIONS:
            ranked = ranker(q)
            r1 += bool(ranked and ranked[0] == gold)
            r3 += gold in ranked
        n = len(QUESTIONS)
        print(f"{name}: Recall@1 {r1}/{n} = {r1/n:.3f} | "
              f"Recall@3 {r3}/{n} = {r3/n:.3f}")
    # Stress section: long distractor chunks that repeat common query
    # words many times. Raw overlap counting is fooled by repetition;
    # BM25 term-frequency saturation + length normalisation + IDF for
    # the rare terms should not be.
    stress = LocalLectureIndex()
    stress.add_text(
        "The learning rate controls the step size in gradient descent "
        "updates.", "gold_lr.txt")
    stress.add_text(
        "learning learning learning rate rate rate model model training "
        "training data data learning rate model training data learning "
        "rate model training data learning rate model training.",
        "distractor_lr.txt")
    stress.add_text(
        "Self-attention computes query key and value vectors for each "
        "token position.", "gold_attn.txt")
    stress.add_text(
        "attention attention attention model model sentence sentence "
        "words words attention model sentence words attention model "
        "sentence words attention model sentence words.",
        "distractor_attn.txt")
    stress.add_text(
        "Dropout prevents overfitting by randomly disabling neurons "
        "during training.", "gold_drop.txt")
    stress.add_text(
        "training training training model model data data network "
        "network training model data network training model data "
        "network training model data network.", "distractor_drop.txt")
    stress_qs = [
        ("learning rate step size gradient descent", "gold_lr.txt"),
        ("self-attention query key value vectors token", "gold_attn.txt"),
        ("dropout overfitting neurons", "gold_drop.txt"),
    ]
    for name, ranker in [
        ("BM25 (stress)", lambda q: [h.chunk.source
                                     for h in stress.search(q, top_k=3)]),
        ("naive overlap (stress)",
         lambda q: naive_overlap_rank(stress, q)),
    ]:
        r1 = sum(bool(ranker(q)) and ranker(q)[0] == g for q, g in stress_qs)
        print(f"{name}: Recall@1 {r1}/{len(stress_qs)} = "
              f"{r1/len(stress_qs):.3f}")

    # Abstention check on out-of-scope questions
    oos = ["What is the capital of Japan?",
           "ما هي عاصمة اليابان؟",
           "Who won the football match yesterday?"]
    abstained = sum(not idx.answer(q)["answered"] for q in oos)
    print(f"out-of-scope abstention: {abstained}/{len(oos)}")


if __name__ == "__main__":
    main()
