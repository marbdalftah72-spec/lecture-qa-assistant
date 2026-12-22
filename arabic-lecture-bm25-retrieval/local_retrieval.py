"""Local, key-free Arabic lecture retrieval — honest naming.

What this IS:
    BM25 lexical retrieval over chunks of an uploaded lecture, with Arabic
    text normalisation, provenance (source file, page, character offsets),
    extractive answers (sentences copied verbatim from the lecture), and
    explicit abstention when the lecture does not contain the answer.

What this is NOT:
    - Not semantic search: there are no embeddings and no vector model.
      A paraphrase that shares no words with the lecture will not match.
    - Not LLM generation: no API key is used and no text is generated;
      every answer sentence is copied from the lecture and cited.
    - Not a replacement for the Gemini/Groq RAG path when a key exists;
      it is the offline fallback so upload -> ask -> cited source works
      with no key, no network, and no heavy models.

Standard library only. PDF text extraction uses pypdf/PyPDF2/pdfminer
only if already installed; otherwise it raises an explicit error
instead of silently returning an empty lecture.
"""

from __future__ import annotations

import math
import re
import unicodedata
import zipfile
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from xml.etree import ElementTree

MODE_LABEL = "local-lexical-bm25-extractive (no API key, no embeddings, no LLM)"

# ---------------------------------------------------------------- normalise

_DIACRITICS = re.compile(r"[\u064b-\u0652\u0670\u0640]")  # harakat + tatweel
_CHAR_MAP = str.maketrans({
    "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا",
    "ى": "ي", "ئ": "ي", "ؤ": "و",
    "ة": "ه", "ـ": "",
})
_TOKEN = re.compile(r"[0-9a-zA-Z\u0621-\u064a]+")

STOPWORDS = frozenset("""
في من إلى على عن أن إن ما لا لم لن هو هي كان كانت يكون تكون هذا هذه ذلك تلك
التي الذي مع بعد قبل عند لدى بين غير كل أي أيضا كما لقد قد يتم تم ذات نفس
the a an and or of to in is are was were be been for with on at by from as it
this that these those what which who whom how when where why can could does do
""".split())


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text or "")
    text = _DIACRITICS.sub("", text)
    return text.translate(_CHAR_MAP).lower()


def tokenize(text: str, *, drop_stopwords: bool = True) -> list[str]:
    toks = _TOKEN.findall(normalize(text))
    if drop_stopwords:
        toks = [t for t in toks if t not in STOPWORDS and len(t) > 1]
    return toks


# ------------------------------------------------------------------- chunks

@dataclass
class Chunk:
    chunk_id: str
    text: str
    source: str
    page: int | None = None
    char_start: int = 0
    char_end: int = 0
    tokens: list[str] = field(default_factory=list, repr=False)

    def citation(self) -> str:
        page = f" p.{self.page}" if self.page else ""
        return f"[{self.source}{page} #{self.chunk_id}]"


_SENT_SPLIT = re.compile(r"(?<=[.!؟?؛\n])\s+")


def chunk_text(text: str, source: str, page: int | None = None,
               max_chars: int = 600, start_index: int = 0) -> list[Chunk]:
    """Sentence-aware chunking; consecutive chunks share one sentence."""
    sentences: list[tuple[int, str]] = []
    pos = 0
    for raw in _SENT_SPLIT.split(text.strip()):
        s = raw.strip()
        if not s:
            continue
        idx = text.find(s[:40], pos)
        sentences.append((max(idx, 0), s))
        pos = max(idx, 0) + len(s)

    chunks: list[Chunk] = []
    buf: list[tuple[int, str]] = []
    buf_len = 0

    def flush() -> None:
        if not buf:
            return
        body = " ".join(s for _, s in buf)
        chunks.append(Chunk(
            chunk_id=f"c{start_index + len(chunks)}",
            text=body, source=source, page=page,
            char_start=buf[0][0],
            char_end=buf[-1][0] + len(buf[-1][1]),
            tokens=tokenize(body),
        ))

    for item in sentences:
        if buf and buf_len + len(item[1]) > max_chars:
            flush()
            buf = [buf[-1]] if len(buf) > 1 else []  # 1-sentence overlap
            buf_len = len(buf[0][1]) if buf else 0
        buf.append(item)
        buf_len += len(item[1]) + 1
    flush()
    return [c for c in chunks if c.tokens]


# ------------------------------------------------------------------ ingest

def _read_text_file(path: Path) -> list[tuple[int | None, str]]:
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-8", "windows-1256"):
        try:
            return [(None, raw.decode(enc))]
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Cannot decode {path.name} as UTF-8 or Windows-1256")


def _read_docx(path: Path) -> list[tuple[int | None, str]]:
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml")
    root = ElementTree.fromstring(xml)
    ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    paras = ["".join(t.text or "" for t in p.iter(f"{ns}t"))
             for p in root.iter(f"{ns}p")]
    return [(None, "\n".join(p for p in paras if p.strip()))]


def _read_pdf(path: Path) -> list[tuple[int | None, str]]:
    try:
        from pypdf import PdfReader
    except ImportError:
        try:
            from PyPDF2 import PdfReader  # type: ignore
        except ImportError:
            raise RuntimeError(
                "PDF needs pypdf installed (pip install pypdf); "
                "TXT/MD/DOCX work with the standard library only."
            ) from None
    reader = PdfReader(str(path))
    return [(i + 1, page.extract_text() or "")
            for i, page in enumerate(reader.pages)]


_READERS = {".txt": _read_text_file, ".md": _read_text_file,
            ".docx": _read_docx, ".pdf": _read_pdf}


# ------------------------------------------------------------------- index

@dataclass
class Hit:
    chunk: Chunk
    score: float
    matched_terms: list[str]


class LocalLectureIndex:
    """BM25 (k1=1.5, b=0.75) over lecture chunks. Pure lexical matching."""

    def __init__(self, k1: float = 1.5, b: float = 0.75) -> None:
        self.k1, self.b = k1, b
        self.chunks: list[Chunk] = []
        self._df: Counter[str] = Counter()
        self._avg_len = 0.0

    # -- ingestion ------------------------------------------------------
    def add_text(self, text: str, source: str,
                 page: int | None = None) -> int:
        new = chunk_text(text, source, page, start_index=len(self.chunks))
        self.chunks.extend(new)
        self._rebuild()
        return len(new)

    def add_file(self, path: str | Path) -> dict:
        path = Path(path)
        reader = _READERS.get(path.suffix.lower())
        if reader is None:
            raise ValueError(
                f"Unsupported lecture type {path.suffix!r}; "
                f"supported: {sorted(_READERS)}")
        if not path.is_file():
            raise FileNotFoundError(str(path))
        added = 0
        pages = reader(path)
        for page_no, text in pages:
            if text.strip():
                added += self.add_text(text, path.name, page_no)
        if added == 0:
            raise ValueError(f"No extractable text in {path.name}")
        return {"source": path.name, "pages": len(pages),
                "chunks_added": added, "total_chunks": len(self.chunks),
                "mode": MODE_LABEL}

    def _rebuild(self) -> None:
        self._df = Counter()
        for c in self.chunks:
            self._df.update(set(c.tokens))
        self._avg_len = (sum(len(c.tokens) for c in self.chunks)
                         / len(self.chunks)) if self.chunks else 0.0

    # -- retrieval ------------------------------------------------------
    def _idf(self, term: str) -> float:
        n, df = len(self.chunks), self._df.get(term, 0)
        return math.log(1 + (n - df + 0.5) / (df + 0.5))

    def search(self, query: str, top_k: int = 3) -> list[Hit]:
        q_tokens = tokenize(query)
        if not q_tokens or not self.chunks:
            return []
        q_set = set(q_tokens)
        phrase = " ".join(q_tokens)
        hits: list[Hit] = []
        for c in self.chunks:
            tf = Counter(c.tokens)
            dl = len(c.tokens) or 1
            score, matched = 0.0, []
            for term in q_set:
                f = tf.get(term, 0)
                if not f:
                    continue
                matched.append(term)
                denom = f + self.k1 * (1 - self.b
                                       + self.b * dl / (self._avg_len or 1))
                score += self._idf(term) * f * (self.k1 + 1) / denom
            if not matched:
                continue
            # Exact-phrase bonus: rewards the lecture's own wording.
            if len(q_tokens) > 1 and phrase in " ".join(c.tokens):
                score *= 1.5
            # Coverage factor: matching 1 of 6 query terms is weak evidence.
            score *= 0.5 + 0.5 * (len(matched) / len(q_set))
            hits.append(Hit(c, round(score, 4), sorted(matched)))
        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[:top_k]

    # -- extractive answer with abstention ------------------------------
    def answer(self, query: str, top_k: int = 3,
               min_coverage: float = 0.34) -> dict:
        # Abstention gate is coverage-based, not a raw BM25 threshold:
        # with a single-chunk lecture IDF is near zero, so any fixed
        # score threshold would abstain on every question.
        q_set = set(tokenize(query))
        hits = self.search(query, top_k=top_k)
        base = {"query": query, "mode": MODE_LABEL,
                "is_semantic": False, "is_llm_generated": False}
        if not hits:
            return {**base, "answered": False, "answer": None,
                    "reason": "No lecture chunk shares any content word "
                              "with the question (lexical search).",
                    "sources": []}
        best = hits[0]
        coverage = len(best.matched_terms) / max(len(q_set), 1)
        weak = coverage < min_coverage or (
            len(best.matched_terms) < 2 and coverage < 1.0)
        if weak:
            return {**base, "answered": False, "answer": None,
                    "reason": (f"Best chunk too weak (score={best.score}, "
                               f"matched={len(best.matched_terms)}, "
                               f"query-term coverage={coverage:.2f}); "
                               "abstaining instead of guessing."),
                    "sources": [self._source_dict(best)]}

        # Extractive: best-matching sentences, copied verbatim, each cited.
        picked: list[str] = []
        sources: list[dict] = []
        for hit in hits:
            if hit.score < 0.4 * best.score:
                continue
            sentences = [s.strip() for s in _SENT_SPLIT.split(hit.chunk.text)
                         if s.strip()]
            ranked = sorted(
                sentences,
                key=lambda s: len(q_set & set(tokenize(s))), reverse=True)
            for s in ranked[:2]:
                if q_set & set(tokenize(s)) and s not in picked:
                    picked.append(f"{s} {hit.chunk.citation()}")
            sources.append(self._source_dict(hit))
            if len(picked) >= 3:
                break
        return {**base, "answered": True,
                "answer": " ".join(picked[:3]),
                "reason": None, "sources": sources}

    @staticmethod
    def _source_dict(hit: Hit) -> dict:
        c = hit.chunk
        return {"source": c.source, "page": c.page, "chunk_id": c.chunk_id,
                "char_start": c.char_start, "char_end": c.char_end,
                "score": hit.score, "matched_terms": hit.matched_terms,
                "excerpt": c.text[:300]}
