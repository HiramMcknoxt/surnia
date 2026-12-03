# SPEC — SURNIA Mobile, Round 9: hit images, Mode A / Mode B capture, End Patrol + dock sync

Written Dec 1, 2026, coordinator. **Status: SPEC ONLY.** Nothing in
this document is built. The build is gated on Corey's on-device test
of Round 8 (cluster voting) on the Galaxy A16 — the voting engine is
the hit-decision point this round builds around, and it does not get
a second story stacked on it until the first one has fired on real
hardware in Corey's hands. If Corey waives the gate, the build
sequence in §10 still holds.

Direction of record: Corey, Nov 30, 2026 (~23:31 CT), after
exporting a shift file to Downloads and thinking through the dock:
keep the voting method; spec the difference between **(A)** the
voting hotlist check — *is this plate an instance on the existing
list* — and **(B)** full read capture — *this was a plate read,
here's what it looked like, and here's what it said* (a stored read
WITH its plate image). His market read, recorded as product fact:
most customers want neither; Mode A is the better default product;
Mode B exists to be deliverable when a customer requires it. In
**both** modes, a registered HIT stores a picture of the plate with
the hit record. Base of record: `SPEC.md` (v1 PoC), `UX-VISION.md`
(two-device patrol UX), `TRANSFER-DESIGN.md`, the tiered
judicial-authorization sponsor draft of Nov 19, 2026, and the
Round-8 source as it stands tonight (`app-src/`, cited by file
throughout). Where this spec and SPEC.md disagree, this spec governs
for Round 9 scope; everything it does not mention stands as built.

## 0. What does not change

- **Voting is the hit decision.** 3 votes, edit-distance-≤1
  clustering, 2,500 ms rolling window, 10,000 ms per-cluster
  cooldown, winning form = most frequent exact form in-window with
  the existing tiebreaks (`VoteEngine`/`VoteGate`, Core.kt). No
  threshold moves in this round. A single read never fires a hit.
- **No INTERNET permission.** The manifest carries CAMERA, VIBRATE,
  and location only, and Round 9 adds none. Reads and images never
  travel over the air from the app — no new transmit path of any
  kind is designed here, for reads or for images.
- **Bluetooth stays lists-in only** (SPEC §3A), signature-verified.
  Nothing in this round gives Bluetooth, or any radio, a reads-out
  path.
- **OCR engine unchanged:** Tesseract via tess-two, on-device, no
  cloud (SPEC §2). One correction to a claim that has circulated in
  briefs for this round: the Mobile app does **not** use ML Kit and
  never has — ML Kit is the *separate* `surnia-ocr-test` app's
  engine. Every design decision below is made against the Tesseract
  pipeline as it actually stands in `Ocr.kt`.
- **Reads stay encrypted at rest** (AES-GCM, key in Android
  Keystore), retention stays 14 days default / 150 hard cap
  (Ark. Code §§ 12-12-1801–1808, computed from capture time),
  storage cap stays 5,000 records default, hits are never
  auto-purged. Images inherit every one of these rules (§3.4).

## 1. The two modes at a glance

| | **Mode A — Hotlist-only** (default) | **Mode B — Read capture** (configured) |
|---|---|---|
| Question answered | Is this plate on the loaded list? | What plates were read, and what did they look like? |
| Hit decision | Cluster voting against the list (unchanged) | Identical — voting is mode-independent |
| Images | **Hit images only** (§3) | Hit images **plus an image for every stored read** (§5) |
| Non-hit reads | Text records as today: bounded retention, auto-purge, cap | Text record + image, under the same retention **plus** a byte cap (§5.3) |
| Enablement | Factory state; nothing to turn on | Settings switch, default OFF, gated on a recorded agency attestation (§5.1) |
| Export | §5 JSON + hit images (§6) | §5 JSON + all read images + attestation block (§6) |
| Governance | Tier 1/2 territory (Nov 19 draft): alerts and contemporaneous queries need no prior authorization | Creates the corpus Tier 3 governs: historical searches require prior warrant/court order (§5.4) |

Mode B is **a policy switch on the same machinery, not a different
app**: same funnel, same voter, same store, same export shape with
more in it. A unit is in exactly one mode at a time; the mode in
force at a read's capture time is stamped on that read's image
record (§3.3), and an export reports every mode present in it (§6).

## 2. What the pipeline actually offers today (source facts)

The hit-image design is constrained by four facts from the Round-8
source. They are stated here so nobody designs against an imagined
pipeline:

1. **`OcrResult` carries no geometry.** `TesseractOcrEngine.recognize()`
   (Ocr.kt) returns text, extracted plate, mean confidence, latency.
   It calls `setImage` / `utF8Text` / `meanConfidence` and nothing
   else. **No bounding boxes are extracted anywhere in the app** —
   not for words, not for the plate.
2. **Frames are dropped after OCR.** The camera path
   (`MainActivity.analyzeFrame`) converts the `ImageProxy` to a
   `Bitmap` (`toBitmapCompat`: NV21 → JPEG q80 → decode → rotate
   upright), hands it to `recognize()`, and retains nothing. The
   voter's `VoteRead` is (candidate, confidence, timestampMs) — by
   the time a cluster wins, the bitmaps of all three voting reads,
   including the winner's, are gone. **Hit images therefore require
   a new retention step in the funnel (§3.1); they cannot be
   recovered from any existing structure.**
3. **Stored frames inherit the analysis path's quality ceiling.**
   The bitmap that reaches OCR has already survived a JPEG-q80
   round-trip, at `ImageAnalysis`'s default target resolution
   (the builder sets none; 640×480 class). A hit image saved from
   this path is a 640×480-class JPEG of the plate scene — good
   enough for the in-car verification zoom's purpose (a human
   confirming *this plate, this car*), not an evidentiary
   photograph. Raising analysis resolution or quality is an OCR
   latency trade on Go-class hardware and is **not** taken silently
   in this round; §10 step 0 measures it.
4. **Word boxes are an unproven spike, not a foundation.**
   tess-two's `TessBaseAPI` exposes word-level box surfaces
   (`getWords()` / result-iterator) in the library, but this app has
   never called them, and the bundled engine is the 3.05 **legacy**
   engine whose line-finder behaviour is already documented in
   Ocr.kt as fragile (the FedFrames state-line defect). Plate-region
   cropping is therefore designed as a **Phase-2 enhancement gated
   on a measurement** (§10 step 0), and everything in §§3–6 is
   specified to work with **full frames** if the spike fails. No
   part of Round 9 blocks on cropping.

## 3. Hit image capture (both modes)

### 3.1 The frame buffer

A new pure class in Core.kt, `HitFrameBuffer`, holds the frames of
recent candidate-producing reads so a winning cluster still has its
frames when it fires:

- The funnel (`MainActivity.onOcrResult`) is the only writer. When
  a live read has a non-empty plausible candidate, `analyzeFrame`
  passes the frame's JPEG bytes (re-encoded once from the analysis
  bitmap at q85) alongside the `OcrResult`; the funnel registers
  them in the buffer keyed by the **same `timestampMs` it feeds the
  `VoteEngine`**, together with the candidate string and confidence.
  Demo fed frames register the same way, with source `fed_frame`.
- The buffer holds **compressed bytes, never `Bitmap` objects**:
  at the §2.3 planning size (~90 KB per 640×480 JPEG) a 16-entry
  cap costs ≤ ~1.5 MB of heap — survivable on the 2 GB design
  point. Eviction: entries older than `windowMs + 1,500 ms` margin,
  or beyond the 16-entry cap, oldest first. Eviction runs on every
  registration.
- Skew honesty: the buffer key is the funnel's result-time clock,
  not the frame's capture instant (OCR latency sits between them).
  For choosing *which frame best shows the plate* this is
  immaterial, and the spec does not pretend otherwise.

### 3.2 Choosing the best frame

On a `VoteHit`, the funnel selects from buffer entries inside the
winning window whose candidate is a form of the winning cluster
(edit distance ≤ 1 of the winning plate — the same relation the
voter uses; `VoteEngine.editDistance` is already public). The
selection rule is a pure function (`FrameSelection.best`), in
priority order:

1. **Highest OCR confidence** — with this engine, mean confidence is
   the only sharpness/legibility proxy the pipeline produces (§2.1);
   the spec names it as a proxy, not a measurement of focus.
2. Tie → the entry whose candidate **equals the winning form**.
3. Tie → the **latest** timestamp.

If no buffer entry survives for the window (eviction race, engine
restart), the hit record stands without an image and the export
manifest says so (§6.2) — a missing image degrades the record, it
never blocks or un-fires a hit. A demo hit attaches its fed frame:
the demo thereby proves the whole image path — buffer, store,
export, verify — end to end, with the image's source field saying
`fed_frame` so it can never be mistaken for a camera capture.

### 3.3 The image store

Images live beside the read store, under the same rules:

- **Files:** `filesDir/images/<eventId>.img` — raw bytes of
  `12-byte IV ‖ AES-GCM ciphertext` of the JPEG, encrypted with the
  ReadStore's Keystore key (the builder factors key access so
  `ReadStore` and the new `ImageStore` share it; no second key, no
  plaintext image ever written to disk). The link to the read is
  the **`eventId` itself** — `ReadRecord` gains no field, and the
  §4/§5 read shape is untouched.
- **Index:** `filesDir/image_index.enc`, encrypted exactly as
  `reads.enc` is (Base64 of IV‖ciphertext over a JSON array). One
  entry per image ever captured: `{event_id, sha256, bytes, kind:
  "hit" | "read", source: "camera" | "fed_frame", mode: "A" | "B",
  ts, state: "present" | "purged" | "not_retained"}`. The `sha256`
  is over the **plaintext JPEG**, computed **at capture, whether or
  not the bytes are kept** — so the custody hash of an image
  survives its own deletion (§5.3), and an export can prove what an
  image *was* without still holding it.
- **Load integrity:** the index gets the ReadStore's D3 treatment —
  an unreadable index is a visible error state, preserved under a
  quarantine name before anything overwrites it, never a silent
  empty index (`StoreIntegrity` applies unchanged).

### 3.4 Retention, purge, and wipe apply to images

- A read's image dies with its read: retention purge and storage-
  cap purge (§3.5/§4 rules, unchanged) delete the image file and
  drop nothing from the index — the entry's state flips to
  `purged`, hash retained.
- **Hits are never auto-purged, and neither are hit images.** The
  byte cap in §5.3 binds Mode B *read* images only; hit images are
  exempt (planning worst case ≈ 50 hits × ~90 KB ≈ 4.5 MB per
  shift — a non-issue, stated so nobody "fixes" it).
- Wipe (§6.3) removes image files for exactly the wiped eventIds
  and removes their index entries; the export file the agency holds
  keeps the per-image hashes (§6.2).

### 3.5 What the hit image is for

Two consumers, both already designed elsewhere: the **portrait
review / tablet verification zoom** (UX-VISION.md — the officer
compares the crop of what the camera saw against the hotlist entry,
in the car, with their own eyes) and the **custody record** (the
export bundle, §6). Round 9 builds the phone-side capture and
storage; the phone↔tablet hit-push payload (whether the image
crosses the local link) remains the open question UX-VISION.md
already carries — this spec does not settle it (see §9).

## 4. Mode A — Hotlist-only (the default product)

Mode A is the app as it stands after Round 8, plus §3:

- Voting checks each winning cluster against the loaded list. That
  is the whole product question: *an instance on the list, or not.*
- No image is captured for any non-hit read. Non-hit reads are text
  records under today's rules — 14-day default retention from
  capture, 5,000-record cap, oldest-non-hit-first purge.
- Every hit carries its §3 image.
- **Export in Mode A** (§6): the §5 JSON exactly as today, plus the
  bundle's hit images and their manifest entries. A Mode A export
  contains no image of any plate that did not hit. That sentence is
  the product's privacy posture in one line, and it is the default
  because Corey judged it the better product: the phone can prove
  what it hit and shows nothing about anyone else.

## 5. Mode B — Read capture (agency-configured)

### 5.1 Enablement: off by default, attestation-gated

Mode B turns on in Settings, and only this way:

- The **Read capture (Mode B)** switch defaults OFF and is disabled
  in demo mode — an attestation is a real agency's act, and the demo
  never performs one.
- Turning it on opens an **attestation form**: agency name;
  authorizing official (name + title); authority reference
  (policy / order / MOU number, free text); date (prefilled,
  editable); and an affirmative statement the installer must
  confirm, whose working text is:

  > *This agency authorizes SURNIA Mobile read capture (Mode B) on
  > this unit. Captured reads and images are agency records.
  > Historical searches of captured reads are governed by the
  > agency's judicial-authorization policy.*

  The wording is **placeholder pending agency counsel** (§9) — the
  mechanism is specced, the legal sentence is not Vesper's to
  finalize.
- The completed attestation is stored in `SettingsStore` **and**
  appended to an on-device `attestation_log.jsonl` that survives
  like the offload log does: enable and disable events, each with
  time, agency, official, and reference. Turning Mode B off stops
  new read-image capture immediately; images already captured stay
  under §5.3's rules until they purge or offload — switching modes
  never retroactively deletes evidence or retroactively creates it.
- Validation is a pure function (`AttestationGate`): Mode B cannot
  be in force with any field blank. This is JVM-tested (§10).

### 5.2 Capture

In Mode B, every read the funnel records also registers its frame
(§3.1's buffer is reused; on the read's store, its best — only —
frame is persisted immediately rather than awaiting a vote). The
read's image entry is `kind: "read"`, `mode: "B"`. Hits in Mode B
behave exactly as in Mode A (image `kind: "hit"`), so a hit always
has its image by both paths and the manifest says which.

### 5.3 Storage math and purge tiers

Planning numbers, stated as estimates to be replaced by §10 step
0's measurements:

- Full frame (640×480-class JPEG): **~90 KB**. A crop, if §2.4's
  spike succeeds: **~20 KB** for a 160–320 px-wide plate region at
  q85.
- At the 5,000-record cap: crops ≈ **100 MB**; full frames ≈
  **450 MB** — beyond what the $25–$60 design-point phone can be
  asked to hold. **Conclusion the spec draws:** Mode B full-frame
  capture cannot run to the record cap; a byte cap is a Mode B
  requirement, not an ornament.
- New setting: **`image_cap_mb`, default 128, range 16–1024**,
  applying to Mode B read images only (§3.4). At planning sizes
  128 MB holds ~6,400 crops (the record cap binds first) or
  ~1,400 full frames (the byte cap binds first; crossover at
  ~26 KB/image).
- **Purge tiers, in order,** evaluated wherever
  `applyRetentionAndCap()` runs today (startup, Settings save, every
  read added):
  1. Retention-age purge of whole records (existing rule) — image
     dies with its record, index state → `purged`.
  2. Record-count cap (existing rule) — same.
  3. **Byte cap:** oldest non-hit **images** purge first — bytes
     freed, record kept, index state → `purged`, hash retained. A
     Mode B unit under byte pressure degrades to Mode-A-like text
     records for its oldest reads rather than refusing new reads.
  4. If a new Mode B image still cannot be stored (device full of
     unpurgeable hit images — pathological), the read is stored
     text-only and its index entry is born `not_retained`, hash
     computed and kept. Capture never silently pretends an image
     exists.
- The Reads screen gains an images line (count present, MB used) —
  storage honesty in the UI, same spirit as the existing counts.

### 5.4 The Tier 3 governance binding

Mode B is what makes historical search *possible*: a corpus of
plates, images, times, and units that someone can later query.
Corey's tiered judicial-authorization draft (Nov 19, 2026 — sponsor
draft only, not introduced or adopted) already decided what governs
that corpus, and this spec binds Mode B to it explicitly:

- **Tier 1** (hot-list alerts) and **Tier 2** (contemporaneous
  queries) need no prior authorization. Mode A lives entirely here.
- **Tier 3** — **historical searches of captured reads — requires a
  prior warrant or court order on probable cause**, with the
  draft's 48-hour emergency exception, two-key technical
  enforcement, and no-circumvention rule for outside data.
- The phone's part of that binding is what the phone can actually
  enforce, and it is specced here: the attestation gate (§5.1);
  `capture_mode` and the attestation block stamped into every
  export that contains Mode B data (§6.2), so the server side
  (Janus ingest — kit equipment, out of scope here) can refuse or
  flag unattested Mode B data; a hash on every image at capture, so
  any image later produced from the corpus is checkable against
  its capture record; and **no search UI on the phone** — the phone
  is a capture device; searching happens server-side under the
  two-key rule or it does not happen.
- Stated plainly for the sales conversation Corey described: Mode B
  is deliverable *because* this binding exists. The capability and
  the governance ship together or neither ships.

## 6. Export v2: the bundle

### 6.1 Decision: ZIP with a manifest, not base64-in-JSON

Round 9's export is a **ZIP bundle**: `export.json` at the root,
`images/<eventId>.jpg` entries (decrypted plaintext JPEGs — the
bundle is the custody artifact that leaves the device by physical
offload, exactly as today's plaintext JSON export already does;
on-device files stay encrypted). Two alternatives were weighed and
rejected:

- **Base64 images inline in the JSON** inflates every image ~33%,
  makes one giant file whose single corruption fails everything,
  and forces image bytes into the read-record shape the Janus
  bridge consumes — the bridge would have to change to tolerate a
  field it does not use.
- **Loose companion files beside the JSON** (today's picker flow
  writes one file) breaks the one-file custody habit and lets the
  JSON and its images separate in transit.

The ZIP keeps §5's JSON byte-shape stable for the ingest bridge
(the bridge reads `export.json` and files images separately),
keeps images binary, and localizes corruption to a single image.

### 6.2 Manifest and verification

`export.json` is §5's shape with `version: 2` and three additions:

- `capture_modes`: the modes present in the export (e.g. `["A"]`,
  `["B"]`, or both across a mode change mid-retention-window).
- `attestation`: the §5.1 block, present iff any Mode B data is in
  the export.
- `images`: one entry per image-index record in scope —
  `{event_id, file: "images/<eventId>.jpg" | null, sha256, bytes,
  kind, source, mode, state}`. `file` is null and `bytes` 0 when
  state is `purged` / `not_retained`; the hash is always present.

`Exporter.verify` extends, it does not replace: the v1 checks
(re-parse, count, SHA-256 over the canonical reads array against
the store) run unchanged, then bundle checks run:

1. Every `present` manifest entry: the ZIP entry exists, its byte
   count matches, its SHA-256 matches.
2. Coverage: every hit read in the export has a `present` hit
   image (both modes); in an export containing Mode B reads, every
   read has a manifest entry (any state — absence of an entry is a
   failure; a `purged`/`not_retained` entry is a fact, not one).
3. Mode/attestation consistency: any `mode: "B"` entry ⇒
   `attestation` present.

### 6.3 Wipe

Unchanged in spirit, widened in scope: wipe is offered **only**
after the full bundle verification passes, deletes exactly the
exported reads **and their image files and index entries**, and
logs EXPORT / WIPE to the offload log as today. The per-image
hashes survive in the export the agency holds; the on-device index
forgets wiped eventIds entirely.

## 7. End Patrol

A new **End Patrol** action (Patrol screen and Offload screen),
backed by a pure `ShiftState` policy (open/closed, JVM-tested):

1. **Close:** tapping End Patrol (with a confirm) closes the shift:
   the analyzer's admission stops (the arbiter refuses new live
   offers; the funnel drops late results) and the patrol UI shows
   the shift as closed. No read is recorded after close.
2. **Auto-export:** the existing export → verify flow (§6) runs
   automatically — no picker — to a **fixed destination**:
   `Downloads/SurniaExports/` via MediaStore (no storage permission
   on API 29+; if the build's minSdk work in §10 step 0 lands below
   29, the fallback is a provisioning-time SAF tree URI with
   persisted permission — the builder reports which shipped).
   Filename: `surnia-export-<unitId>-<yyyyMMdd-HHmmss>.zip`.
3. **Ready state:** on verified success the app records
   `last_export_ready` (filename + hash + time), logs the EXPORT
   event to the offload log as today, and shows "Shift closed —
   export verified, ready for dock pickup." On verification failure
   it says so in the same words the manual flow uses and offers no
   wipe. The manual picker export (§3.4 of SPEC.md) remains
   available and unchanged; End Patrol is the one-tap path to a
   known folder, not a replacement custody flow.
4. Reopening patrol (next shift) is a fresh tap on Patrol; the
   ready flag clears on the next verified export or next wipe.

Corey found tonight's manual export in Downloads; End Patrol makes
that landing spot a guarantee instead of a picker default.

## 8. Dock sync (off-app)

The dock is **not in the app** and adds no app permission. It is a
puller — `dock/dock_pull.py`, built in §10 step 4 — run on Vesper's
VM or on Minerva under a timer (15-minute interval suggested), that
treats the phone as what Variant B says it is: a sealed edge node
the home base comes to.

**Transport.** The phone, home on Wi-Fi with Termux alive, is on
the tailnet as `coreys-a16` ([redacted — test device address]), sshd on port 8022,
key-only — the recipe in `~/TOOLS.md` (from the VM: the CONNECT
forwarder to local port 10023; from Minerva, which is itself on the
tailnet: direct). Corey sketched a Bluetooth-to-a-PC relay for this
leg; the spec keeps his architecture and changes the transport,
for three stated reasons: Bluetooth OBEX moves files at rates that
make a ~100 MB Mode B bundle a many-minutes-to-hours transfer that
commonly stalls; stock PCs do not relay Bluetooth-received files
anywhere automatically — a human picks a folder, which breaks the
zero-touch overnight pull; and the tailnet path already exists,
is encrypted, and is proven against this exact phone. Bluetooth
keeps its §3A job (lists in, in the car) and gains no second one.

**Pull cycle:**

1. Probe: SSH (BatchMode, short connect timeout). Phone absent,
   asleep, or Termux down is the **normal** overnight state, not an
   error: log `not_seen` and exit 0.
2. List `~/storage/downloads/SurniaExports/` on the phone (Termux's
   storage symlink; the puller checks both `Download/` and
   `Downloads/` spellings once and remembers which exists) for
   `*.zip` not in its ledger (`dock/ledger.jsonl`, keyed by
   filename + size).
3. SCP each candidate to a staging dir; verify size, then run the
   §6.2 verification standalone (parse `export.json`, recompute the
   reads hash, check every present image's bytes + SHA-256 and the
   coverage rules). The verifier shares the *format*, not the
   Kotlin code.
4. On pass: file the bundle under
   `~/workspace/noctua-1.0/offloads/<unit_id>/<yyyy-mm-dd>/`, append
   `dock/dock_log.jsonl` (`{time, file, unit_id, reads, hits,
   sha256, verified: true}`), and record the ledger entry. On fail:
   quarantine folder, `verified: false` in the log, nothing filed
   as good. **The puller never writes to or deletes anything on the
   phone — it has no delete path in v1, by design.**
5. **Wipe stays manual.** The officer wipes in the app (§6.3) after
   the dock's receipt is known out-of-band. Whether a dock-verified
   pickup may ever signal the phone to enable its wipe — a return
   channel this architecture deliberately does not have — is
   Corey's decision (§9), and v1's default is **no**: no auto-wipe,
   no remote wipe, no wipe reminder pushed to the phone.

## 9. Open questions for Corey

1. **Hit images in Mode A: default ON?** This spec designs them ON
   (they are the verification zoom's picture and the hit's custody
   evidence, and hits are the one thing the product already keeps
   forever). If a customer posture wants a hit to be text-only,
   that is a Settings switch — say the word and it is specced as
   one; the default is the decision.
2. **Attestation wording and signer.** §5.1's statement is
   placeholder. Whose counsel finalizes it, and who may sign — the
   agency head, or a designee named in the authority reference?
3. **Dock-verified wipe.** May a confirmed dock pickup ever enable
   (never execute) the in-app wipe remotely? Default: no return
   channel exists. Reversing that is an architecture change, not a
   setting.
4. **Mode B image shape if the §2.4 spike fails:** full frames
   under the byte cap (this spec's fallback — wider capture,
   bystanders and passengers in frame) vs. Mode B waits for a
   crop-capable engine. A risk posture call, not an engineering
   one.
5. **Tablet hit-push payload** (carried over from UX-VISION.md):
   does the plate image cross the local phone→tablet link on a hit,
   or does the tablet show text until the officer picks up the
   phone? Round 9 captures the image either way; the crossing is
   the two-device round's decision.

## 10. Build sequence and test plan

**Gate:** Corey's Round 8 on-device test passes (or he waives it in
words). Steps land in order; each is independently shippable and
leaves the app working.

- **Step 0 — Measurements and spikes (report before building).**
  (a) tess-two word-box spike: does the bundled engine's
  `getWords()`/result-iterator return usable plate-region boxes on
  real A16 frames, at what added latency? Decides crop vs.
  full-frame for Mode B (§2.4, §9.4). (b) Real JPEG sizes: frames
  and (if available) crops from Corey's actual patrol footage —
  replace §5.3's planning numbers. (c) Analysis-resolution cost:
  OCR latency at default vs. raised target resolution on the A16.
  (d) minSdk / MediaStore confirmation for §7's fixed folder.
- **Step 1 — Hit images (Mode A behaviour).** `HitFrameBuffer` +
  `FrameSelection` + `ImageStore` + funnel wiring; export v2 bundle
  + extended verify + image-aware wipe. This is the round's core.
- **Step 2 — End Patrol.** `ShiftState`, fixed-folder auto-export,
  ready state.
- **Step 3 — Mode B.** `AttestationGate`, Settings section +
  attestation log, per-read image capture, byte cap + purge tiers,
  Reads-screen image line, export mode/attestation stamping.
- **Step 4 — Dock puller.** `dock/dock_pull.py` + standalone bundle
  verifier + ledger/log, timer install on Minerva or the VM.

**JVM tests to add** (CoreTest.kt conventions; the existing 29
tests, including every voting test, must pass unmodified):

- `frameBufferEvictsByAgeAndCap` / `frameBufferKeysByFunnelTimestamp`
- `frameSelectionPicksHighestConfidenceInWindow`,
  `…BreaksTiesTowardWinningForm`, `…BreaksTiesTowardLatest`,
  `frameSelectionEmptyWhenWindowEvicted` (hit stands, no image)
- `imageIndexHashComputedEvenWhenNotRetained`
- `exportV2VerifyPassesWithImages`, `exportV2VerifyFailsOnTamperedImage`,
  `exportV2VerifyFailsOnMissingHitImage`,
  `exportV2VerifyAcceptsPurgedImageWithHash`,
  `exportV2ModeBRequiresAttestationBlock`
- `retentionPurgeDeletesImageWithRecord`,
  `byteCapPurgesOldestNonHitImagesBeforeRecords`,
  `byteCapNeverPurgesHitImages`
- `attestationGateRefusesBlankFields`, `modeBNeverInForceInDemo`
- `shiftCloseRefusesNewReads`, `endPatrolRequiresVerifiedExportForReadyState`
  (policy level; the MediaStore write itself is device-verified)

**On-device verification (A16), after the build:**

1. Round-8 flow unchanged: list load → patrol Corey's car → voted
   HIT fires → **the export bundle's hit image opens and shows the
   plate**; the portrait review zoom reads it.
2. End Patrol → bundle appears in `Downloads/SurniaExports/` with
   the specced filename; wipe offered only after its verification.
3. Mode B: enable with a test attestation → patrol → every stored
   read has an image in the bundle; disable → new reads are
   text-only again; attestation log shows both events.
4. Dock pull from the VM via the `~/TOOLS.md` recipe: bundle
   SCP'd, verified, filed, logged; phone contents untouched;
   in-app wipe then performed manually and confirmed against the
   filed bundle's hashes.
5. Regression sweep: demo mode end-to-end (fed-frame hit carries a
   `fed_frame` image), Bluetooth signed/tampered list behaviour,
   airplane-mode patrol — all as before.

**Done criteria:** steps 1–4 built in order behind the gate; JVM
suite green including the new tests; the five on-device checks
above run on the A16 with results in BUILD-REPORT.md, quoting
measured image sizes and latencies (§7 of SPEC.md: measure, don't
assert); anything short of that reported as the furthest honest
state, with the blocker named precisely.
