import os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__),".."))
from lecture_qa import LectureQA, chunk_text
from lecture_qa.index import TfidfIndex, tokenize

LECTURE=open(os.path.join(os.path.dirname(__file__),"..","data","sample_lecture.txt"),encoding="utf-8").read()

class TestChunking(unittest.TestCase):
    def test_headings_preserved(self):
        chunks=chunk_text(LECTURE,source="lec.txt")
        self.assertTrue(any(c.heading=="Gradient Descent" for c in chunks))
        self.assertTrue(all(c.id.startswith("lec.txt#") for c in chunks))
    def test_long_text_splits(self):
        chunks=chunk_text("# H\n\n"+"word "*600, max_chars=300, overlap=50)
        self.assertGreater(len(chunks),3)
    def test_invalid_args(self):
        with self.assertRaises(ValueError): chunk_text("x",max_chars=10)
        with self.assertRaises(ValueError): chunk_text("x",max_chars=200,overlap=200)

class TestQA(unittest.TestCase):
    def setUp(self):
        self.qa=LectureQA(); self.n=self.qa.ingest_text(LECTURE,source="sample_lecture.txt")
    def test_ingest(self): self.assertGreaterEqual(self.n,4)
    def test_answer_with_citation(self):
        a=self.qa.ask("What does the learning rate control in gradient descent?")
        self.assertTrue(a.confident); self.assertTrue(a.citations)
        self.assertIn("learning rate",a.text.lower()); self.assertIn("[1]",a.text)
        self.assertEqual(a.citations[0].source,"sample_lecture.txt")
    def test_refuses_out_of_scope(self):
        a=self.qa.ask("What is the capital of France?")
        self.assertFalse(a.confident); self.assertEqual(a.citations,[])
    def test_empty_question(self):
        with self.assertRaises(ValueError): self.qa.ask("  ")
    def test_index_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p=os.path.join(d,"i.json"); self.qa.index.save(p)
            idx=TfidfIndex.load(p)
            self.assertEqual(len(idx.chunks),len(self.qa.index.chunks))
            self.assertTrue(idx.search("regularization overfitting"))
    def test_tokenize_stopwords(self):
        self.assertNotIn("the",tokenize("The gradient of the loss"))
if __name__=="__main__": unittest.main()
