"""Optional LangChain bridge.

The core engine is dependency-free so the project runs anywhere. If LangChain
is installed (`pip install langchain-core`), chunks can be exported as
LangChain Documents for use in a LangChain retriever/chain.
LangChain is MIT-licensed: https://github.com/langchain-ai/langchain
"""
def to_langchain_documents(chunks):
    try:
        from langchain_core.documents import Document
    except ImportError as e:
        raise RuntimeError("LangChain not installed: pip install langchain-core") from e
    return [Document(page_content=c.text,metadata={"source":c.source,"heading":c.heading,"chunk_id":c.id})
            for c in chunks]
