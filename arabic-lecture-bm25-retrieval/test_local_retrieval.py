"""Tests: upload a lecture -> ask -> cited source, with NO API key.

Run: python3 -m unittest test_local_retrieval -v   (stdlib only)
"""
import os
import tempfile
import unittest
import zipfile
from pathlib import Path

from local_retrieval import LocalLectureIndex, MODE_LABEL, tokenize

LECTURE_AR = """محاضرة معالجة اللغات الطبيعية
التضمينات الكلمية تمثل الكلمات كمتجهات عددية في فضاء متعدد الأبعاد.
نموذج Word2Vec يتعلم التضمينات من السياق المحيط بالكلمة في النص.
آلية الانتباه تسمح للنموذج بالتركيز على الكلمات الأكثر صلة في الجملة.
المحولات تعتمد كليا على آلية الانتباه الذاتي دون شبكات متكررة.
التقطيع إلى وحدات فرعية يعالج الكلمات النادرة بتقسيمها إلى أجزاء أصغر.
"""

LECTURE_EN = """Gradient descent updates model parameters in the direction that
reduces the loss function. The learning rate controls the step size of each
update. A learning rate that is too large makes training diverge, while a
rate that is too small makes convergence very slow. Backpropagation computes
gradients of the loss with respect to every parameter using the chain rule.
"""


class TestUploadAskSource(unittest.TestCase):
    def setUp(self):
        # Prove the key-free claim: strip every plausible key from env.
        for k in list(os.environ):
            if "API_KEY" in k or k in ("GOOGLE_API_KEY", "GROQ_API_KEY"):
                del os.environ[k]
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def _upload(self, name, text):
        p = Path(self.tmp.name) / name
        p.write_text(text, encoding="utf-8")
        idx = LocalLectureIndex()
        info = idx.add_file(p)
        return idx, info

    def test_arabic_upload_then_question_with_source(self):
        idx, info = self._upload("lecture_ar.txt", LECTURE_AR)
        self.assertGreaterEqual(info["chunks_added"], 1)
        r = idx.answer("ما هي آلية الانتباه في المحولات؟")
        self.assertTrue(r["answered"], r)
        self.assertIn("الانتباه", r["answer"])
        self.assertIn("[lecture_ar.txt", r["answer"])  # citation inline
        self.assertEqual(r["sources"][0]["source"], "lecture_ar.txt")
        self.assertGreater(r["sources"][0]["score"], 0)

    def test_english_upload_then_question_with_source(self):
        idx, _ = self._upload("lecture_en.txt", LECTURE_EN)
        r = idx.answer("What does the learning rate control?")
        self.assertTrue(r["answered"], r)
        self.assertIn("learning rate", r["answer"].lower())
        self.assertIn("[lecture_en.txt", r["answer"])

    def test_honest_mode_label(self):
        idx, _ = self._upload("lecture_en.txt", LECTURE_EN)
        r = idx.answer("What is backpropagation?")
        self.assertEqual(r["mode"], MODE_LABEL)
        self.assertFalse(r["is_semantic"])
        self.assertFalse(r["is_llm_generated"])

    def test_out_of_scope_abstains(self):
        idx, _ = self._upload("lecture_ar.txt", LECTURE_AR)
        r = idx.answer("ما هي عاصمة اليابان وكم عدد سكانها؟")
        self.assertFalse(r["answered"])
        self.assertIsNone(r["answer"])

    def test_weak_match_abstains(self):
        idx, _ = self._upload("lecture_en.txt", LECTURE_EN)
        r = idx.answer("photosynthesis chlorophyll mitochondria ribosome loss")
        self.assertFalse(r["answered"], r)

    def test_arabic_normalisation_diacritics_and_alef(self):
        # Diacritised / hamza-variant query must match plain lecture text.
        idx, _ = self._upload("lecture_ar.txt", LECTURE_AR)
        r = idx.answer("مَا هِيَ آلِيَّةُ الْإِنْتِبَاهِ؟")
        self.assertTrue(r["answered"], r)
        self.assertEqual(tokenize("الإِنْتِبَاه"), tokenize("الانتباه"))
        self.assertEqual(tokenize("المدرسة"), tokenize("المدرسه"))

    def test_docx_upload_stdlib(self):
        p = Path(self.tmp.name) / "lecture.docx"
        xml = ('<?xml version="1.0"?><w:document xmlns:w='
               '"http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
               "<w:body><w:p><w:r><w:t>الشبكات العصبية تتعلم من البيانات "
               "بضبط الأوزان أثناء التدريب.</w:t></w:r></w:p></w:body>"
               "</w:document>")
        with zipfile.ZipFile(p, "w") as z:
            z.writestr("word/document.xml", xml)
        idx = LocalLectureIndex()
        info = idx.add_file(p)
        self.assertGreaterEqual(info["chunks_added"], 1)
        r = idx.answer("كيف تتعلم الشبكات العصبية؟")
        self.assertTrue(r["answered"], r)
        self.assertIn("[lecture.docx", r["answer"])

    def test_windows1256_arabic_txt(self):
        p = Path(self.tmp.name) / "old.txt"
        p.write_bytes("الانحدار التدريجي يقلل دالة الخسارة تدريجيا."
                      .encode("windows-1256"))
        idx = LocalLectureIndex()
        idx.add_file(p)
        self.assertTrue(idx.answer("ماذا يقلل الانحدار التدريجي؟")["answered"])

    def test_unsupported_and_empty_and_missing(self):
        idx = LocalLectureIndex()
        with self.assertRaises(ValueError):
            idx.add_file(Path(self.tmp.name) / "x.xyz")
        empty = Path(self.tmp.name) / "empty.txt"
        empty.write_text("   \n", encoding="utf-8")
        with self.assertRaises(ValueError):
            idx.add_file(empty)
        with self.assertRaises(FileNotFoundError):
            idx.add_file(Path(self.tmp.name) / "nope.txt")

    def test_pdf_without_pypdf_is_explicit_not_silent(self):
        try:
            import pypdf  # noqa: F401
            self.skipTest("pypdf installed; PDF path is available")
        except ImportError:
            pass
        p = Path(self.tmp.name) / "lec.pdf"
        p.write_bytes(b"%PDF-1.4 fake")
        with self.assertRaises(RuntimeError):
            LocalLectureIndex().add_file(p)

    def test_ranking_prefers_relevant_chunk(self):
        idx = LocalLectureIndex()
        idx.add_text("القطط حيوانات أليفة تحب النوم طوال اليوم في المنزل.",
                     "a.txt")
        idx.add_text("الانتباه الذاتي يحسب أوزانا لكل كلمة بالنسبة لبقية "
                     "كلمات الجملة في المحولات الحديثة.", "b.txt")
        hits = idx.search("كيف يعمل الانتباه الذاتي؟")
        self.assertEqual(hits[0].chunk.source, "b.txt")

    def test_provenance_offsets_present(self):
        idx, _ = self._upload("lecture_ar.txt", LECTURE_AR)
        src = idx.answer("ما هو Word2Vec؟")["sources"][0]
        self.assertIn("char_start", src)
        self.assertGreater(src["char_end"], src["char_start"])
        self.assertTrue(src["matched_terms"])


if __name__ == "__main__":
    unittest.main()
