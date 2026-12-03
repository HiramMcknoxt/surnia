<!-- VESPER · the evening watch -->
# PHONE-TEST-PLAN — SURNIA Mobile, first on-phone proof run

**Purpose.** Two earlier builds have run on an Android runtime,
both on Appetize's Pixel 7 emulator: the Round-4 build
(`f39b4091…`) — launch, Tesseract init, demo-list load and CameraX
streaming proven, then it died natively before any HIT; and the
Round-5-code build (`7b6b1445…`) — **stability proven** (zero
crashes over ~150 OCR reads), but the PLT 731 HIT never fired
because its demo frame was **illegible to the bundled legacy OCR
engine** (proven on the host with the app's own traineddata and
engine config; BUILD-REPORT.md, Fix Round 6 addendum). The CURRENT
build carries that round's fix and has not run anywhere yet, and
no build has ever run on a physical device. **Run 1 below is this
build's explicit HIT check** — the demo flow completing on a real
phone is the proof the whole night has been pointing at. This plan is the missing rung made
executable: install the APK
on a real phone and prove, with recorded evidence, that it installs,
that DEMO mode runs end to end, that LIVE camera mode reads real
plates through the phone's own camera, and that the signed-list intake
shows both halves live. Whatever the numbers come out as, they are
reported as measured (SPEC §7) — a documented failure at a named step
is a valid result; a silent retry is not.

**The build under test.** `surnia-mobile-debug.apk` (this folder),
package `org.stoicopposition.surnia.mobile`, Android 8.0+ (minSdk 26),
debug-signed. The current build's SHA-256 is
`950388bbc4caf28411113ac691caf2bbd3c0d987a09039f0da40a210a35933f4`
(25,053,229 bytes — Fix Round 8, Dec 1, 2026, on top of Round 7:
(1) CLUSTER VOTING decides hits — the Round-6 0.60 confidence
floor is out of the funnel (Round 7 FAILED Corey's A16 field test
with it: correct flow, his list loaded, Patrol on his own car, no
hit — his plate's real reads run at conf 0.15–0.51, all below the
floor); every plausible read is now recorded and fed to the
voter, and a HIT fires only when a cluster of near-identical
reads (edit distance ≤ 1) reaches 3 votes inside 2.5 s and the
winning plate is on the list. (2) LANDSCAPE: the camera preview
shrinks to a quarter-width side pane so the reads/status stay
visible. Seven-part gate PASS on this artifact (9,486 classes,
closure 0 missing); JVM suite **OK (29 tests)**; permissions
unchanged — CAMERA / VIBRATE / ACCESS_COARSE_LOCATION, **no
INTERNET**. A byte-identical copy is staged as
`surnia-mobile-round8.apk` in this folder and in the Goliath
SurniaInstall utility. Round 7 parentage: 25,045,037 bytes —
Fix Round 7, Nov 30–Dec 1, 2026, on top of
Round 6: the camera-frame conversion in MainActivity.kt
`toBitmapCompat()` is now the OCR tester's PROVEN conversion path
verbatim — NV21 assembled sample by sample through each
YUV_420_888 plane's rowStride/pixelStride, and the decoded bitmap
rotated upright by the frame's own `imageInfo.rotationDegrees`.
The old code concatenated the plane buffers ignoring strides and
never rotated; on Corey's Galaxy A16 that produced garbage letter
salad on real plates in both orientations while the engine itself
read the same plate at 93% computer-side. The tester carrying
this exact conversion (sha c1ebdd99…) read Corey's correct plate
from the A16 live camera on Dec 1 (~298 reads in ~10 s) — the
conversion is hardware-proven; this Mobile build is its first
Mobile artifact. Seven-part gate PASS on this artifact
(9,471 classes, closure 0 missing); JVM suite **OK (23 tests)**;
permissions unchanged — CAMERA / VIBRATE /
ACCESS_COARSE_LOCATION, **no INTERNET**. Round 6 parentage:
25,036,845 bytes — Fix Round 6, Nov 29, 2026: three changes on top
of the `7b6b1445…` code. (1) The demo fed frames were redesigned
for the bundled Tesseract 3.05 LEGACY engine — the old 640×200
frame's state line sat ~17px above the plate glyphs and the legacy
line finder merged the two lines into garbage ("PLT 731" read as
"PEIW 3 1" in the engine-faithful host run); the new frames are
true plate proportions (640×320) with the lines separated and the
plate text measured-to-fit, and all three read exactly on the host
against both the legacy engine (conf 0.89–0.93) and a modern LSTM
engine (0.86–0.96). (2) A confidence floor of **0.60** now gates
read logging (the emulator session logged ~150 noise reads at
0.25–0.54; true reads on record are 0.93+) — below-floor
extractions are discarded silently, by design. (3) The app carries
the **SURNIA owl launcher icon** (gold owl on dusk navy — check for
it on the home screen after install). **Seven-part** gate PASS on
this artifact (9,468 classes, closure 0 missing; the new check 7
verifies the icon references resolve — it FAILS on `7b6b1445…`,
which shipped with no icon); JVM suite **OK (23 tests)** against
this build's exact source. Hash chain: `3c50c735…` (Round 5) →
`7b6b1445…` (QA-COUNCIL-2 extraction fix; ran on the emulator —
stable, but its demo frame cannot produce the HIT and it has no
icon; superseded, do not test it) → `9edf93e1…` (Round 6; ran
visually on the local emulator Nov 30 — launched, demo mode
seeded, Patrol live — but its camera conversion is the one that
scrambles frames on the A16; superseded for live-camera testing)
→ `1b6c16f0…` (Round 7 — tester-verbatim conversion; FAILED
Corey's A16 field test Dec 1 — no hit, floor discarded his reads;
superseded) → `950388bb…` (this build, Round 8 — voting +
landscape fix + the Dec 1 steer additions: landscape counts and
console styling. An earlier Round 8 artifact, `14594bc4…`, was
superseded by this one before any device install.)
The
Round 5 parentage stands: OCR is serialized (engine lock + single
executor + frame arbiter; the fed demo frame deterministically owns
the pipeline), the counters share one source of truth, and
extraction requires a plausible plate candidate. Do not test with
any older file: `f39b4091…` crashes natively on demo feed,
`f31f901b…` crashes on Patrol re-entry, `00f2af66…`'s OCR can never
initialize, `c66caf0d…` and `8a86e50c…` crash on launch — record the
hash of the file you actually install in the results header; if it
differs, say so.

## Before you start

- **Phone:** any Android 8.0+ phone — a dusted-off old phone or the
  $29.88 prepaid class the kit is built around. Charge it; this run
  keeps the camera and screen busy. Record model + Android version.
- **Printed test plates:** print at 100% scale (US plate, 12"×6"),
  mounted flat at normal plate height: **PLT 731** and **ABC 123**
  (both in the seeded demo list), **KRM 552** (not listed), and one
  random unlisted plate of your choosing.
- **Real test set — the only real plates allowed:** the operator's own
  vehicle(s), and household vehicles whose owners have consented.
  Nothing else. No public scanning, no driving around reading plates.
- **Also on hand:** tape measure, a second phone or the phone's own
  screen recorder for evidence, this plan's results table (below).
- **Safety:** on the drive-by, a passenger operates the phone. The
  driver never touches it.

## Setup (once)

1. Install: open the APK on the phone and allow installs from that
   source (or `adb install surnia-mobile-debug.apk` from a computer).
2. Launch the app (its home-screen icon is now the gold SURNIA owl
   on dusk navy — if you see a default Android icon, you installed
   an older file; stop and check the hash). Header reads **SURNIA
   Mobile — Variant B (PoC)**; tabs are **Patrol · List · Reads ·
   Offload · Settings**. Grant the camera permission when asked.
3. **Settings tab:** set Unit ID (e.g. `UNIT-12`) and agency label,
   toggle **Demo mode ON**, tap **Save settings**.
4. **Turn airplane mode ON** and leave it on for the entire run. The
   app holds no INTERNET permission by design; airplane mode makes
   the "reads never travel over the air" claim part of the evidence,
   not just the architecture.
5. Start the screen recording now; keep it running through Run 1–2.

## Run 1 — Demo mode end to end (SPEC §9 flow)

1. **List tab → "Load seeded demo list."** Expect: 4 entries
   (PLT731, ABC123, XYZ890, OLD111), "expired (never match): 1",
   source file / load time / staleness shown.
2. **Patrol tab → "Feed demo frame (demo mode)"** three times. The
   frames cycle ZZQ 204 → PLT 731 → KRM 552. Expect: ZZQ 204 logs
   silently ("Reads this shift: 1"); **PLT 731 fires the full-screen
   red HIT** — plate in large type, reason "Sample detective hotlist
   entry", vibrate — tap anywhere to dismiss; KRM 552 logs silently.
   Counter ends at **3**. **This step is the build's explicit HIT
   check.** This build also discards extractions below confidence
   0.60 silently, by design — so if a fed frame produces NO read at
   all (counter does not move, no toast), that is a result, not a
   glitch to retry past: record it verbatim at that step and
   continue; it is exactly the failure this build exists to refute.
3. **Reads tab.** Expect 3 stored reads, 1 marked HIT, each with
   timestamp and confidence — and every confidence **≥ 0.60** (the
   floor; the host runs of these frames read 0.89–0.93).
4. **Offload tab → "Export shift reads"** → save
   `surnia-export-UNIT-12.json` (use your unit id). Expect the toast
   **"Export verified: 3 reads, sha256 … — wipe now offered"** and
   the **"Wipe exported reads"** button now enabled. Tap it. Expect
   "Wiped 3 exported reads. Offload log kept.", the offload log
   showing **EXPORT** and **WIPE** entries, and the Reads tab back
   to 0. Keep the export file — it is evidence.

## Run 2 — Signed-list intake, both halves (SPEC §3A)

Still in demo mode, on the **List tab**:

1. Tap **"Simulate Bluetooth push — SIGNED demo list."** Expect the
   list accepted and refreshed (arrival: Bluetooth push).
2. Tap **"Simulate Bluetooth push — TAMPERED list (must be
   refused)."** Expect refusal.
3. **Settings tab → Intake log.** Expect both events recorded — the
   acceptance, and the refusal with its reason. Back on the List
   tab, confirm the previously loaded list is still in force
   (entries unchanged — a refused list never partially loads).

## Run 3 — Live camera OCR (the real proof)

Demo mode OFF (Settings → Save), airplane mode still on. The Patrol
tab runs OCR on the live camera through the same funnel as the fed
frames; every read lands on the Reads tab with its confidence.

- **Phase A — printed plates vs. the demo list.** Re-load the seeded
  demo list (List tab). Point the camera at printed **PLT 731** —
  expect a live HIT through the real camera. Printed **KRM 552** —
  expect a silent logged read.
- **Phase B — your own vehicles.** On a computer, make
  `test-list.csv` with header `plate,state,reason,reference,expires`
  and one row per consented vehicle, e.g. your own plate with reason
  `Operator test entry — own vehicle`, expiry `2099-12-31`. Copy it
  to the phone; **List tab → "Load list (file picker)"** and select
  it. Walk up to your own car: expect a HIT on your own plate. A
  consented household vehicle *not* in the file: expect silent reads.
- **Distances (stationary, daylight).** Plate mounted/at the vehicle,
  phone at chest height. Tape-measure **5, 10, 15, 25 ft**. Five
  attempts per plate per distance (dismiss any HIT, re-aim between
  attempts). Log every attempt in the table — exact, partial (copy
  the raw read + confidence from the Reads tab), or miss, plus
  latency feel (instant ≈ <1 s / ~1–3 s / >3 s / never).
- **Slow drive-by.** Test vehicle parked; a passenger holds the
  phone as the car passes at ~5–10 mph, ~6–10 ft lateral offset.
  Three passes per listed test plate. Log every pass.
- **Dusk repeat.** Repeat the stationary set at 5, 10, 15 ft in
  dusk/low light. Log lighting honestly per attempt.

## Pass criteria — stated in advance

These bars are **this plan's own proof bars for a v1 PoC**, set
before the run. They are not product performance claims, and results
are published as measured whether they clear the bars or not.

1. **Install/launch:** APK installs on Android 8.0+, app launches to
   the Patrol screen, **zero crashes** across the whole session.
2. **Offline:** the entire protocol completes with airplane mode on.
3. **Demo flow:** Run 1 completes end to end with zero errors —
   seeded list loads, PLT 731 fed-frame HIT fires, export verifies,
   wipe executes, offload log holds EXPORT + WIPE afterwards.
4. **Intake:** signed list accepted; tampered list refused, logged
   in the intake log, prior list intact. Both halves, no exceptions.
5. **Live OCR, stationary, daylight:** printed plates read **exact
   in ≥4 of 5 attempts at 5 ft and at 10 ft**, **≥2 of 5 at 15 ft**;
   25 ft is report-only. Your own vehicle's plate: at least one
   exact read at ≤10 ft, and its HIT fires in Phase B.
6. **Drive-by:** at least **one exact read across the 3 passes** on
   any listed test plate.
7. **Dusk:** at least **one exact read at ≤10 ft**; all other dusk
   results report-only.

## Evidence checklist (what makes this launch-usable)

- [ ] Screen recording of Run 1 (full demo flow) and Run 2 (both
      intake halves).
- [ ] Screenshots: fed-frame HIT overlay; **live-camera** HIT
      overlay (printed PLT 731); Reads tab before offload; Offload
      log after wipe; Settings intake log showing accept + refuse.
- [ ] Video or screen recording of at least one live stationary read
      and one drive-by pass, with the distance audible or captioned.
- [ ] The export JSON file(s) from every offload, kept with the run.
- [ ] Results table (below) filled in for **every** attempt —
      misses included.
- [ ] Results header filled: phone model, Android version, APK
      SHA-256 as installed, operator, date, weather/lighting notes.

## Data hygiene

Test plates only: printed plates, your own vehicles, consented
household vehicles — nothing else gets read, and if a stranger's
plate is captured incidentally it is not recorded in the log and is
wiped with the rest. The export JSON and any screenshot showing a
real plate are sensitive: keep them with the run's evidence, and
redact real plates before anything is published. **Cleanup is part
of the protocol:** after the final offload (export kept as
evidence), use the app's own verify-then-delete so no test read
remains on the phone.

## Results — fill in during the run

**Phone:** ______  **Android:** ______  **APK SHA-256:** ______
**Operator:** ______  **Date:** ______  **Conditions:** ______

| # | Time | Run | Plate (expected) | Listed? | Dist. | Light | Result (exact/partial/miss) | Raw read (Reads tab) | Latency | Notes |
|---|------|-----|------------------|---------|-------|-------|------------------------------|----------------------|---------|-------|
| 1 |      |     |                  |         |       |       |                              |                      |         |       |
| 2 |      |     |                  |         |       |       |                              |                      |         |       |
| 3 |      |     |                  |         |       |       |                              |                      |         |       |
| 4 |      |     |                  |         |       |       |                              |                      |         |       |
| 5 |      |     |                  |         |       |       |                              |                      |         |       |
| 6 |      |     |                  |         |       |       |                              |                      |         |       |
| 7 |      |     |                  |         |       |       |                              |                      |         |       |
| 8 |      |     |                  |         |       |       |                              |                      |         |       |

**Criterion verdicts (1–7 above):** pass / fail / not run, one line
each, with the step where anything stopped (screen + message) noted
verbatim. **Crashes or freezes:** time + what was on screen.
