<!-- VESPER · the evening watch -->
# BUILD NOTES — SURNIA web builds (Dec 2, 2026)

Three single-file HTML builds sharing ONE measured pipeline:

| file | what it is |
|---|---|
| `surnia-mobile-web.html` (32,273 B) | SURNIA Mobile, web sibling: hot-list load (app parser + persistence/restore), PATROL ON/OFF (starts OFF), Decider, reads/stored counters, export |
| `surnia-kincade-tester.html` (26,742 B) | Kincade demo, rebuilt on the new engine; single demo target persisted on-device |
| `surnia-ocr-tester-web.html` (26,400 B) | Field-kit OCR tester: camera + still-photo analysis, per-frame instrumentation, session JSON export |

## Engine

- **PP-OCR via ONNX Runtime Web 1.20.1** (WASM, single-threaded as
  configured in the pages): detection `ppocr-det.onnx` =
  `ch_PP-OCRv4_det_infer.onnx` (PP-OCRv4 mobile), recognition
  `ppocr-rec-en.onnx` = `en_PP-OCRv3_rec_infer.onnx` (PP-OCRv3
  English), dictionary `en_dict.txt` (95 chars). Assets in
  `web-engine/` alongside `ort.wasm.min.js` and the WASM binaries.
- **Provenance / license:** models from HuggingFace `SWHL/RapidOCR`
  (the RapidOCR project's model mirror), dictionary from the
  PaddleOCR repo; PaddleOCR models and ONNX Runtime are Apache-2.0.
  SHA-256 (as shipped):
  - `ppocr-det.onnx` d2a7720d45a54257208b1e13e36a8479894cb74155a5efe29462512d42f49da9
  - `ppocr-rec-en.onnx` ef7abd8bd3629ae57ea2c28b425c1bd258a871b93fd2fe7c433946ade9b5d9ea
  - `ort.wasm.min.js` e66568724f8848e57cc2a56e4bea3a5b86ce3ff81b2da11eac8ed7ab02b27bd4
- **Pipeline:** frame → cap long side at 1,280 px (mirrors the app's
  FramePrep `MAX_OCR_WIDTH`) → PP-OCR detection → per-region
  recognition → the app's PlateCanon candidate gate → Decider
  (HIT = 2 exact reads within 5 s; look-alikes shown, never alerted).
  FrameLight dark-frame skip (brightest-block < 24) as in the app.
  One named simplification vs desktop PaddleOCR: the detector's
  polygon unclip is approximated with axis-aligned component boxes
  expanded by the DB area/perimeter distance. No angle classifier —
  frames enter upright, as in the app.
- **Canonical source:** `~/workspace/surnia-ocr-test/eval-harness/web-ppocr/pipeline.mjs`,
  inlined verbatim into each page by `build-pages.mjs` in that folder
  (templates there too). Rebuild = edit pipeline/templates, re-run it.

## Measured results (the disclosure text in the pages comes from these)

43 labeled A16 stills (21 × [demo plate 2], 20 × [demo plate 1], 2 unreadable),
scored with `benchmark.py`'s conventions (harness:
`eval-harness/web-ppocr/harness.mjs`, same runtime + models):

- PP-OCR web: **11/43 exact (25.6%)**, 11/41 readable (26.8%),
  char-acc 0.512 — [demo plate 1] 7/20, [demo plate 2] 4/21.
- Exact plate among the Decider's candidates (the live pages' input):
  19/41 readable stills (46%).
- Tesseract, every variant tried: **0/43 exact**, char-acc 0.008.
- ML Kit (the APKs): no stills benchmark exists; Dec 1–2 field record
  = every exact read came from ML Kit. It remains the reference
  engine. Full write-up: `eval-harness/web-ppocr/RESULTS-2026-12-02.md`.
- Browser verification: `verify-pages.mjs` — 17/17 checks PASS in
  headless Chromium against these dist files (engine load ×3, exact
  still reads in-page, list load/restore, Decider HIT, patrol flow).

## Serving requirement

Serve the `dist/` folder over HTTP(S) (any static host) — the pages
fetch `web-engine/` relatively and the WASM glue loads as a module,
which needs an absolute URL (the pages compute it from their own
address). Opening by double-click (`file://`) may fail to load the
engine in some browsers; the labeled Tesseract fallback is then the
only path, by design and disclosed on the page.

## Known limits

- **Camera:** `getUserMedia` grants what it grants — no CameraX
  resolution selector, no programmatic 2× zoom, no exposure/focus
  control. The app sees better frames; expect the web lane to need
  closer, steadier plates.
- **Speed:** WASM OCR is far slower than the app's native ML Kit
  (the Node harness averaged ~2 s/still on a throttled VM; no phone
  frame-rate is claimed). The patrol loop analyzes frames serially.
- **iOS Safari:** requires a secure context and the tab frontmost;
  no `navigator.vibrate` (hit feedback is visual); browser storage
  (the Mobile page's reads/list) is evictable — export matters.
- **Mobile web storage:** reads are stored UNENCRYPTED in browser
  local storage (the APK encrypts under a device key) — named on the
  page. Demo/backup lane only; production stays the offline APK.
- **First load cost:** ~14 MB of models + ~11 MB of WASM runtime are
  fetched from `web-engine/` on first use (the JSEP WASM pair in that
  folder is unused by these pages and kept only so the runtime's
  module resolution never misses a file).
