"""Tests for web/app.py request logic (no socket, no third-party deps)."""
import importlib.util
import os
import sys
import types
import unittest
from dataclasses import dataclass, field

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_app():
    # Stub lecture_qa so importing the web module needs no ingested data.
    stub = types.ModuleType("lecture_qa")
    stub.LectureQA = object
    sys.modules.setdefault("lecture_qa", stub)
    spec = importlib.util.spec_from_file_location(
        "web_app", os.path.join(ROOT, "web", "app.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@dataclass
class FakeCitation:
    source: str = "sample_lecture.txt"
    heading: str = "Gradient Descent"
    chunk_id: str = "sample_lecture.txt#2"
    score: float = 0.54


@dataclass
class FakeAnswer:
    text: str = "Gradient descent minimizes a loss function. [1]"
    confident: bool = True
    citations: list = field(default_factory=lambda: [FakeCitation()])


class FakeQA:
    def ask(self, question):
        if "capital" in question:
            return FakeAnswer("I could not find this in the lecture material.",
                              False, [])
        return FakeAnswer()


class AnswerPayloadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = load_app()

    def test_confident_answer_keeps_citations(self):
        status, body = self.app.answer_payload(
            FakeQA(), {"question": "What is gradient descent?"})
        self.assertEqual(status, 200)
        self.assertTrue(body["confident"])
        self.assertEqual(body["citations"][0]["chunk_id"],
                         "sample_lecture.txt#2")

    def test_refusal_is_passed_through(self):
        status, body = self.app.answer_payload(
            FakeQA(), {"question": "What is the capital of France?"})
        self.assertEqual(status, 200)
        self.assertFalse(body["confident"])
        self.assertEqual(body["citations"], [])

    def test_empty_question_rejected(self):
        status, _ = self.app.answer_payload(FakeQA(), {"question": "  "})
        self.assertEqual(status, 400)


if __name__ == "__main__":
    unittest.main()
