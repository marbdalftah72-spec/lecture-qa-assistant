"""Extended tests: multi-source citations, Arabic text, thresholds, edges.

Run from the repository root:
    python3 -m unittest discover -s tests -v
"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lecture_qa import LectureQA, chunk_text
from lecture_qa.index import TfidfIndex, tokenize

TREES = ("# Decision Trees\n\nA decision tree splits the data using feature "
         "thresholds. Limiting the maximum depth of a tree reduces "
         "overfitting in decision trees.")
FORESTS = ("# Random Forests\n\nA random forest averages many decision trees "
           "trained on bootstrap samples. Averaging decorrelated trees "
           "reduces variance.")
ARABIC = ("# التعلم العميق\n\nالتعلم العميق يستخدم الشبكات العصبية متعددة "
          "الطبقات لتعلم التمثيلات من البيانات. التدريب يعدل الأوزان "
          "لتقليل دالة الخسارة.")


class TestMultiSource(unittest.TestCase):
    def setUp(self):
        self.qa = LectureQA()
        self.qa.ingest_text(TREES, source="week3_trees.md")
        self.qa.ingest_text(FORESTS, source="week4_forests.md")

    def test_citations_carry_their_source(self):
        answer = self.qa.ask("How does a random forest reduce variance?")
        self.assertTrue(answer.confident)
        self.assertEqual(answer.citations[0].source, "week4_forests.md")
        self.assertEqual(answer.citations[0].heading, "Random Forests")

    def test_chunk_ids_are_unique_across_sources(self):
        ids = [c.id for c in self.qa.index.chunks]
        self.assertEqual(len(ids), len(set(ids)))

    def test_answer_has_at_most_three_sentences(self):
        answer = self.qa.ask("decision tree depth overfitting variance forest")
        self.assertTrue(answer.confident)
        self.assertLessEqual(answer.text.count("[1]") +
                             answer.text.count("[2]") +
                             answer.text.count("[3]"), 3)


class TestArabicLecture(unittest.TestCase):
    def setUp(self):
        self.qa = LectureQA()
        self.qa.ingest_text(ARABIC, source="deep_learning_ar.txt")

    def test_arabic_question_answered_with_citation(self):
        answer = self.qa.ask("ما هو التعلم العميق؟")
        self.assertTrue(answer.confident)
        self.assertIn("الشبكات العصبية", answer.text)
        self.assertEqual(answer.citations[0].source, "deep_learning_ar.txt")
        self.assertEqual(answer.citations[0].heading, "التعلم العميق")

    def test_arabic_out_of_scope_refused(self):
        answer = self.qa.ask("ما هي عاصمة فرنسا؟")
        self.assertFalse(answer.confident)
        self.assertEqual(answer.citations, [])


class TestThresholdsAndEdges(unittest.TestCase):
    def test_empty_index_refuses(self):
        answer = LectureQA().ask("What is gradient descent?")
        self.assertFalse(answer.confident)
        self.assertEqual(answer.citations, [])

    def test_very_high_threshold_refuses(self):
        qa = LectureQA(min_score=0.99)
        qa.ingest_text(TREES, source="trees.md")
        self.assertFalse(qa.ask("What does a decision tree split?").confident)

    def test_search_rejects_invalid_k(self):
        with self.assertRaises(ValueError):
            TfidfIndex().search("anything", k=0)

    def test_search_empty_index_returns_empty(self):
        self.assertEqual(TfidfIndex().search("gradient descent"), [])

    def test_tokenize_keeps_alphanumeric_terms(self):
        tokens = tokenize("L2 regularization and dropout")
        self.assertIn("l2", tokens)
        self.assertIn("regularization", tokens)
        self.assertNotIn("and", tokens)

    def test_chunking_never_merges_across_headings(self):
        chunks = chunk_text(TREES + "\n\n" + FORESTS, source="both.md")
        headings = {c.heading for c in chunks}
        self.assertEqual(headings, {"Decision Trees", "Random Forests"})
        for chunk in chunks:
            self.assertNotIn("bootstrap", chunk.text) \
                if chunk.heading == "Decision Trees" else None

    def test_saved_index_preserves_source_and_heading(self):
        qa = LectureQA()
        qa.ingest_text(FORESTS, source="week4_forests.md")
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "course.json")
            qa.index.save(path)
            restored = LectureQA(index=TfidfIndex.load(path))
        answer = restored.ask("How does a random forest reduce variance?")
        self.assertTrue(answer.confident)
        self.assertEqual(answer.citations[0].source, "week4_forests.md")
        self.assertEqual(answer.citations[0].heading, "Random Forests")


if __name__ == "__main__":
    unittest.main()
