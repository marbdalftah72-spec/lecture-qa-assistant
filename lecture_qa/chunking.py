"""Heading/paragraph-aware chunking with overlap. Original code."""
from dataclasses import dataclass, asdict
import re

@dataclass
class Chunk:
    id: str; source: str; heading: str; text: str; start_char: int
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls,d): return cls(**d)

def chunk_text(text, source="lecture.txt", max_chars=700, overlap=120):
    if max_chars<100: raise ValueError("max_chars must be >= 100")
    if not 0 <= overlap < max_chars: raise ValueError("overlap must be < max_chars")
    chunks=[]; heading="Introduction"; pos=0
    # split keeping headings (# ...) attached to following content
    blocks=[]
    for para in re.split(r"\n\s*\n", text.strip()):
        para=para.strip()
        if not para: continue
        m=re.match(r"^(#{1,6})\s+(.+)$", para.splitlines()[0])
        if m:
            heading=m.group(2).strip()
            rest="\n".join(para.splitlines()[1:]).strip()
            if rest: blocks.append((heading,rest))
        else: blocks.append((heading,para.replace("\n"," ")))
    buf=""; buf_heading=heading; buf_start=0
    def flush():
        nonlocal buf
        if buf.strip():
            chunks.append(Chunk(f"{source}#{len(chunks)+1}",source,buf_heading,buf.strip(),buf_start))
    for h,para in blocks:
        # hard-split very long paragraphs on sentence boundaries
        pieces=[para]
        while len(pieces[-1])>max_chars:
            p=pieces.pop(); cut=p.rfind(". ",0,max_chars)
            cut=cut+1 if cut>max_chars//2 else max_chars
            pieces += [p[:cut].strip(), p[cut:].strip()]
        for piece in pieces:
            if buf and (h!=buf_heading or len(buf)+1+len(piece)>max_chars):
                tail=buf[-overlap:] if overlap else ""
                flush(); buf=(tail+" "+piece).strip() if tail and h==buf_heading else piece
                buf_heading=h; buf_start=pos
            else:
                if not buf: buf_heading=h; buf_start=pos
                buf=(buf+" "+piece).strip()
            pos+=len(piece)+1
    flush()
    return chunks
