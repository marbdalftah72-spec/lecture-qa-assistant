"""Lecture Q&A Assistant — original code by Ammar (MIT). Uses LangChain optionally."""
from .qa import LectureQA, Answer
from .index import TfidfIndex
from .chunking import Chunk, chunk_text
__all__=["LectureQA","Answer","TfidfIndex","Chunk","chunk_text"]
__version__="1.0.0"
