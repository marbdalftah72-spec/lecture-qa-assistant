"""Stdlib-only web UI for Lecture Q&A Assistant.

Run from the repository root:
    python3 web/app.py --file data/sample_lecture.txt
Then open http://127.0.0.1:8000/

No third-party dependencies: http.server serves one page and a JSON API
that wraps the existing LectureQA engine, so answers stay extractive,
cited, and refused when out of scope.
"""
import argparse
import html
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lecture_qa import LectureQA  # noqa: E402

MAX_BODY = 8192

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lecture Q&amp;A Assistant</title>
<style>
body{font-family:system-ui,sans-serif;max-width:760px;margin:2rem auto;padding:0 1rem;line-height:1.55}
textarea{width:100%;min-height:5rem}button{padding:.5rem 1rem;margin-top:.5rem}
.cite{color:#444;font-size:.92em}.refused{color:#8a3b00}
</style></head><body>
<h1>Lecture Q&amp;A Assistant</h1>
<p>Answers come only from the ingested lecture material, with citations.
Out-of-scope questions are refused instead of guessed.</p>
<label for="q">Your question</label>
<textarea id="q" placeholder="What does the learning rate control?"></textarea>
<button id="ask" type="button">Ask</button>
<section id="out" aria-live="polite"></section>
<script>
document.getElementById('ask').addEventListener('click', async () => {
  const q = document.getElementById('q').value.trim();
  const out = document.getElementById('out');
  if (!q) { out.textContent = 'Type a question first.'; return; }
  const r = await fetch('/api/ask', {method:'POST',
    headers:{'Content-Type':'application/json'},
    body: JSON.stringify({question:q})});
  const d = await r.json();
  out.replaceChildren();
  const p = document.createElement('p');
  p.textContent = d.text || d.error || 'No answer.';
  if (d.confident === false) p.className = 'refused';
  out.appendChild(p);
  (d.citations || []).forEach((c, i) => {
    const s = document.createElement('p'); s.className = 'cite';
    s.textContent = '[' + (i+1) + '] ' + c.source + ' - ' + c.heading +
      ' (' + c.chunk_id + ', score ' + Number(c.score).toFixed(2) + ')';
    out.appendChild(s);
  });
});
</script></body></html>"""


def answer_payload(qa, payload):
    """Pure request logic, unit-testable without a socket."""
    if not isinstance(payload, dict):
        return 400, {"error": "JSON object expected"}
    question = str(payload.get("question", "")).strip()
    if not question:
        return 400, {"error": "question must not be empty"}
    answer = qa.ask(question)
    return 200, {
        "question": question,
        "text": answer.text,
        "confident": bool(answer.confident),
        "citations": [
            {"source": c.source, "heading": c.heading,
             "chunk_id": c.chunk_id, "score": c.score}
            for c in answer.citations
        ],
    }


def make_handler(qa):
    class Handler(BaseHTTPRequestHandler):
        def _send(self, status, body, content_type):
            data = body.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path == "/":
                self._send(200, PAGE, "text/html; charset=utf-8")
            elif self.path == "/api/health":
                self._send(200, json.dumps({"status": "ok"}), "application/json")
            else:
                self._send(404, json.dumps({"error": "not found"}), "application/json")

        def do_POST(self):
            if self.path != "/api/ask":
                self._send(404, json.dumps({"error": "not found"}), "application/json")
                return
            length = int(self.headers.get("Content-Length") or 0)
            if length <= 0 or length > MAX_BODY:
                self._send(413, json.dumps({"error": "body size not accepted"}),
                           "application/json")
                return
            try:
                payload = json.loads(self.rfile.read(length).decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                self._send(400, json.dumps({"error": "invalid JSON"}),
                           "application/json")
                return
            status, result = answer_payload(qa, payload)
            self._send(status, json.dumps(result, ensure_ascii=False),
                       "application/json; charset=utf-8")

        def log_message(self, *args):
            pass

    return Handler


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", action="append", default=[],
                        help="lecture .txt/.md file to ingest (repeatable)")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)
    qa = LectureQA()
    for path in args.file or ["data/sample_lecture.txt"]:
        print(f"ingested {qa.ingest_file(path)} chunks from {html.escape(path)}")
    server = ThreadingHTTPServer((args.host, args.port), make_handler(qa))
    print(f"Serving on http://{args.host}:{args.port}/ (Ctrl+C to stop)")
    server.serve_forever()


if __name__ == "__main__":
    main()
