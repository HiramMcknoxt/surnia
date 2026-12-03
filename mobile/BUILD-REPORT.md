<!-- VESPER · the evening watch -->
# BUILD-REPORT — SURNIA Mobile v1 proof-of-concept

Built Nov 28, 2026 (builder run). Spec: SPEC.md in this folder.

> **CORRECTION BANNER (QA-COUNCIL-2, Nov 29, 2026) — read before the
> original body below.** The original body's engine claims are
> superseded: the bundled OCR engine is **Tesseract 3.05 (legacy)**,
> not 4.1.1 — every place the original body says "Tesseract 4.1 /
> 4.1.1" for the app's engine (including "the same engine version
> tess-two ships in the APK") is wrong. The **869 ms / 30-30** numbers
> in the original body are standalone **Tesseract 4.1.1 CLI**
> measurements on the build host — a different engine — and do not
> describe the bundled engine, whose performance is measured nowhere
> yet. The first-build hash and test counts in the original body
> (e.g. `55b194b5…`, 12/12) are historical, not the current build.
> Corrections of record: the Fix Round 3 addendum and the
> QA-COUNCIL-2 addendum at the end of this report.

## Deliverable

- **APK:** `surnia-mobile-debug.apk` in this folder — 16 MB,
  SHA-256 `55b194b593d238e0f4082b0095706226859cb9ca060e4f8e6a58f640b1baea50`,
  debug-signed, signature verified with apksigner.
- **Package:** org.stoicopposition.surnia.mobile, minSdk 26, targetSdk 34.
- **Permissions (aapt-verified):** CAMERA, VIBRATE, ACCESS_COARSE_LOCATION.
  **No INTERNET permission. No Bluetooth permission** (see §3A status).
- **Source:** `app-src/` — Gradle project (settings.gradle, app module)
  plus `app-src/manual-build/` (the pipeline that actually produced
  this APK in the sandbox; see Deviations).

## What the app does (all per SPEC.md)

- **Patrol screen:** CameraX preview + on-device OCR (Tesseract 4.1 via
  tess-two, Apache-2.0; bundled tessdata_fast `eng.traineddata`);
  non-hit reads logged silently with a shift counter; full-screen red
  HIT indicator (plate in large type + list reason, vibrate, one tap
  dismisses). Fed-frame button runs bundled demo frames through the
  same OCR funnel (`onOcrResult`) as camera frames.
- **Hot list:** file-picker load of CSV/TSV; the column mapping
  (plate,state,reason,reference,expires — header-name or positional)
  lives in one place (`HotListLoader`); malformed rows counted and
  skipped; expired entries load, are reported, and never match;
  canonical matching (uppercase, strip spaces/hyphens). List screen
  shows source file, load time, staleness hours, and arrival path
  (dock load / Bluetooth push).
- **Reads:** stored encrypted at rest — AES-GCM, key in Android
  Keystore (`ReadStore`). Record shape per SPEC §4 including
  `sensor_class:"mobile"`, `unit_id`, `cam_ts`, `gps_ts` cross-check,
  `event_id` UUID, hit fields and `list_ref`.
- **Offload:** export one JSON file (SPEC §5 shape) via the system
  picker; the app then **re-reads the written file and verifies count
  + SHA-256 over the canonical reads array against the store**; only
  on a pass is "Wipe exported reads" enabled; wipe removes exactly the
  exported event_ids; the offload event (time, count, hash) is written
  to an on-device offload log that survives the wipe.
- **Settings (persisted):** unit id, agency label, list source note,
  retention days (default 14, hard cap 150, from capture time),
  storage cap with oldest-first purge of non-hits only, offload method
  label, demo mode toggle, and the §3A pinned verification key.
  Retention + cap purge run at startup; hits are never auto-purged.
- **Demo mode:** seeded list with **PLT 731** (Sample detective hotlist
  entry) + 3 more Sample plates (one expired); fed frames
  ZZQ 204 → PLT 731 → KRM 552; stage labels
  Unbox → Load list → Patrol → Hit → Dock → In the database shown in
  the header; demo location flavor S Pine St @ E Main St, Unit 12.

## §3A signed Bluetooth list intake — IMPLEMENTED (genuine)

- Envelope (one format, documented in `Intake.kt`): JSON
  `{format:"surnia-list-envelope", version:1, source, list_b64, sig_b64}`
  where the signature is **Ed25519 over the exact list bytes**.
- Verification: Bouncy Castle 1.78.1 Ed25519 (pure Java; java.security
  Ed25519 is unreliable below API 33) against the public key **pinned
  at provisioning in Settings**. Failure of any kind — unsigned,
  tampered, wrong key, malformed envelope, no key pinned — refuses the
  list, writes the refusal (time, claimed source, reason) to the
  on-device **intake log** (viewable in Settings), and keeps the
  previously loaded list in force. Nothing partially loads.
- `ListIntake.receive(...)` is the single code path: a real Bluetooth
  receiver calls it; the demo's simulated delivery calls it; a signed
  envelope picked through the dock file picker also routes through it.
  Plain (unsigned) dock files still load via the physical custody
  path, per SPEC §3A.
- Demo shows both halves genuinely: a demo keypair is generated
  on-device, its public key auto-pinned for the demo; "SIGNED demo
  list" is accepted; "TAMPERED list" (one plate changed after signing)
  is refused and logged. **The cryptography is never simulated.**
- **Not wired in v1:** the Bluetooth radio transport itself (RFCOMM
  receiver / pairing with the car's onboard computer). The intake +
  verification half is real and tested; the transport is simulated in
  the demo, exactly as SPEC §3A's honesty rule permits. There is NO
  Bluetooth (or any) transmit path for reads — none was built.

## Verification — which rung of the ladder

The sandbox has **no /dev/kvm** and the emulator was not attempted
(software emulation on a 1.5-vCPU throttled host with ~1 GB free RAM
was judged certain to fail; see builder-notes.md). Reached:

- **Rung (a) — APK builds and passes inspection: YES.** aapt badging
  + permissions + apksigner verify all pass (above).
- **Rung (b) — core logic proven by JVM tests: YES. 12/12 tests pass**
  (JUnit 4, run on the host JVM against the app's own Core.kt +
  Intake.kt):
  CoreTest (8): demo list loads w/ expired counted; PLT 731 canonical
  hit (incl. case/hyphen variants); expired never matches; malformed
  rows skipped not fatal; positional TSV mapping; export → verify →
  wipe round-trip (incl. count-mismatch must fail; Janus field shape);
  retention purges old non-hits only; storage cap purges oldest
  non-hits only.
  IntakeTest (4): signed list accepted; tampered list refused; wrong
  key refused; unsigned / unpinned / malformed refused.
- **Rung (c) — OCR measured on host, host-labeled: YES** (below).
- **Not reached:** emulator boot / on-device demo run. The demo flow
  (list load → fed-frame read → PLT 731 hit → export → verify → wipe)
  is proven at the logic level (rung b) and the OCR step is proven on
  the host against the same frames/engine data (rung c); the composed
  flow has NOT run on an Android runtime in this build. That is the
  furthest honest state.

## OCR numbers (HOST-MEASURED — rung c, read the label)

Method: Tesseract **4.1.1** (the same engine version tess-two ships
in the APK) run on the build host against host renders of the SAME
fed frames the demo uses (640×200 plate frames: ZZQ 204, PLT 731,
KRM 552), with the APK's bundled `eng.traineddata` (tessdata_fast),
PSM single-block and the app's character whitelist.

- **Accuracy: 3/3 plates read exactly** in single runs; **30/30** in
  the batch run. PLT 731 reads as "PLT 731" → canonical hit path.
- **Latency, process-per-call** (30 runs, includes process start +
  model load): median **1010 ms**, p90 3877 ms.
- **Latency, batch** (one init, 30 frames): **869 ms/frame** average,
  ≈ **59–69 sustained reads/minute**.
- **Host caveat, stated plainly:** the build host is a shared VM
  capped at 1.5 CPUs under heavy competing load — these numbers say
  the engine works and give an order of magnitude; they are NOT the
  constrained-emulator profile numbers SPEC §7 asks for, and NOT
  phone numbers. The app keeps the OCR engine initialized across
  frames, so on-device per-frame latency excludes model load.
  Emulator-profile and real-hardware numbers remain to be measured.

## Deviations from SPEC.md (and why)

1. **Manual build pipeline instead of Gradle.** The sandbox resets
   Gradle's client↔daemon socket on every route (single-use and
   persistent daemons alike; daemon starts, advertises, never
   receives the build). The APK was built with the same tools AGP
   drives — aapt2 → kotlinc → d8 → zipalign → apksigner — scripted at
   `app-src/manual-build/build-manual.sh`. The Gradle project files
   remain in-tree and are the build on a normal workstation.
   sdkmanager likewise could not tunnel the authenticated proxy; SDK
   components were fetched as zips with curl and laid out by hand.
2. **AppCompat dropped** (ComponentActivity + platform Material
   theme). Shrinks the dependency tree for the manual pipeline; no
   SPEC behavior depends on AppCompat.
3. **OCR library: tess-two 9.1.0** (Tesseract 4.1) instead of the
   adaptech tesseract4android port — the adaptech Maven coordinates
   404 on Maven Central (verified during the build). Same
   TessBaseAPI API, same open engine family, Apache-2.0.
4. **versionCode/versionName empty in aapt badging** — the manual
   aapt2 link does not inject them (they are set in app/build.gradle
   for the Gradle build). Cosmetic; noted, not hidden.
5. **Bluetooth transport not wired** (see §3A status) — intake and
   verification are real; delivery in the demo is simulated.

## Production work still owed (named, per SPEC §8)

Bluetooth RFCOMM receiver + pairing/provisioning flow with the car
computer; city-side list packaging/signing tool (kit equipment);
emulator-profile (§7) and real-hardware OCR measurement; key
attestation / MDM / tamper evidence; release signing; the server-side
Janus ingest bridge (kit equipment, not this app).

## Install

`adb install surnia-mobile-debug.apk` on any Android 8.0+ device, or
open the APK on-device and allow installs. Enable Demo mode in
Settings for the launch-table flow.


## Coordinator addendum — independent verification (Nov 29, 2026)

The coordinator re-ran the full pipeline from `run-next.sh` (manual
rebuild + JVM suite) rather than taking this report on faith:

- **Rebuild: succeeded.** **JUnit: OK (12 tests)** — CoreTest 8 +
  IntakeTest 4, re-run green by the coordinator.
- **Hash note, stated plainly:** the rebuilt APK's SHA-256 is
  `ed6da3a81d4133e8f646a99d39cc1ba5a57f8675731252c0fd13c4bc489af052`,
  which differs from the builder's originally delivered
  `55b194b5…` — debug APKs are not byte-reproducible (build/signing
  timestamps), and the file now in this folder is the
  coordinator-rebuilt one, from the same source through the same
  scripted pipeline, with the test suite green against it. The
  current file's hash is the one in this addendum.
- **aapt/apksigner (coordinator-run):** package
  `org.stoicopposition.surnia.mobile`, minSdk 26 / targetSdk 34,
  signature verifies; permissions are CAMERA, VIBRATE,
  ACCESS_COARSE_LOCATION — **no INTERNET, no BLUETOOTH**.
- The emulator/on-device rung remains NOT reached (no /dev/kvm,
  ~1 GB free RAM on this VM). Nothing in this addendum upgrades any
  claim above: the demo flow is proven at logic level (JVM suite) +
  host OCR step, not on an Android runtime. First pilot task stands.

## QA-COUNCIL-1 FIX ADDENDUM (Nov 29, 2026)

Code-fix seat for QA-COUNCIL-1, acting on code-audit/AUDIT.md defects
D1–D6 (+ security HOSTILE.md S-5, which is D2) and D8. Full per-defect
detail with test/probe output: `qa-council-1/code-fix/FIXES.md`.

- **D3 (Moderate) — FIXED.** `ReadStore.loadAll()` no longer swallows
  load/decrypt failures into a silent empty store. A failure records an
  explicit `loadError`, preserves the unreadable `reads.enc` under a
  distinct quarantine name (`reads.enc.corrupt-<millis>`) before any new
  store may be written, and blocks saving entirely (saveAll throws) if
  preservation fails. Decision logic lives in `StoreIntegrity`
  (Core.kt, JVM-tested); the failure is visible in the status header
  and as a red banner on the Reads screen, and a refused save surfaces
  as a toast in the OCR funnel. Runtime-only remainder: the actual
  Android Keystore decrypt-failure path cannot execute on this host
  (no Android runtime) — it is proven at the decision-logic level only.
- **D1 (Low) — FIXED.** `ListIntake.receive` now validates the envelope
  `version` against `SUPPORTED_VERSION = 1`; any other or missing
  version is refused with reason "unsupported envelope version: …",
  logged through the existing intake log like every other refusal.
  Audit probe P6 re-run: version:99 envelope now **refused** (was
  accepted). IntakeTest gained a regression test (99 / missing / 0
  refused, 1 accepted).
- **D2 + S-5 (Low) — FIXED.** `gps_ts` is now the genuine GPS fix time
  or JSON null — `gpsTime() ?: now` fallback removed. `skew_s` is now
  the real device-minus-GPS delta in whole seconds when a genuine fix
  exists, and JSON null otherwise — never a hardcoded 0. Janus shape
  preserved: Janus recomputes skew server-side from `cam_ts` and its
  `skew_s` column is nullable, so a null is accepted. JVM-tested
  (null case, +90 s, −7 s, export round-trip).
- **D4 (Low) — FIXED.** Offload log entries now carry an `event`
  field: `EXPORT` is logged in `doExport` when the export verifies,
  `WIPE` is logged in the wipe handler (previously the only entry,
  written at wipe time). SPEC §3.4 satisfied for both events.
- **D5 (Low) — FIXED.** The demo location line
  ("S Pine St @ E Main St · Unit 12") appears in the status header
  ONLY in demo mode. Normal mode shows the configured unit id (and
  agency if set) with no invented location.
- **D6 (Low) — FIXED.** `applyRetentionAndCap()` now also runs after
  every read added in `onOcrResult`, in addition to startup and
  Settings save.
- **D8 (Informational) — RESOLVED by this addendum.** The body text's
  `55b194b5…` hash above is stale (builder's original); the previous
  coordinator addendum's `ed6da3a8…` described the pre-fix rebuild.
  The current APK, rebuilt from the fixed source through the project
  pipeline, is: SHA-256
  `8a86e50c983dedb0cc18f4142c5758a69c8cbd8c1c00dc5cc5a15f665cb762e0`,
  size 16,644,481 bytes, debug-signed, `apksigner verify` passes
  (Signer: CN=Android Debug, O=SURNIA, C=US; cert SHA-256
  ccdea43395608c0fbfa9ca865f2ebeef65098158d37d21ace9d8ff27ff3aa680).
- **Suite: 16/16 green** (was 12): CoreTest 11 (8 original + honest-
  timestamp null case, real-skew case, StoreIntegrity case),
  IntakeTest 5 (4 original + version regression). Audit ExtraProbe
  re-run: all 11 probe lines match spec expectations, P6 flipped to
  refused.
- **Not fixed / not in scope:** D7 (Gradle divergence, informational),
  D9 (demo signer seed, disclosed demo design) — untouched, per brief.
  No behavior beyond D1–D6 was changed.
- **Still NOT verified (unchanged from prior addendum):** emulator /
  on-device run — no /dev/kvm on this host. The Android-runtime paths
  (ReadStore Keystore round-trip incl. the new quarantine rename,
  offload-log writes, header rendering) are source-reviewed and their
  decision/record logic is JVM-proven, but they have not executed on
  an Android runtime.

## CRASH-ON-LAUNCH — DIAGNOSIS + FIX ADDENDUM (Nov 29, 2026)

**The first runtime test found a real crash.** The QA-fixed APK
(`8a86e50c…`) was uploaded to Appetize.io and launched on a Pixel 7 /
Android 13 emulator: it installs, its icon appears, and tapping it
produces "SURNIA Mobile keeps stopping" immediately — never reaches
the first screen, no camera-permission prompt. Debug logs were off,
so no logcat was captured. Diagnosis and fix were worked from the
artifact and the source on this host (no Android runtime here).

### Diagnosis — PROVEN from the artifacts

**Cause: the manual build pipeline shipped an APK with no R classes
and no library resources, and `PreviewView` needs both.**

The chain, each link verified against the shipped `8a86e50c…` APK:

1. `classes.dex` (7,990 defined classes) defines
   `androidx/camera/view/PreviewView` but **zero R classes of any
   package** — `androidx/camera/view/R$styleable` is absent, along
   with all 14 R classes that dependency bytecode references
   (androidx.core's 11, activity's, savedstate's, lifecycle's).
2. `resources.arsc` contains exactly **1 resource** (the app's own
   `string/app_name`). No library resource was ever linked.
3. `PreviewView`'s constructor — all four constructors delegate to
   one — unconditionally executes
   `getstatic androidx/camera/view/R$styleable.PreviewView` and calls
   `obtainStyledAttributes` (javap-verified against the shipped
   camera-view classes.jar).
4. Startup path: `MainActivity.onCreate` → `showPatrol()` →
   `PreviewView(this)` → **`NoClassDefFoundError:
   androidx/camera/view/R$styleable`** → process dies inside
   `onCreate`, before the first frame is drawn and before the
   camera-permission launch at the end of `onCreate`. This predicts
   the Appetize evidence exactly (instant "keeps stopping", no
   screen, no permission prompt), on any device — the emulator was
   simply the first runtime to run it.

**Why the pipeline produced this:** two compounding skips, both in
`build-manual.sh` as originally written. (a) It extracted only
`classes.jar` + `jni` from each AAR — never merged AAR `res/` into
the aapt2 link, and never generated the per-library R classes AGP
generates from each AAR's `R.txt`. (b) Even the app's own
aapt2-generated `R.java` never became bytecode: raw `kotlinc` uses
`.java` sources for symbol resolution only and emits no class files
for them, and the pipeline had no `javac` step (verified: the last
build's `out/gen/…/R.java` exists and is listed in `sources.txt`,
but no `R.class` exists in `out/classes`).

**Other hypotheses checked and NOT supported:**
- *Native libraries / ABI:* all four ABIs are packaged, the x86_64
  `.so` files are valid x86-64 ELFs, `DT_NEEDED` entries are all
  system or sibling libraries, no TEXTREL. Not the cause. (One real
  softness found: the manifest set no `extractNativeLibs` and the
  `.so` files are stored compressed — hardened anyway, below.)
- *Keystore / Bouncy Castle / encrypted store at startup:* not on
  the path. `ReadStore.key()` is lazy and `reads.enc` doesn't exist
  on first launch; BC/Ed25519 runs only at list intake; CameraX's
  provider never initializes before the permission grant
  (`startCamera` returns early). `ComponentActivity` itself
  references no R (javap-verified).

### Fix (in `app-src`, pipeline rebuilt through `run-next.sh`)

1. **`build-manual.sh` — merge library resources + generate R.**
   Every AAR's `res/` is now aapt2-compiled and linked with the app's
   into one merged table (`--auto-add-overlay`,
   `--output-text-symbols`); new `gen_lib_r.py` generates each
   library's `R.java` in its own package from its `R.txt` mapped to
   the final merged IDs (failing the build if any symbol is
   missing); a new `javac` step emits bytecode for all generated
   `R.java` files (app + libraries) before d8; the dex step now
   zips `classes*.dex`, not just `classes.dex`.
2. **Manifest:** explicit `android:extractNativeLibs="true"`, so the
   compressed-`.so` question can never bite on any runtime.
3. **App hardening (second gun, same symptom class):** a native-load
   failure is an `Error` (`UnsatisfiedLinkError`), which the OCR
   engine's `catch (e: Exception)` could never catch — and an
   uncaught Error on the OCR background thread kills the process
   exactly the same way. `TesseractOcrEngine` construction is now
   contained by `catch (Throwable)` in `MainActivity`, and the
   engine's init catch is widened to `Throwable`. A dead OCR engine
   is now a degraded app, not a dead one.
4. **Regression check, wired into every build:** new
   `verify-apk.py`, run by `run-next.sh` between build and tests —
   asserts every R class referenced by dependency bytecode is
   defined in the dex and every library resource/styleable from the
   AARs' `R.txt` files is present. Against the crashed APK it FAILS
   with the full blast radius (14 missing R classes; 184 of 185
   library resources missing). Against the fixed APK it PASSES.
   (JVM tests structurally cannot see this defect class — they run
   against the jars, not the artifact — which is why it shipped;
   the artifact check is the test that was missing.)

### Rebuilt APK + re-verification

- **APK:** SHA-256
  `c66caf0d370d1cd3b7d6b34a0caa51d40d763e3cd7390712b7882c73acd347d3`,
  size **16,749,456 bytes**, debug-signed, `apksigner verify` passes
  (same debug cert, `ccdea433…`). Permissions unchanged: CAMERA,
  VIBRATE, ACCESS_COARSE_LOCATION — no INTERNET.
- **Dex:** 8,024 classes defined (was 7,990); `androidx/camera/view/
  R$styleable` and the app's own full `R` are now defined; resource
  table holds 179 resources (was 1), all 178 expected library
  resources present.
- **JUnit suite: OK (16 tests)** — re-run against the fixed source.
- **Confidence:** the cause is *proven* (deterministic path,
  bytecode-level evidence, artifact contents — not inference from
  the symptom). What remains unproven is only that no *second*
  runtime defect hides behind the first; that requires running it.

### Next runtime test — do this on the re-upload

Re-upload this APK to Appetize and launch it, this time with
**debug logs ON before tapping the icon** (Appetize: open the app's
page, start the session with debug log capture enabled, then launch;
afterward download the session log). Expected: patrol screen
appears, camera-permission prompt follows. If anything still dies,
the log's `FATAL EXCEPTION` / `AndroidRuntime` block names the
class — send that block back and it gets fixed from evidence, not
guesses. On a local device the equivalent is:
`adb logcat -c` then `adb logcat AndroidRuntime:E '*:S'` while
launching. `PHONE-TEST-PLAN.md` has been updated to this build's
hash; the old `8a86e50c…` file should not be tested again.

## FIX ROUND 2 — CLASS-CLOSURE ADDENDUM (Nov 29, 2026)

**The Round-1 fix was necessary and not sufficient: the rebuilt APK
(`c66caf0d…`) still crashed on launch.** The Appetize retest was run
with debug logs ON, and this time the logcat named the killer
verbatim:

```
java.lang.NoClassDefFoundError: Failed resolution of:
  Landroidx/collection/SimpleArrayMap;
  at androidx.core.app.ComponentActivity.<init>(ComponentActivity.java:56)
  at androidx.activity.ComponentActivity.<init>(ComponentActivity.java:263)
  at org.stoicopposition.surnia.mobile.MainActivity.<init>(MainActivity.kt:34)
  Caused by: java.lang.ClassNotFoundException:
  androidx.collection.SimpleArrayMap
```

### Reconciliation with Round 1 — stated plainly

Round 1's artifact facts stand: the original APK (`8a86e50c…`)
really did ship zero R classes and a 1-resource table, and
`PreviewView`'s constructor really does read `R$styleable`
unconditionally. But Round 1's claim to have found **the** crash
cause is hereby corrected. `MainActivity`'s constructor chain runs
before `onCreate`; `ComponentActivity.<init>` references
`SimpleArrayMap`; and `SimpleArrayMap` was missing from **both**
shipped dexes — in `8a86e50c…` necessarily, because
`deps/jar/collection.jar` was already the zero-class metadata file
when Round 1 built (verified by inspection at the start of this
round, before it was replaced; Round 1's fix touched resource/R
generation only, never `deps/`), so d8 had no `SimpleArrayMap` in
any input to dex. The class defect therefore fired strictly before
the R defect in both builds. The R defect was a second,
independently lethal defect on the same launch path — had execution
ever reached `showPatrol()`, `PreviewView` would have thrown there
(javap evidence, Round 1) — but neither runtime test ever got that
far. Round 1's "predicts the Appetize evidence exactly" was
overconfident: the class defect predicts the identical evidence
(instant death, no first screen, no permission prompt), and only
the Round-2 stack trace discriminates between the two. In
`c66caf0d…` the R defect no longer existed (Round 1's gate passed:
R classes defined, 179 resources) — the second crash is the class
defect alone. Both defects are now fixed, and both are gated.

### The whole defect, enumerated (step 1)

A full referenced-vs-defined class closure was computed over the
`c66caf0d…` dex with a purpose-built DEX parser (class defs,
field/method tables, prototypes, instruction type operands, catch
handler types, static-value type literals; bootclasspath =
android.jar ∪ android./java./javax./dalvik. prefixes). The parser
was itself validated to an exact standard before its output was
trusted: all 48,570 method instruction walks land precisely on
their instruction-stream ends, and zero out-of-range type indices
appear in any code/structural reference. (Two parser bugs were
found and fixed against the bytes during this work: index-typed
encoded values are little-endian fixed-width, not ULEB128; and a
catch-all address follows a catch handler whenever its size is
<= 0, not only when negative.)

**Result: 48 classes referenced by the dex were defined neither in
it nor in the bootclasspath**, in nine families:
`androidx.collection.*` (4: SimpleArrayMap, ArraySet,
LongSparseArray, LruCache), `kotlinx.coroutines.*` (18),
`androidx.camera.video.*` (14), `androidx.versionedparcelable.*`
(3), `androidx.lifecycle.{MediatorLiveData, SavedStateHandleSupport,
SavedStateViewModelFactory}` (3), `androidx.exifinterface.media.
ExifInterface` (1), `androidx.interpolator.view.animation.
FastOutLinearInInterpolator` (1), `androidx.startup.Initializer`
(1), `androidx.tracing.Trace` (1). `SimpleArrayMap` was merely the
first of the 48 to be executed.

### Root cause (step 2) — the pipeline's dependency ingestion

Two compounding failures, both proven from the artifacts:

1. **Two "jars" contained no classes at all.** `deps/jar/
   collection.jar` (15,298 bytes) and `deps/jar/annotation.jar`
   were the **Kotlin Multiplatform root artifacts** of current
   releases: their contents are Kotlin/Native `.knm` linkdata,
   `kotlin-project-structure-metadata.json` (which states
   `"isPublishedAsRoot": "true"` with iOS variants), and **zero
   `.class` entries**. Whoever fetched the v1 pile took the root
   file from the module directory; for KMP libraries the classes
   live in variant artifacts (`collection-1.1.0.jar`'s plain jar in
   the graph's era; `annotation-jvm`/`annotation-android`), which
   only a real resolver (Gradle module metadata) selects. The
   pipeline dexed the metadata files in silence.
2. **Nine artifacts the graph declares were never fetched at
   all.** The declared roots' own POM/module metadata name them:
   collection 1.0.0, versionedparcelable 1.1.1 and interpolator
   1.0.0 (androidx.core 1.12.0); tracing 1.0.0 and
   lifecycle-viewmodel-savedstate (androidx.activity 1.8.2);
   startup-runtime 1.1.1 (profileinstaller 1.3.1); exifinterface
   1.3.2, lifecycle-livedata and camera-video 1.3.1 (camera-core /
   camera-view 1.3.1); kotlinx-coroutines-android/core 1.7.1
   (lifecycle-common 2.7.0). The hand-rolled pile had no graph, so
   nothing knew they were owed.

Round 1's `verify-apk.py` checked R classes and resources only —
never general class closure. That was the hole both failures fell
through.

### Fix (steps 3–5) — complete by construction

- **`deps/fetch-deps.sh` (new): the graph, written down.** Every
  Round-2 artifact is fetched by full Maven coordinate at the
  version the declared graph resolves to, and **content-validated
  on download**: a jar must contain `.class` entries, an AAR a
  `classes.jar` with `.class` entries; a metadata-only artifact is
  refused by name. `deps/PROVENANCE.md` (new) records every
  artifact in the folder, its coordinate, and its class count.
  Fetched: collection 1.1.0 (17 classes — all four missing ones
  present), annotation-jvm 1.6.0 (74; at 1.6.0 the root jar is KMP
  metadata and no `-android` variant module exists — the classes
  are platform-neutral), kotlinx-coroutines-core-jvm 1.7.1 (866)
  + kotlinx-coroutines-android 1.7.1 (9; a jar, not an AAR),
  versionedparcelable 1.1.1 (15), interpolator 1.0.0 (4), tracing
  1.0.0 (3), startup-runtime 1.1.1 (5), exifinterface 1.3.2 (9),
  camera-video 1.3.1 (256), lifecycle-livedata 2.7.0 (39),
  lifecycle-viewmodel-savedstate 2.7.0 (20).
- **Ingestion guard in `build-manual.sh`:** before anything is
  extracted, every artifact in `deps/` must yield ≥ 1 class; a
  zero-class artifact stops the build, named. The metadata-jar
  failure mode is now impossible at ingestion time.
- **One surgical exclusion, documented in the build script:**
  coroutines-core-jvm's `kotlinx/coroutines/debug/AgentPremain`
  family (2 class files) is the JVM `-javaagent` entry point — the
  only classes in the graph referencing `sun.misc.Signal` /
  `SignalHandler`, which do not exist on Android. Verified against
  the built dex: nothing outside the family references it, and
  Android has no javaagent mechanism to invoke it — unreachable on
  this platform by construction. It is filtered out of the dex
  inputs so the closure gate stays absolute (no `sun.*` carve-out
  in the framework set; `sun.misc` is not Android bootclasspath and
  the gate does not pretend otherwise).
- **`verify-apk.py` is now the full gate:** the Round-1 checks
  (R classes defined; library resources present) plus the complete
  class-closure check from step 1, wired into `run-next.sh` as
  before. Against `c66caf0d…` it FAILS, listing all 48 missing
  classes. Against the rebuilt APK it PASSES: **class closure:
  0 missing** (and 0 annotation-only missing — types referenced
  only from annotation items are reported informationally, since
  ART never resolves them at load; on this build there are none).
  One disclosed parser footnote: the analyzer counted exactly one
  out-of-range type index in the new APK's *annotation* data
  (classes.dex; code/structural references are clean in both dex
  files) — annotation data is report-only and cannot affect the
  closure verdict.

### Rebuilt APK + re-verification

- **APK:** SHA-256
  `00f2af66e8900e28a367951dec9fa5b6776f7c9b04727ebefcd84ef96424c944`,
  size **17,458,146 bytes**, debug-signed, `apksigner verify`
  passes (same debug cert, `ccdea433…`). Permissions unchanged:
  CAMERA, VIBRATE, ACCESS_COARSE_LOCATION — no INTERNET.
- **Dex:** now multidex (`classes.dex` + `classes2.dex` — the
  completed graph crosses the single-dex method limit), **9,461
  classes defined** (was 8,024). `SimpleArrayMap`,
  `R$styleable`, and every other previously missing class verified
  DEFINED; `AgentPremain` verified absent. An independent run of
  the diagnostic analyzer over the new APK agrees with the gate:
  0 missing.
- **JUnit suite: OK (16 tests)** — re-run green through
  `run-next.sh` (build → gate → suite, all in one run).
- **Confidence:** the cause is proven from the captured stack
  trace plus artifact-level closure, and completeness is now a
  property the build's own gate asserts on the artifact itself,
  not an inference. What remains unproven is only runtime behavior
  beyond class resolution; that requires the next Appetize session
  (debug logs ON) or the phone run in `PHONE-TEST-PLAN.md`, which
  has been re-pointed to this build's hash. Neither `8a86e50c…`
  nor `c66caf0d…` should be tested again.
## FIX ROUND 3 — Tesseract init failure: engine/data generation mismatch (Nov 29, 2026)

**Trigger:** Appetize retest of the Round-2 APK (`00f2af66…`), Pixel 7 /
Android 13, debug logs ON. The launch crash is FIXED and runtime-proven:
patrol screen renders ("SURNIA Mobile — Variant B (PoC)", UNIT-12, five
tabs), camera-permission prompt appears and grants, no FATAL EXCEPTION.
Next defect down the path: "FEED DEMO FRAME (DEMO MODE)" produced no
read ("Reads this shift: 0"), and the log carries the reason:
`E/Tesseract(native): Could not initialize Tesseract API with language=eng!`
The OCR engine never initialized. (The app surviving this is the Round-1
Throwable hardening doing its job.)

**Diagnosis — PROVEN from the artifacts, in the order checked:**

1. **Not a missing/dropped asset.** `assets/tessdata/eng.traineddata` IS
   in the `00f2af66…` APK (4,113,088 bytes), sha256-identical to the
   source tree (`7d4322bd…`). build-manual.sh passes
   `-A "$PROJ/app/src/main/assets"` to the aapt2 link (line 110); assets
   were never dropped — Rounds 1–2's defect family (classes, resources)
   does not extend to assets.
2. **Not a path error.** Ocr.kt copies the asset to
   `filesDir/tessdata/eng.traineddata` and calls
   `TessBaseAPI.init(filesDir, "eng")`. tess-two's Java `init` (javap of
   the shipped AAR's classes.jar) validates exactly that layout —
   datapath exists, `tessdata/` subfolder exists, `<lang>.traineddata`
   exists — and throws IllegalArgumentException on any miss BEFORE
   reaching native code. The observed error is the native-init failure
   logged AFTER those checks pass, i.e. the file was present at the
   path the engine searched. The 2-arg `init` passes OEM mode 3
   (OEM_DEFAULT), which is correct for legacy data.
3. **The bundled engine is Tesseract 3.05, not 4.1.1.** strings over
   the shipped `libtess.so` (checked x86_64 and arm64-v8a): **43
   CubeRecoContext references, ZERO LSTM symbols**, and the version
   strings `tesseract 3.05.00` / `3.05.00`. Cube was removed in
   Tesseract 4.0; LSTM exists only in 4.x. The Java layer agrees
   (3.x-era OEM constants incl. OEM_CUBE_ONLY). **This corrects a
   false claim in the original BUILD-REPORT and builder-notes**:
   "Tesseract 4.1.1 = tess-two's engine" was wrong — tess-two 9.1.0's
   native library is the 3.05 generation. The host OCR measurements
   (rung c) were run with a standalone Tesseract 4.1.1 CLI and remain
   valid measurements of that CLI; they never exercised the bundled
   engine, which is why this defect passed every prior check.
4. **The shipped traineddata is a format generation the engine cannot
   load.** Parsing its offset table: **24 entries** (the Tesseract 4
   table), and the ONLY populated components are the LSTM family
   (indices 17–23). Every legacy component — UNICHARSET (2), INTTEMP
   (3), PFFMTABLE (4), NORMPROTO (5), all DAWGs — is ABSENT (-1). It
   is tessdata_fast: an LSTM-only file. A 3.05 engine contains no LSTM
   code and requires exactly the legacy components this file lacks, so
   `Init` cannot succeed under it — not probabilistically, but by
   construction. That is the whole failure: **engine and data were
   shipped from different Tesseract generations.**

**Fix (by construction):** the asset in the source tree is now the
era-matched legacy dataset: `eng.traineddata` from the official
tesseract-ocr/tessdata repository, tag **3.04.00** (the data
generation the 3.05 engine was built against), 21,876,550 bytes,
sha256 `c0515c9f1e0c79e1069fcc05c2b2f6a6841fb5e1082d695db160333c1154f06d`.
Its offset table has **17 entries** with the legacy components
populated: UNICHARSET @7534, INTTEMP @8581, PFFMTABLE @980174,
NORMPROTO @980990, plus the system/number/punc DAWGs and shape table
(FIXED_LENGTH_DAWGS / UNAMBIG_DAWG / UNICHAR_AMBIGS absent — optional
components the 3.05 engine does not require). No app code changed:
Ocr.kt's whitelist + PSM_SINGLE_BLOCK settings are legacy-engine
settings as much as 4.x ones, and OEM_DEFAULT under 3.05 with this
file resolves to the legacy engine (the cube data files tess-two's
Java layer looks for are required only for ara/hin, per its bytecode).
One honest consequence: plate OCR quality is now the legacy engine's,
not the LSTM's — the rung-(c) accuracy figures were measured on the
4.1.1 CLI and do NOT transfer. Real plate-read accuracy for the
bundled engine is an on-device measurement, owed by the phone test.

**Gate extension (verify-apk.py, wired into run-next.sh as before):**
- **Check 4 — ASSETS:** every file under `app/src/main/assets` must be
  present in the APK at `assets/<path>` with sha256-identical bytes.
- **Check 5 — TRAINEDDATA/ENGINE PAIRING:** the shipped
  eng.traineddata's offset table must be ≤ 17 entries with
  UNICHARSET/INTTEMP/PFFMTABLE/NORMPROTO populated — the invariant
  the 3.05 engine imposes. (If the engine is ever swapped for a 4.x
  port, this check and deps/PROVENANCE.md change in the same commit.)
- Gate vs the Round-2 APK (`00f2af66…`): **FAIL** — pairing check
  fires on the artifact exactly as shipped (24-entry table, legacy
  components [2, 3, 4, 5] absent); once the tree asset was swapped,
  the assets check fires on it too (APK sha256 `7d4322bd…` ≠ source
  `c0515c9f…`). Checks 1–3 still pass on that APK, closure still
  0-missing — consistent with the runtime record (it launched; only
  OCR was dead).

**Rebuild:** SHA-256 `f31f901bf288d396e48c3024a17e9cc4f771f6cc8478c66989fdaa158d70dbd7`, 24,945,634 bytes (the APK grows
by ~17.7 MB — the legacy dataset is bigger than tessdata_fast; that
is the honest price of the matched pairing). Suite **OK (16 tests)**,
apksigner verify OK, permissions unchanged (CAMERA + VIBRATE +
ACCESS_COARSE_LOCATION; no INTERNET), class closure 0 missing,
assets + pairing checks PASS. Ready for the next Appetize session
(debug logs ON): the bar is now the demo frame producing a read —
PLT 731 HIT in demo mode. Runtime proof of init + read remains the
Appetize/phone run; nothing here claims otherwise.

## FIX ROUND 4 — CameraX crash: the manifest merger that never happened (Nov 29, 2026)

**Trigger:** Appetize retest of the Round-3 APK (`f31f901b…`), Pixel 7 /
Android 13, debug logs ON. Round 3's fix is runtime-CONFIRMED:
"Initialized Tesseract API with language=eng" in all five sessions,
patrol screen renders, camera permission grants, demo mode loads the
list (4 entries incl. PLT 731). Next defect down the path, reproduced
3 of 3: tapping the PATROL tab after leaving Patrol crashes the app —

```
E/CameraX: Failed to retrieve default CameraXConfig.Provider from meta-data
E/CameraX: android.content.pm.PackageManager$NameNotFoundException:
  ComponentInfo{org.stoicopposition.surnia.mobile...}
  at androidx.camera.core.CameraX.getConfigProvider(CameraX.java:164)
  at org.stoicopposition.surnia.mobile.MainActivity.startCamera(MainActivity.kt:153)
java.lang.IllegalStateException: CameraX is not configured properly...
```

Cold-boot entry to Patrol does not crash because `startCamera`
returns early before the permission grant; the crash fires on
re-entry, once permission exists and `ProcessCameraProvider` actually
initializes. (The Round-3 sessions never re-entered Patrol after the
grant within the same process run, which is why this hid behind the
Tesseract defect.)

**Diagnosis — PROVEN from the artifacts.** `aapt2 dump xmltree` on
the shipped `f31f901b…` APK: its manifest contains exactly the
hand-written app manifest — 3 permissions, 1 uses-feature,
`MainActivity`, nothing else. No `<service>`, no `<provider>`, no
`<meta-data>` anywhere. Then the whole class was enumerated: every
one of the 23 dependency AARs' `AndroidManifest.xml` files (AARs
store them as plain text XML) was parsed and every contribution
diffed against the shipped manifest. The complete blast radius:

| # | Contribution (declaring AAR) | In shipped APK? | Runtime consequence of absence |
|---|---|---|---|
| 1 | `<service>` `androidx.camera.core.impl.MetadataHolderService` (camera-core) + its `<meta-data>` `...MetadataHolderService.DEFAULT_CONFIG_PROVIDER` = `androidx.camera.camera2.Camera2Config$DefaultProvider` (camera-camera2) | **ABSENT** | **FATAL — this crash.** CameraX looks the config provider up through this service's meta-data; absent → NameNotFoundException → IllegalStateException at `ProcessCameraProvider` init, i.e. every Patrol entry after the permission grant. |
| 2 | `<provider>` `androidx.startup.InitializationProvider`, authorities `${applicationId}.androidx-startup` (startup-runtime + profileinstaller, one merged element) + `<meta-data>` `androidx.profileinstaller.ProfileInstallerInitializer` = `androidx.startup` (profileinstaller) | ABSENT | androidx.startup initializers never run; the profile installer never installs a baseline profile. Performance-only; this app ships no baseline profile. No crash. |
| 3 | `<receiver>` `androidx.profileinstaller.ProfileInstallReceiver` (exported, `android.permission.DUMP`, 4 intent-filters) (profileinstaller) | ABSENT | Profiling/benchmark broadcasts from tooling go unreceived. No app-runtime effect. |
| 4 | `<permission>` + `<uses-permission>` `${applicationId}.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION` (protectionLevel=signature) (androidx.core) | ABSENT | The signature-level permission androidx.core's dynamically-registered receivers are protected with is undefined. No crash observed in any session (the permission flow worked); a protection-semantics gap, not a functional one. |
| 5 | `<application android:appComponentFactory="androidx.core.app.CoreComponentFactory">` (androidx.core) | ABSENT | The platform default AppComponentFactory instantiates components instead of androidx.core's. The app launched fine in three runtime sessions without it (ComponentActivity, no AppCompat); benign here, but it is an AGP-merged attribute and the merge now carries it. |

That is the entire set: across all 23 AAR manifests there are
exactly 2 `<meta-data>` elements, 3 components, 1 `<permission>`,
1 `<uses-permission>` and 1 application attribute — nothing else
(no library activities, uses-features, uses-libraries or queries
exist to miss). Library `<uses-sdk>` (minSdk 14/19) is never merged
by AGP either; it only validates against the app's 26.

**Root cause:** the same incomplete-ingestion family as Rounds 1–3,
fourth member. The manual pipeline merged AAR resources (R1),
classes (R2) and assets (R3) after those rounds — but it never
merged AAR **manifests**, the job AGP's manifest merger does.
build-manual.sh even carried the stale comment "Library manifests
are not merged (app manifest only), as before." Neither camera-core
nor camera-camera2 alone carries the full MetadataHolderService
declaration — core declares the bare service, camera2 declares it
again with `tools:node="merge"` and the meta-data child; only a
merge produces the working whole.

**Fix — by construction, in the pipeline:**
- **`merge_manifests.py` (new):** a real manifest-merge step.
  Deterministic rules (AARs in sorted order): `${applicationId}`
  substitution; union by name for uses-permission / permission /
  uses-feature; application attributes added only when the app
  doesn't set them (app wins); application meta-data and
  uses-library union by name; components keyed by (tag, name) with
  later declarations merging attributes (first wins), meta-data
  (union by name) and intent-filters (appended unless identical)
  into the first — the MetadataHolderService and
  InitializationProvider cases both exercise this. `tools:*`
  instructions are consumed and stripped (`tools:node="merge"`,
  `tools:ignore`); any other tools:node value, tools:replace or
  tools:remove **stops the build by name** rather than being
  silently mis-merged — the documented boundary of the merger.
  Unhandled element classes likewise stop the build by name.
- **`build-manual.sh`:** runs the merger after AAR extraction and
  the aapt2 link now consumes `$OUT/AndroidManifest.xml` (the
  merged manifest), never the raw source. The build log lists the
  8 merged contributions.
- **Settings toggle (same session, tester's second report):**
  code-confirmed and FIXED. The demo-mode control was a bare
  programmatic `Switch` — a ~34–40dp touch target, under the 48dp
  minimum, with neither the label nor the row clickable; a tap had
  to land precisely on the switch, while a drag (the thumb-slide a
  Switch natively supports) always registered — exactly what the
  tester saw. The row is now a 56dp full-width tap target that
  toggles the switch, and the switch itself gets the full row
  height as its touch bounds.

**Gate extension (verify-apk.py, check 6 — MANIFEST, wired into
run-next.sh as before):** every component, meta-data, `<permission>`,
`<uses-permission>`, `<uses-feature>` and `<application>` attribute
the dependency AARs declare must be present in the shipped manifest,
with merge_manifests.py's semantics (the expectation model re-derives
the merge from the AARs; the shipped side is read with a stdlib
binary-AXML parser validated against `aapt2 dump xmltree` on the
old APK — package, sdk, permissions, feature and activity matched
exactly). Against `f31f901b…` the gate **FAILS** with 6 findings
naming every missing entry — including the service "…and its
meta-data is missing with it:
`androidx.camera.core.impl.MetadataHolderService.DEFAULT_CONFIG_PROVIDER`
= `androidx.camera.camera2.Camera2Config$DefaultProvider`" — while
checks 1–5 still pass on that APK, consistent with its runtime
record (it launched; Tesseract worked; only CameraX config was
missing). Against the rebuild the full gate **PASSES**: closure
0 missing, resources OK, assets OK, traineddata pairing OK,
manifest OK.

**Rebuild:** SHA-256
`f39b40915fe0f61706566d83dfe54d137281c3372a3fd6b92e68ff40034eed8f`,
24,945,634 bytes. (Same byte count as `f31f901b…` by container
coincidence — the files provably differ: binary manifest
2,588 → 5,840 bytes, classes2.dex +1,424 bytes, hashes differ.)
Suite **OK (16 tests)**, apksigner verify OK (same debug cert
`ccdea433…`), dex 9,464 classes (+3: the toggle fix's synthetic
classes). An independent `aapt2 dump xmltree` of the shipped
artifact — not the gate's own parser — confirms the merged manifest
physically present: MetadataHolderService with the
DEFAULT_CONFIG_PROVIDER meta-data, InitializationProvider with the
substituted authorities, ProfileInstallReceiver, appComponentFactory,
and the DYNAMIC_RECEIVER permission pair.
**Permissions, stated precisely:** the platform permissions are
unchanged — CAMERA, VIBRATE, ACCESS_COARSE_LOCATION, still **no
INTERNET**. The merged manifest adds one more uses-permission line:
the app's OWN signature-level
`org.stoicopposition.surnia.mobile.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION`,
declared by androidx.core and present in every AGP-built app on
core 1.12 — it grants nothing to anyone else and no one else can
hold it (protectionLevel=signature).

**Ready for the next Appetize session** (debug logs ON; 11 of 30
minutes left, resets Dec 1 — one careful session). The bar is now
the FULL demo: launch → grant → Settings demo on + save → Patrol →
feed frame → PLT 731 HIT. Honest residue: two merged entries change
runtime behavior beyond the crash fix by design — CoreComponentFactory
now instantiates components, and InitializationProvider now runs
androidx.startup at process start. Both are the canonical AGP
configuration every production CameraX app ships; neither is
runtime-proven HERE until the session runs. Nothing in this
addendum claims otherwise.

---

## FIX ROUND 5 — native OCR SIGSEGV, demo-feed semantics, split counters (Nov 29, 2026)

**Trigger.** The Round-4 Appetize session (Pixel 7 / Android 13, debug
logs ON, APK `f39b4091…`) proved a great deal working: launch,
Tesseract init, demo list load (4 entries incl. PLT 731), the enlarged
toggle target, Patrol re-entry, CameraX streaming (camera opened,
preview STREAMING), and live OCR logging reads. It then found an
app-code defect set — the first in this saga that is the app's own
logic rather than the pipeline's ingestion. This round changes app
code only; the pipeline and its six-part gate are untouched.

**Defect A — the crash (mechanism PROVEN from the source).** After the
demo frame was fed, the process died with a native crash, verbatim:
`F/libc: Fatal signal 11 (SIGSEGV), code 1 (SEGV_MAPERR), fault addr
0x7b39c737d087 in tid 8267 (pool-2-thread-1)`, preceded by repeated
native Leptonica `ReadFile_nativeReadBitmap` calls on worker threads.
No Java exception. The source permits exactly one of the two textbook
mechanisms, and it permits it completely:

- **Concurrent access to one TessBaseAPI — CONFIRMED in the code.**
  `TesseractOcrEngine` wraps a single `TessBaseAPI`, which is not
  thread-safe, and the Round-4 code called it from two threads with no
  serialization anywhere: the CameraX analyzer ran `recognize()` on
  the `camExec` single-thread executor, while the "Feed demo frame"
  button spawned a raw `Thread { ocr?.recognize(bmp) }` of its own.
  While the camera was streaming, tapping Feed put two threads inside
  `setImage`/`utF8Text` simultaneously — concurrent Leptonica state
  corruption, then the SIGSEGV, in exactly the session's sequence
  (feed tapped → process died). A third, quieter race of the same
  family: `onDestroy` called `ocr.close()` (`api.end()`) with no
  regard for an in-flight `recognize()` on either thread.
- **Bitmap recycled while native code reads it — NOT permitted by
  this code.** There is no `recycle()` call anywhere in the app
  (grep-verified across all sources, before and after this fix).
  Camera bitmaps are freshly decoded per frame (`toBitmapCompat`) and
  demo bitmaps freshly rendered per tap; ownership passes to the GC.
  This suspect is excluded on the evidence, not merely deprioritized.

**Fix A (by construction, two independent layers).** (1) The engine
now owns its thread-safety: every native call in
`TesseractOcrEngine` (`recognize()` and `close()`) is serialized on a
private `ReentrantLock`, so no caller on any thread can ever overlap
a native call. (2) The activity now runs every OCR call — camera
analysis and demo feed alike — on ONE single-thread executor, and
the raw demo `Thread` is gone. The `@Volatile` on the engine field
(assigned from the init thread) closes the visibility hole in the
same path.

**Defect B — demo semantics (mechanism PROVEN from the source).**
Tapping "FEED DEMO FRAME (DEMO MODE)" produced no demo read: live
analysis kept OCR'ing the emulator's virtual scene continuously
(header count ran to 46 garbage reads, e.g. "23135" off a
checkerboard), and the fed PLT 731 frame never landed as a HIT. Two
causes, both in the old wiring: the fed frame raced the live stream
into the shared engine (Defect A's race — its read, if it completed
at all, completed against corrupted native state, and then the
process died), and nothing in the design gave the fed frame priority
or exclusivity, contrary to SPEC §3.6's intent (FedFrames exists so
the app can be demonstrated where the camera sees no plate).

**Fix B.** A pure, JVM-tested `FrameArbiter` (Core.kt) now admits
every frame. A live frame is offered only when nothing is in flight
and no demo frame is queued or running — live frames are dropped,
never queued (latest-only). A demo frame is never dropped: it queues
behind at most the one in-flight live call, and while it is queued
or running every live frame is refused, so the fed frame is
deterministically the next frame the engine reads, and its result is
the one that gets matched. A second demo tap while one is queued is
a no-op with a toast, never a second competing read.

**Defect C — counter disagreement (mechanism PROVEN from the
source).** The header read "reads this shift: 46" while the patrol
body still read "Reads this shift: 0". The count itself lived in one
field (`shiftReads`), but it was RENDERED in two places: the header,
refreshed by `updateStatus()`, and a patrol-body `TextView` created
once in `showPatrol()` with a snapshot string and never updated —
and the hit path didn't call `updateStatus()` at all.

**Fix C.** A `ShiftReadCounter` (Core.kt) is now the single source of
truth. `updateStatus()` renders the header AND the held patrol-label
reference from the same counter in the same refresh, and
`onOcrResult` increments the counter and refreshes on BOTH the hit
and non-hit paths. A JVM test registers two listeners (header and
body) and proves they observe the identical sequence — the two
renderings cannot disagree again.

**Defect D — extraction gating (checked; the code confirms it).**
Live analysis logged "23135" as a read. The logging path had no
plausibility gate: `PlateCanon.extractFromOcr` returned any alnum
token of length ≥ 4, and any non-empty extraction became a stored
read. Tightened to SPEC intent — a read is a plate candidate:
`PlateCanon.isPlausibleCandidate` now requires 5–8 canonical chars
with at least one letter AND at least one digit, and extraction
returns only plausible candidates ("" otherwise, and "" is not a
read). This rejects pure-digit noise ("23135") and pure-letter
scenery text ("ARKANSAS" — the fed frame's own sub-text) alike.
Deliberate PoC trade-off, stated plainly: all-letter vanity plates
and all-digit legacy plates are also rejected by this heuristic; the
hot-list path is unaffected (list data is not OCR). JVM-tested,
including every demo fed frame (ZZQ204 / PLT731 / KRM552 all pass).

**Tests.** Suite **OK (20 tests)** — the 16 prior plus 4 new:
`extractionRejectsImplausibleCandidates`,
`arbiterSerializesAndDemoPreempts`,
`arbiterDemoFromIdleRunsImmediately`,
`shiftCounterIsSingleSourceOfTruth`.

**Gate.** This round changed app code, not the pipeline — and the
full six-part artifact gate was re-run on the rebuild via
`run-next.sh` and **PASSES in full**: 9,466 classes defined (+2 vs
Round 4: FrameArbiter, ShiftReadCounter), class closure 0 missing,
resources, assets, traineddata/engine pairing, and manifest all OK.
apksigner verify OK (same debug cert `ccdea433…`). Permissions
unchanged: CAMERA, VIBRATE, ACCESS_COARSE_LOCATION, the app's own
signature-level DYNAMIC_RECEIVER permission, still **no INTERNET**.

**Rebuilt APK:** SHA-256
`3c50c7355a44400f11cf64646137abbfadf50c2fb67f2704b2b1de5b24135997`,
24,945,634 bytes (the same byte count as Rounds 3–4 for the third
time — container coincidence; the hash differs and classes.dex grew
by the two new classes). PHONE-TEST-PLAN.md re-pointed to this hash.

**What remains runtime-unproven — stated plainly.** Everything in
this round is proven at source level, by JVM tests, and by the
artifact gate; none of it has run on a device yet. The serialization
fix removes the mechanism the code permitted, but only a runtime can
prove the negative. Exactly ONE Appetize session remains (~8 free
minutes, resets Dec 1), run by Vesper, with the same bar as Round 4:
launch → grant → demo on → Patrol → feed → PLT 731 HIT, no crash.
Corey's physical-phone run (PHONE-TEST-PLAN.md) is the second
runtime and the one that matters most. Also still unproven, as
before: plate accuracy of the legacy Tesseract 3.05 engine on real
plates (the Defect-D heuristic was tuned against the one observed
noise string and the demo set, not a field corpus), OCR latency on
low-end hardware, and demo-feed behavior on a phone whose camera
sees a real scene instead of a virtual one.

---

## Addendum — QA-COUNCIL-2 FIX + HASH RECONCILIATION (Nov 29, 2026)

*Sources: `qa-council-2/apk-fix/FIXES.md` (APK fix seat report),
`qa-council-2/apk-integrity/AUDIT.md` (APK integrity seat report),
and the QA-COUNCIL-2 coordinator brief to the docs fix seat. Appended
only — no earlier text in this report was rewritten; the correction
banner at the top of the original body points here.*

**The defect (D-1).** The APK integrity seat found, by execution,
that `PlateCanon.extractFromOcr` tokenized OCR text and judged each
token separately, never rejoining split tokens — while the fed demo
frames are stored and drawn spaced. Executed proof, pre-fix:
`extractFromOcr("PLT 731") = ""` (likewise `"ZZQ 204"` and
`"KRM 552"`): if Tesseract emitted a fed plate as two tokens, the
demo frame yielded no read and the PLT 731 hit could never land. The
pre-existing JVM suite was blind to it — it only fed unspaced forms.

**The fix (QA-COUNCIL-2 extraction fix).** `PlateCanon.extractFromOcr`
now keeps all non-empty tokens and considers, as candidates, single
tokens of length ≥ 4 plus every adjacent token pair joined — each
candidate still filtered through the unchanged Round-5
`isPlausibleCandidate` gate (5–8 canonical chars, at least one letter
and at least one digit), longest plausible wins. Two tests were
added: spaced demo frames join and extract; spaced pure-digit /
pure-letter / under-length noise is still rejected.

**The rebuild.** The fix was built on top of the Fix Round 5 code:
SHA-256 `7b6b14450f0a3d10a04ad599675b7eef33b27487b15ca9aebb7bd3c7512bf2f1`,
24,949,730 bytes. Six-part gate **PASS**: 9,466 classes defined,
class closure 0 missing — the same class fingerprint as the outgoing
`3c50c735…` build. This build has **not run anywhere yet**; no HIT
screen has been seen on any build.

**Suite history, honestly.** The first suite run against the fix ran
22 tests with **1 assertion failure — in a new test, not in the fix**:
the test asserted a scenery string extracted to `""`, but an adjacent
token pair in it joined to a candidate the gate dictates is
plausible, so the assertion was wrong. The assertion was corrected.
The corrected suite was then re-run by the coordinator against the
final source: **OK (22 tests)**.

**The hold.** A hold then stopped further rebuilds, so no additional
rebuild was run after the correction; the artifact above is the
build the corrected suite's source produced.

**Hash chain.** `3c50c735…` (Fix Round 5 build; gate PASS, 20/20 at
its round) → `7b6b1445…` (QA-COUNCIL-2 extraction fix; current
build). `PHONE-TEST-PLAN.md` has been re-pointed to `7b6b1445…` by
the coordinator (not by the fix seats).

**Next artifact change.** A Round-6 icon build is queued as the next
artifact change — presentation-only (app icon), no code change
implied by it.

---

## FIX ROUND 6 — demo-frame HIT path, confidence floor, owl icon (Nov 29, 2026)

**Trigger.** The Round-5-code streamed session (Appetize, Pixel 7 /
Android 13, debug logs ON, Nov 29 ~2:04–2:07 a.m. CT, APK
`7b6b1445…` — Round-5 code plus QA-COUNCIL-2's pair-join extraction
fix, already in place) proved stability: zero crashes across ~150
OCR reads and two demo feeds, CameraX re-entry fine, counters
unified. But the PLT 731 HIT never fired: the reads filled with
~150 "no hit" noise extractions of the emulator's checkerboard
scene (confidences 0.25–0.54), no PLT 731 entry appeared, and the
preview never showed the demo frame preempting the stream (it never
draws the fed bitmap to the preview — by design; the bitmap goes to
the engine only). Three workstreams, ONE build.

### Workstream A — the demo frame was illegible to the bundled engine

**Diagnosis, from source + artifact + engine-faithful host runs.**
Routing was NOT the defect: the button → FrameArbiter → engine →
matcher path is the Round-5 construction, its arbitration is
JVM-proven, and live frames demonstrably flowed through the same
funnel in the same session. The failure is in what the fed bitmap
gives the engine. The host harness used for the proof is the
closest available proxy for the phone's engine, assembled for this
round: Tesseract's LEGACY engine (4.1.1 WASM core in legacy-only
mode) reading with **this app's own bundled eng.traineddata**
(tessdata 3.04.00 — the exact file in the APK) under the app's
exact engine config (char whitelist `A–Z 0–9 space`,
PSM_SINGLE_BLOCK). Bitmaps were rendered at FedFrames' parameters
with PIL + DejaVu Bold standing in for Android's Skia/Roboto-bold
rasterization (geometry, weights and contrast identical in every
parameter the app controls; the rasterizer differs — stated, not
hidden).

The current (640×200) frame, legacy engine: **"PLT 731" →
"PEIW 3 1"; "ZZQ 204" → "2235504"; "KRM 552" → "KRKFIMSA5552".**
None extracts to a listed plate; no HIT can fire. The same bitmaps
under a modern LSTM engine (Tesseract.js 5) read **perfectly**
("PLT 731" conf 96, "KRM 552" conf 96, "ZZQ 204" conf 80) — which
is why every host-side check that used a modern engine kept
passing while the phone's 3.05 legacy engine could not read the
frame. Isolation runs pinned the mechanism:

- frame minus state line → **exact read, conf 93**;
- frame minus border → still garbage (border is innocent);
- frame minus plate line's proximity (state line kept, geometry
  opened up) → exact read;
- regular (non-bold) weight, original geometry → still garbage
  (weight is innocent).

**Mechanism: the 28px "ARKANSAS" line sits ~17px above the 110px
plate glyphs in the 200px-tall frame, and the legacy engine's line
finder merges the two lines into one mangled line** — the
"ARKANSAS" fragments interleaved inside "KRKFIMSA5552" are the
fingerprint. A second defect in the same frame: at a fixed 140px-
class text size, wide plates overflow the frame and clip edge
glyphs (an early fitted-geometry run read "ZZQ 204" as "ZQ 20").

**Fix (FedFrames, Ocr.kt).** Real US plate proportions (640×320,
2:1); the state line in its own top band with ~62px of clear air
between its baseline and the plate line's cap top; plate text at a
140px base size, **measured and scaled to fit a 540px measure**
inside the border so no glyph ever clips, for any plate text. The
parameters are load-bearing and are documented as such in the code.

**Off-device evidence at the final parameters** (same harnesses,
all three fed frames):

| frame | legacy engine (app data + config) | LSTM engine |
|---|---|---|
| PLT 731 | "PLT 731" — conf 0.92 | "PLT 731" — conf 0.95 |
| ZZQ 204 | "ZZQ 204" — conf 0.89 | "ZZQ 204" — conf 0.86 |
| KRM 552 | "KRM 552" — conf 0.93 | "KRM 552" — conf 0.96 |

All exact, all comfortably above the Workstream-B floor.
**Honest residue:** the host legacy engine is 4.1.1's, the phone's
is 3.05; the host rasterizer is not Android's. This evidence says
the frame design is now squarely in the legacy engine's readable
envelope with margin — it does not run the phone. The runtime
proofs for this build are the two already commissioned: the
**OwlDroid streamed run** and **Corey's physical-phone run**
(PHONE-TEST-PLAN.md Run 1, whose PLT 731 fed-frame HIT is the
explicit check). No further Appetize session is budgeted (~5 free
minutes remain, billing not landed, reset Dec 1).

### Workstream B — confidence floor for logging reads

The confidence on a read is Tesseract's **mean word confidence**
for the page (tess-two `meanConfidence()`, 0–100, stored ÷100).
The session's ~150 logged noise reads sat at **0.25–0.54**; the
true plate reads on record (web sibling) are **0.93 / 0.96**. New
`ReadPolicy` (Core.kt): **MIN_READ_CONFIDENCE = 0.60** — above the
entire observed noise band with margin, far below the observed
true-read band. The gate lives in the single funnel
(`MainActivity.onOcrResult`), and the camera analyzer now funnels
EVERY result through it (no side door); below-floor extractions are
discarded silently — not reads, not hits, not stored. A JVM test
pins the boundary (0.59 out, 0.60 in) and encodes the evidence
bands (the constant must sit strictly between 0.54 and 0.93).
Stated trade-off, same family as Round 5's plausibility gate: a
genuine plate read below 0.60 in bad light is now discarded too —
for a PoC whose store is evidence-shaped, a quiet store beats a
flooded one; the floor is one named constant when field data says
to move it.

### Workstream C — the owl launcher icon (Corey's order)

Corey, Nov 29, 2026 ~02:04 CT: "you gotta give the app a pretty
icon. the owl one." The canonical SURNIA owl mark was taken from
its vector source in the project (the console mark, viewBox
0 0 48 48, `aria-label="SURNIA owl"`; the same art as
ts-spaces/noctua-operator-console/assets/noctua-owl.svg) and saved
into the project at `mobile-app/icon-src/surnia-owl-mark.svg` with
its composed launcher variants. **The source is a true vector —
resolution is not a constraint, and xxxhdpi (192px) is served
honestly** (the adaptive foreground is a vector drawable converted
1:1 from the mark, circles became equivalent arc paths; no raster
was upscaled anywhere).

Shipped: adaptive icon (API 26+; minSdk is 26) — owl foreground on
the brand dusk-navy ground (`@color/ic_launcher_background`
#0D151C, the mark's own ground in the console assets) — plus
legacy `ic_launcher.png` / `ic_launcher_round.png` at mdpi 48,
hdpi 72, xhdpi 96, xxhdpi 144, xxxhdpi 192 (rendered from the
vector at exact sizes, alpha restored geometrically after the
headless rasterizer flattened it). Manifest now declares
`android:icon="@mipmap/ic_launcher"` and
`android:roundIcon="@mipmap/ic_launcher_round"`; aapt2 badging
confirms `icon='res/mipmap-anydpi-v26/ic_launcher.xml'` (it was
`icon=''` on every prior build).

**Gate:** verify-apk.py check 7 (ICON) — the manifest's icon
references must resolve through the resource table (and through
any adaptive-icon XML, recursively) to resources with backing
files present in the APK. **FAILS on `7b6b1445…`** (both attributes
absent; checks 1–6 pass on it, matching its record) and **PASSES
on this build**. The gate is now seven-part.

### Ride-alongs and records

- Terminology (QA-COUNCIL-2 ride-along): MainActivity.kt's class
  comment now says **verify-then-delete**, per SPEC.md's settled
  §3 form; app-viewer.html's two mirroring occurrences were swept
  in the status sweep below. The web sibling's HTML carries the
  old phrase in its header comment and was NOT touched by this
  round — stated plainly, per the ride-along rule.
- Web sibling verification count, wherever cited: **41 PASS**
  (QA-COUNCIL-2's honest recount; the "42" figure was never true).
- **Final status sweep (QA-COUNCIL-2 assignment):** the
  build-status sentences in LAUNCH-READY.md, SOFT-LAUNCH-SCOPE.md,
  the launch deck, the staged Tools page, app-viewer.html, and the
  walkthrough pair (walkthrough.html / WALKTHROUGH.md) now carry
  THIS build's hash and truth.

### The rebuild

SHA-256 `9edf93e1f7bceb4b644ba80e8360b0473e3ad8587bc6fb73b3059681ef1921bb`,
25,036,845 bytes. Seven-part gate **PASS** (9,468 classes defined
— the +2 over `7b6b1445…` are ReadPolicy and its funnel wiring;
class closure 0 missing; resources / assets / pairing / manifest /
icon all OK). Suite **OK (23 tests)** — the 22 of the QA-COUNCIL-2
source plus the new confidence-floor boundary test. apksigner
verify OK (same debug cert). Permissions unchanged: CAMERA,
VIBRATE, ACCESS_COARSE_LOCATION + the app's own signature-level
DYNAMIC_RECEIVER — no INTERNET. `PHONE-TEST-PLAN.md` re-pointed
to this hash; its Run 1 is this build's explicit HIT check.

**Hash chain.** `3c50c735…` (Round 5) → `7b6b1445…` (QA-COUNCIL-2
extraction fix; stability-proven on the emulator, HIT never fired)
→ `9edf93e1…` (Round 6: demo frame redesigned for the legacy
engine, confidence floor 0.60, owl icon; **not yet run on any
runtime** — OwlDroid + Corey's phone run are its proofs).

---

## Addendum — RESKIN: console skin for the app (Nov 30, 2026)

**Commission (Corey):** "The color scheme we have works. Can we
wrap the app in a skin that looks similar and has the same polish
as the console?" Presentation only; no behavior changed.

**Design tokens — extracted, not invented.** The `:root` block of
the operator console, byte-identical in
`publish/staging/ui/console-draft-2026-11-28-1.html` (the draft
`presentation/handout/demo-handout.html` links to) and
`publish/staging-d16/ui/console-draft-2026-11-29-4.html` (latest
draft): --bg #EEF1F4, --surface #FFFFFF, --surface2 #F6F8F9,
--line #DDE3E8, --line2 #CBD4DB, --ink #10181F, --ink2 #3D4B57,
--muted #6B7A87, --nav #0D151C, --nav2 #131F29, --nav-ink #C7D3DD,
--nav-dim #7F93A3, --accent #0E7C6B, --accent-soft #E0F2EE,
--amber #B7791F, --amber-soft #FDF0D5, --red #B42318,
--red-soft #FDECEA, --blue #175CD3, --gold #E8B33D; radii 20/14px,
pill buttons/nav, soft two-part card shadow. Component treatments
ported from the same stylesheet: .brand, .nav button.active (gold
fill, #231A00 text), .card, .btn / .btn.primary / .btn.danger,
.plate (navy chip, mono white, #2B3F50 border), .field input,
.b-red badge family, hairline list rows.

**Changes (UI layer only):**
- `Skin.kt` (NEW): the token set + drawable factories (card, pill
  buttons with pressed/disabled states, nav tab, plate chip, hit
  row, input, switch tints).
- `MainActivity.kt`: navy brand band (owl foreground drawable +
  letterspaced SURNAME + nav-dim caption; status line in nav-ink);
  navy tab bar with gold active tab (per-screen marker set inside
  each show*() — clicks unchanged); screens on a white 20dp card
  over the page ground; Patrol feed + List load + Offload export +
  Settings save as .btn.primary, Wipe as .btn.danger, all other
  buttons .btn pills; HIT overlay on console red with the plate on
  the navy .plate chip; list/read rows hairline-separated, plates
  mono bold, EXPIRED in amber, hit rows red-soft with red HIT text;
  settings labels/inputs in .field treatment; demo Switch
  accent-tinted (Round-4 56dp tap target untouched); status bar
  navy, nav bar page-ground. Two `return@btn` labels renamed with
  their buttons (btnPrimary/btnDanger) — the only compile fix.
- `res/values/colors.xml`: the palette mirrored as console_*
  values beside the existing launcher color.
- Untouched, by design and by mtime: Core.kt, Ocr.kt, Stores.kt,
  Intake.kt, the manifest (still NO INTERNET permission), assets,
  icon resources, export format, list loading/matching, crypto.

**Verification (./run-next.sh, exit 0):** verify-apk.py seven-part
gate **PASS** on the new build (9,471 classes defined, closure 0
missing, resources/assets/pairing/manifest/icon OK); JVM suite
**OK (23 tests)** — the same 23 that passed pre-reskin; apksigner
verify OK; aapt2 badging confirms package
`org.stoicopposition.surnia.mobile` and permissions CAMERA /
VIBRATE / ACCESS_COARSE_LOCATION + the app's own signature-level
DYNAMIC_RECEIVER uses-permission — no INTERNET.

**Artifacts:** the reskin ships as the NEW file
`surnia-mobile-skinned.apk`, SHA-256
`852bb3d7c269e7fb7d509e9689bff8d17a841931db4820639074b34746638b5f`,
25,045,037 bytes. The shipped test build `surnia-mobile-debug.apk`
was backed up before the build and restored byte-identical after
(SHA-256 re-verified `9edf93e1…`, 25,036,845 bytes); it remains
the build PHONE-TEST-PLAN.md and the installers point at, and is
NOT superseded by the skinned file. The skinned build is a side
artifact pending Corey's pick-up, not a hash-chain successor.

**Runtime honesty:** the skinned build has not run on any device
or emulator; no screenshots are claimed. The parallel visual-QA
run's emulator was contended at this round's start and later
found down after a platform service restart (untouched by this
round); skinned screenshots (`qa-evidence/skinned-*.png`) are
owed from the QA run's next session or a phone install.
**Console elements that did not translate:** the dark color
scheme (single fixed scheme, matching the console's light
default); IBM Plex Sans/Mono (not bundled — system sans/mono, the
console's own fallbacks); owl levitation/hover motion and the
two-part soft shadow (2dp elevation stands in); the console's
navy pill toast (system Toast retained).

## Storage-mode build (Dec 2, 2026)

Corey, Dec 2, 16:43 CT: "We need to be able to do both" — plus
the 16:44 CT amendment (plate-crop stills with stored scans).

- **Setting:** Settings → Storage mode — Mode A Hotlist-only
  (default; non-hits discarded, no record, no image) / Mode B
  Store all scans (every read stored). Persists across restarts
  (StoragePolicy, ListPersistence discipline), applies on the
  next read, shown on the status line, Patrol, Reads, and in
  exports ("storage_mode"). Funnel gate: StoragePolicy in
  Core.kt, JVM-tested.
- **Stills:** every stored read carries a plate-crop still
  (engine text box, padded; ≤320 px wide, JPEG q60), encrypted
  in a companion blob under the same key/retention/cap; dies
  with its record; exports carry them keyed by event_id.
- **Tests:** 61 JVM tests green (10 new). verify-apk PASS.
- **Artifact:** dist/surnia-mobile-storagemode.apk,
  45,096,071 B, sha256
  bcf7f73f12918117763d9d255a1ece7328f356c8cc601d1aac41c0b17c3fa4eb;
  v2+v3, house cert; permissions CAMERA / VIBRATE /
  ACCESS_FINE_LOCATION + DYNAMIC_RECEIVER, NO INTERNET.
  Pushed to the Galaxy A16 Downloads; size + sha256 verified on
  the phone. Not yet installed or run on a device.
- **Paper:** SPEC.md, COMPARISON-FLOCK-VS-SURNIA.md, and both
  handout sources updated in the same change (handout not
  republished by this pass). Store-all wording change: stored
  scans now include a plate-crop still; "no images" survives
  only for hotlist-only non-hits.
