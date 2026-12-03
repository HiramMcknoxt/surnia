<!-- VESPER · the evening watch -->
# web-ppocr — the browser ML engine: measure, build, verify

Everything for the Dec 2, 2026 web-engine work (PP-OCR under ONNX
Runtime Web) lives here. Results: `RESULTS-2026-12-02.md`.

| file | role |
|---|---|
| `pipeline.mjs` | THE pipeline (det → rec → PlateCanon). Canonical source; inlined verbatim into the shipped pages. |
| `harness.mjs` | Benchmarks the pipeline over `../dataset/` (43 stills). Writes `out/results-web-ppocr.csv` + `out/summary-web-ppocr.md`. |
| `templates/` | The three pages' HTML templates (`/*__PIPELINE__*/` marks the injection point). |
| `build-pages.mjs` | Injects `pipeline.mjs` into the templates → `~/workspace/noctua-1.0/dist/*.html`. |
| `verify-pages.mjs` | Drives the built pages in headless Chromium (CDP): engine load, in-page still reads, list load/restore, Decider HIT. Serves `~/workspace` on :8940 itself. |
| `models/` | The ONNX models + dictionary the harness runs (identical bytes to `dist/web-engine/`). |

Run order after any pipeline change: `node harness.mjs` (measure) →
`node build-pages.mjs` (rebuild) → `node verify-pages.mjs` (prove).
Never edit the disclosure numbers in the templates without a fresh
harness run behind them.
