"""Dependency-free TF-IDF index with cosine search + JSON persistence."""
import json, math, re
from collections import Counter
from .chunking import Chunk

STOP=set("the a an and or of to in is are was were be been it its this that these those for on with as by at from what which who whom when where why how do does did can could should would i you he she we they".split())
TOKEN=re.compile(r"[a-z0-9]+|[\u0600-\u06FF]+")
def tokenize(text): return [t for t in TOKEN.findall(text.lower()) if t not in STOP and len(t)>1]

class TfidfIndex:
    def __init__(self,chunks=None):
        self.chunks=list(chunks or []); self._build()
    def _build(self):
        self.df=Counter(); self.tf=[]
        for c in self.chunks:
            counts=Counter(tokenize(c.heading+" "+c.text)); self.tf.append(counts)
            for t in counts: self.df[t]+=1
        n=max(len(self.chunks),1)
        self.idf={t:math.log((1+n)/(1+d))+1.0 for t,d in self.df.items()}
        self.vecs=[self._vec(c) for c in self.tf]
        self.norms=[math.sqrt(sum(v*v for v in vec.values())) or 1.0 for vec in self.vecs]
    def _vec(self,counts):
        return {t:(1+math.log(c))*self.idf.get(t,0.0) for t,c in counts.items() if t in self.idf}
    def add(self,chunks): self.chunks.extend(chunks); self._build()
    def search(self,query,k=3):
        if k<1: raise ValueError("k must be >= 1")
        q=self._vec(Counter(tokenize(query)))
        if not q or not self.chunks: return []
        qn=math.sqrt(sum(v*v for v in q.values())) or 1.0
        scored=[]
        for i,vec in enumerate(self.vecs):
            dot=sum(q[t]*vec.get(t,0.0) for t in q)
            if dot>0: scored.append((dot/(qn*self.norms[i]),self.chunks[i]))
        return sorted(scored,key=lambda x:-x[0])[:k]
    def save(self,path):
        with open(path,"w",encoding="utf-8") as f:
            json.dump({"version":1,"chunks":[c.to_dict() for c in self.chunks]},f,ensure_ascii=False,indent=2)
    @classmethod
    def load(cls,path):
        with open(path,encoding="utf-8") as f: data=json.load(f)
        return cls([Chunk.from_dict(d) for d in data["chunks"]])
