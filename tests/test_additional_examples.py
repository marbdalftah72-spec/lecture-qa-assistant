"""Tests for the additional exam-review and citation-audit examples."""
import importlib.util
import os
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
from lecture_qa import LectureQA


def load_example(name):
    path = os.path.join(ROOT, "examples", name)
    spec = importlib.util.spec_from_file_location(name[:-3], path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestAdditionalExamples(unittest.TestCase):
    def setUp(self):
        self.qa = LectureQA()
        self.qa.ingest_file(os.path.join(ROOT, "data", "sample_lecture.txt"))

    def test_exam_review_separates_answered_and_refused(self):
        exam_review = load_example("exam_review.py")
        answered, refused = exam_review.review_questions(
            self.qa,
            ["What does the learning rate control?",
             "What is the capital of France?"],
        )
        self.assertEqual(len(answered), 1)
        self.assertEqual(len(refused), 1)
        self.assertTrue(answered[0][1].citations)

    def test_citation_audit_passes_for_grounded_answer(self):
        citation_audit = load_example("citation_audit.py")
        answer = self.qa.ask("How does regularization help with overfitting?")
        self.assertTrue(answer.confident)
        self.assertEqual(citation_audit.audit_answer(self.qa, answer), [])


if __name__ == "__main__":
    unittest.main()
