# Batch ingest from a Google Drive folder

![Google Drive batch ingest](https://img.shields.io/badge/Google%20Drive-batch%20ingest-4285F4?logo=googledrive&logoColor=white)

Lecture material often lives in a shared Google Drive folder. This project
does not call the Google Drive API and needs no credentials: export or
download the folder to your machine as plain-text (`.txt`) or Markdown
(`.md`) files, then ingest the whole batch into one index with
[`examples/drive_batch_ingest.py`](../examples/drive_batch_ingest.py).

## Steps

1. In Google Drive, download the lecture folder (or export each document
   as plain text / Markdown) and unzip it locally.
2. From the repository root, run:

   ```bash
   python3 examples/drive_batch_ingest.py path/to/exported_lectures
   ```

3. Optionally ask a question against the whole batch in the same run:

   ```bash
   python3 examples/drive_batch_ingest.py path/to/exported_lectures \
       "How does a random forest reduce variance?"
   ```

## What the batch run guarantees

- **Deterministic order.** Files are walked in sorted order, including
  sub-folders, so re-running the same export indexes the same batch.
- **Citations keep their source.** Each file is ingested under its own
  file name, so an answer's citations say which lecture file and heading
  each sentence came from.
- **Nothing is silently dropped.** Empty files are reported as skipped
  with a reason; files that are not `.txt`/`.md` are ignored by design
  and should be exported to text first.
- **Honest refusal still applies.** A question the batch does not cover
  returns the usual low-confidence refusal instead of a guessed answer;
  add the relevant lecture to the folder and re-run.
- **Offline and dependency-free.** The batch path uses only the Python
  standard library and the existing `LectureQA.ingest_text` API — no
  network, no API key, no Drive token.

## Notes

- PDF, DOCX, and slide decks must be exported to `.txt`/`.md` before
  ingest; the core intentionally does not parse binary formats.
- Re-running the example builds a fresh in-memory index each time. For a
  saved index, combine this batch walk with the persistent-index example.
