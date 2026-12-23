# Skills demonstrated in this project

Each skill below is shown with its official logo from
[Simple Icons](https://simpleicons.org) and tied to concrete work in
this repository — no skill is listed without evidence here.

The Python, GitHub and LinkedIn logos already appear in the
[README](../README.md) badges, so they are not repeated on this page.
This page covers the remaining technologies the project actually uses.

| Logo | Skill | Where it is used in this project |
|---|---|---|
| <img src="https://cdn.simpleicons.org/langchain" width="32" height="32" alt="LangChain logo"> | LangChain | Optional bridge in `lecture_qa/langchain_adapter.py`: exports indexed chunks as LangChain `Document` objects for a LangChain retriever or chain (`pip install langchain-core`); the core engine does not depend on it |
| <img src="https://cdn.simpleicons.org/markdown" width="32" height="32" alt="Markdown logo"> | Markdown | Lecture input format alongside plain text — `#` headings in `.md` lecture files are preserved and shown in citations — and the format of all project documentation in `docs/` |
| <img src="https://cdn.simpleicons.org/json" width="32" height="32" alt="JSON logo"> | JSON | Persistent TF-IDF index format: `main.py ingest ... --index index.json` saves the index as inspectable, diffable plain JSON that `ask --index` reloads in a new process |
| <img src="https://cdn.simpleicons.org/gnubash" width="32" height="32" alt="GNU Bash logo"> | GNU Bash | The command-line workflow documented in the README: cloning, the built-in demo, `ask` / `ingest` / `chat` sessions, and running the test suite with `python3 -m unittest discover -s tests -v` |
| <img src="https://cdn.simpleicons.org/git" width="32" height="32" alt="Git logo"> | Git | Version control for the codebase, examples, tests and documentation in this repository |

Notes:

- Logos are loaded from the official Simple Icons CDN
  (`cdn.simpleicons.org/<slug>`); verified slugs: `langchain`,
  `markdown`, `json`, `gnubash`, `git`.
- The retrieval work itself — heading-aware chunking, TF-IDF indexing
  with cosine search, extractive cited answering, honest refusal, and
  the Arabic BM25 companion module in `arabic-lecture-bm25-retrieval/` —
  is implemented by hand in pure Python (standard library only), so no
  external NLP-library logo is claimed for it.
