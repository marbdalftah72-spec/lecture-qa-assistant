# Web app

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black)

A browser front end for the same extractive, citation-first engine the CLI
uses. It adds no dependencies: Python's standard-library `http.server`
serves one page plus a small JSON API, so it runs offline with no API key.

## Run

From the repository root:

```bash
python3 web/app.py --file data/sample_lecture.txt
# open http://127.0.0.1:8000/
```

Repeat `--file` to ingest several lectures. `--host` / `--port` change the
bind address (localhost by default).

## API

```bash
curl -s http://127.0.0.1:8000/api/health
curl -s -X POST http://127.0.0.1:8000/api/ask \
  -H 'Content-Type: application/json' \
  -d '{"question": "What does the learning rate control?"}'
```

Response: `question`, `text` (with `[n]` citation markers), `confident`
(`false` when the assistant refuses an out-of-scope question), and
`citations` (`source`, `heading`, `chunk_id`, `score`). Empty questions
return HTTP 400; oversized bodies return HTTP 413.

## Notes

- Answers are sentences lifted from the ingested lectures, never generated
  text, and every confident answer keeps its citations.
- The page builds DOM nodes with `textContent`, so lecture text is never
  injected as markup.
