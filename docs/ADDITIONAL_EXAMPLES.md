# Additional examples

Two runnable examples that build on the existing public API without
changing the core engine:

| Example | What it shows |
|---|---|
| [`examples/exam_review.py`](../examples/exam_review.py) | Ask a batch of review questions, keep cited answers, and list refused questions as material gaps |
| [`examples/citation_audit.py`](../examples/citation_audit.py) | Verify that every citation resolves to an indexed chunk with matching source, heading, excerpt, and answer marker |

Run them from the repository root:

```bash
python3 examples/exam_review.py
python3 examples/citation_audit.py
```

The project logo is available at [`assets/logo.svg`](../assets/logo.svg).
