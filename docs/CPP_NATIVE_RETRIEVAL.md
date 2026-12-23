# Native C++ retrieval example

<img src="https://cdn.simpleicons.org/cplusplus" width="28" alt="C++">
<img src="https://cdn.simpleicons.org/cmake" width="28" alt="CMake">

A small, dependency-free C++17 companion to the Python core: the same
retrieval contract (TF-IDF + cosine ranking, chunk ids and scores on every
hit, refusal below `min_score = 0.08`) implemented with the standard
library only, for native/embedded contexts where a Python runtime is not
available. It is an example, not a replacement: the Python package remains
the supported path, including Arabic lecture material.

## Layout

- `examples/cpp/tfidf.hpp` — header-only tokenizer + `TfidfIndex`
  (`add_chunk`, `search(query, min_score, top_k)`).
- `examples/cpp/main.cpp` — demo CLI over synthetic chunks, or over text
  files passed as arguments (one chunk per file).
- `examples/cpp/CMakeLists.txt` — builds the demo and the test.
- `tests/cpp/test_tfidf.cpp` — tokenizer, ranking, and refusal assertions.

## Build and run

```bash
cmake -S examples/cpp -B build/cpp
cmake --build build/cpp
./build/cpp/tfidf_retrieval
./build/cpp/tfidf_retrieval "what is a hash table" notes1.txt notes2.txt
ctest --test-dir build/cpp --output-on-failure
```

Output lines cite their source chunk, e.g.
`[chunk 0 score 0.234] Gradient descent minimizes ...`. When no chunk
reaches the threshold the program prints a refusal instead of guessing —
the same abstention behaviour measured in `docs/EVALUATION.md`.

## Honest limits

- Tokenization is ASCII alphanumeric only: Arabic text, diacritics, and
  stemming are handled by the Python core, not here.
- The index is rebuilt per process and held in memory; there is no
  persistence, no heading-aware chunking, and no answer assembly.
- No speed or accuracy number is claimed. Measure on labelled questions
  (see `docs/EVALUATION.md`) before reporting any metric.
