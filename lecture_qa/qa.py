"""Extractive, citation-first answering: never answers beyond the lectures."""
import re
from dataclasses import dataclass, field
from .chunking import chunk_text
from .index import TfidfIndex, tokenize

@dataclass
class Citation: chunk_id:str; source:str; heading:str; score:float; excerpt:str
@dataclass
class Answer:
    question:str; text:str; citations:list=field(default_factory=list); confident:bool=False
    def render(self):
        lines=[self.text,""]
        if self.citations:
            lines.append("Sources:")
            lines += [f"  [{i+1}] {c.source} — {c.heading} ({c.chunk_id}, score {c.score:.2f})"
                      for i,c in enumerate(self.citations)]
        return "\n".join(lines)

class LectureQA:
    def __init__(self,index=None,min_score=0.08):
        self.index=index or TfidfIndex(); self.min_score=min_score
    def ingest_text(self,text,source="lecture.txt",**kw):
        chunks=chunk_text(text,source=source,**kw); self.index.add(chunks); return len(chunks)
    def ingest_file(self,path,**kw):
        with open(path,encoding="utf-8") as f: return self.ingest_text(f.read(),source=str(path).split("/")[-1],**kw)
    def ask(self,question,k=3):
        if not question.strip(): raise ValueError("question must not be empty")
        hits=[(s,c) for s,c in self.index.search(question,k=k) if s>=self.min_score]
        if not hits:
            return Answer(question,"I could not find this in the lecture material. "
                          "Try rephrasing, or add the relevant lecture first.",[],False)
        qterms=set(tokenize(question)); sentences=[]
        for score,chunk in hits:
            for sent in re.split(r"(?<=[.!?])\s+",chunk.text):
                overlap=len(qterms & set(tokenize(sent)))
                if overlap: sentences.append((overlap,score,sent.strip(),chunk))
        sentences.sort(key=lambda x:(-x[0],-x[1]))
        picked,seen=[],[]
        for _,score,sent,chunk in sentences:
            if sent.lower() in seen: continue
            seen.append(sent.lower()); picked.append((sent,chunk,score))
            if len(picked)>=3: break
        if not picked:  # fall back to best chunk excerpt
            s,c=hits[0]; picked=[(c.text[:300].strip(),c,s)]
        citations=[]; used=[]
        for sent,chunk,score in picked:
            if chunk.id not in used:
                used.append(chunk.id)
                citations.append(Citation(chunk.id,chunk.source,chunk.heading,round(score,4),sent))
        text=" ".join(f"{sent} [{used.index(chunk.id)+1}]" for sent,chunk,_ in picked)
        return Answer(question,text,citations,True)
