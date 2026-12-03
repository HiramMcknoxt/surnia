# Dec 2 field test — analysis (Vesper, Dec 2, 2026)

Plates (Corey's own voluntary demo hotlist, pulled from the phone):
[demo plate 1] = Corey's, [demo plate 2] = Haley's.

## Status of the evidence
- Dec 2 TESTER session: upload had NOT landed in Drive folder
  "SURNIA Tester Uploads" as of 08:30 CT (newest = Dec 1 19:23).
  Watcher cron `surnia-dec2-upload-watch` (every ~20 min) will pull,
  analyze, post to the main chat, and self-remove when it lands.
- Dec 2 MOBILE export: NOT retrievable from the VM. Phone SSH works
  (Termux), but Downloads/shared storage hold no Dec 2 export and
  Android/data is permission-denied (scoped storage). The export is
  presumably in the app's private storage. Re-export from the app
  (share → Drive) would make the frame-level Mobile analysis provable.
- Dec 1 sessions analyzed in full below (170938, 171029, 192119, 192358).

## Dec 1, 17:09 session (170938) — target [demo plate 2], 51 s, A16
- Engines: ML Kit 16 reads / Tesseract 17 reads. Exact reads of [demo plate 2]:
  **8, ALL ML Kit. Tesseract: 0** (12 junk candidates, conf 0.20–0.46,
  latency up to 11.0 s vs ML Kit's 0.2–0.4 s).
- First exact read 17:10:07.736 (29.0 s in). The first four exacts
  (07.736, 09.349, 13.850, 15.442) carry target_hit=false — the target
  was armed in the decider only at ~17:10:17 (first counted exact is
  read #18, 17:10:18.759). Four good reads were spent uncounted.
- Armed exacts: 18.759, 23.588 → **ALERT at 23.588, 4.83 s after the
  first armed exact — inside the 5 s window by 0.17 s.** Then 25.408,
  26.993, 27.850.
- Session 171029 (9 s, target unset): 5 more exact [demo plate 2] reads in ~3 s
  + one look-alike, 77YAY (edit distance 1 — shown, never alerts).
- Evening sessions (19:21/19:23, target [demo plate 1]): 3 and 10 frames, junk
  only — camera evidently not on a plate; no evidentiary weight except
  that no junk candidate ever equaled a hotlist string.

## Decider options, evaluated on the logs (Corey's call, not changed)
- **(a) Widen window 5 s → 10 s:** changes NOTHING in the Dec 1 outcome
  (decisive gap was 4.83 s). Pure insurance for slower second reads.
  Still requires two independent exact reads — false-alert risk
  essentially unchanged.
- **(b) One exact read suffices:** Dec 1 alert would have fired at
  18.759 (−4.83 s), or at 07.736 (−15.9 s) had the target been armed
  from the start. Risk: removes the coincidence filter. Across 87
  candidate frames on Dec 1, engines produced 21 unique junk strings
  and NONE landed exactly on a hotlist plate — but that is two plates
  in a driveway, and ML Kit reports no confidence to floor against.
  One garbled frame spelling a listed plate = instant false HIT.
- **Recommendation:** adopt (a) now; hold (b). The Dec 1 losses were
  not the window — they were (i) late target-arming (4 exacts wasted)
  and (ii) Tesseract contributing zero exact reads on this phone.
  Fix those before loosening the rule. Revisit (b) when today's full
  logs are in.

## Reads vs Stored (Corey's question) — from the Decider source
MainActivity.onOcrResult + WidgetText.countsLine(shiftReads, all.size, hits):
- **Reads** = the shift counter: +1 per camera frame that produced at
  least one plausible candidate (no candidate = not a read). Counts
  only up; persists across restarts until the shift resets.
- **Stored** = records currently in the encrypted on-device store.
  Every read is stored, then retention (14 d) + the storage cap purge
  oldest non-hits — and the purge runs after EVERY read. At the cap,
  Stored flatlines while Reads climbs; early in a shift Stored can
  exceed Reads (store holds prior shifts' reads). Hits are never
  cap-purged. Different numbers = the design working.

## Why Mobile missed Haley's plate today — established vs pending
- DEAD theory: the 0.60 confidence floor. Today's Mobile is the Decider
  build (ported Dec 2): same rule, both engines, no floor.
- Live differences vs the tester: (1) camera pipeline — tester runs a
  1920x1440 stream, 2x zoom at the camera, 1280 px OCR cap; Mobile's
  CameraX patrol pipeline is configured separately (fits Corey's
  focus observation); (2) Mobile encrypts + stores + runs a
  retention/cap pass after every read and gates ML Kit behind a
  LatestOnlyGate — under load it can shed frames the tester keeps;
  (3) every exact read on record for BOTH plates came from ML Kit —
  the margin is one engine deep, so any frame starvation shows up
  first as a missed plate.
- PENDING: today's frame-level proof needs the Mobile export (above)
  and the tester upload (watcher set).

## Next-build items filed (Corey, Dec 2)
- Camera ON/OFF (start/stop scanning) control — tester AND Mobile:
  session lifecycle separate from camera lifecycle; camera OFF by
  default at session start; nothing analyzed/counted/stored while off.
  Filed in ~/workspace/surnia-ocr-test/HANDOFF.md and
  ~/workspace/noctua-1.0/mobile-app/HANDOFF.md.

## Dec 2, ~13:00–13:45 run (listfix build) — Corey: scanned, no hit, no alert

### The export could NOT be pulled — stated plainly
Corey exported from the app and reported it saved to the phone. An
exhaustive pull (Dec 2, ~13:48–13:55 CT, Termux SSH) found NO export
from this run anywhere reachable:
- Phone shared storage: no `surnia-export*.json` in Download or
  anywhere under /storage/emulated/0; no .json file modified today at
  all; no file of any kind in the 12:45–14:00 window outside the
  13:18–13:19 civic APK drops. The newest SURNIA artifacts on the
  phone are the pushed APKs themselves (listfix 11:46, tester
  pipeline 11:48).
- Google Drive (connected account): no `surnia-export` file modified
  today; the tester-uploads folder's newest items remain this
  morning's session.mp4 files (08:27, 598 B; 10:31, 40 B).
So this run's reads (plates, engines, timestamps, list state) are NOT
in evidence and nothing below invents them. Likely fates of the
export: the system file picker's chosen destination isn't visible to
Termux shared storage (e.g. a Drive account on the phone other than
the connected one), or the export never completed. Frame-level proof
of THIS run needs a re-export to Download or the connected Drive.

### Root cause — established from source + the Dec 1 measurements
The listfix build's frame pipeline is still the PRE-Build-11 shape,
and it starves the only engine that has ever produced an exact read
on this phone:

- Mobile `MainActivity.analyzeFrame` (Decider port, Dec 2) runs ON
  the analyzer executor (ocrExec): convert → prepare →
  **`ocr.recognize()` — Tesseract SYNCHRONOUSLY on the analyzer
  thread** → only AFTER Tesseract returns is the frame offered to
  the ML Kit lane (offerToMlKit). CameraX is bound
  KEEP_ONLY_LATEST on that same single thread, so while Tesseract
  grinds, incoming frames are dropped before they are even
  converted. Effective ML Kit offer rate = 1 ÷ Tesseract latency.
- Measured latencies (Dec 1, 17:09 session): Tesseract up to 11.0 s
  per read (and minutes on dark frames in the host benchmark);
  ML Kit 0.2–0.4 s. Exact reads of both hotlist plates on record:
  **8/8 ML Kit, 0 Tesseract** (Tesseract: 12 junk candidates,
  0.20–0.46). So Mobile's Decider rule can be perfect and still
  almost never fire: the decider needs 2 exact reads of the same
  plate within 5 s, but ML Kit is fed seconds apart at Tesseract's
  pace, so a qualifying pair rarely lands inside the window.
- No dark-frame skip exists in Mobile (no FrameLight): a dark or
  noisy frame goes straight into the synchronous Tesseract call and
  stalls the whole pipeline behind it — the 19:21-session failure
  mode (3 reads in 158 s) the tester's Build 11 was built to kill.
- The Decider PORT (Dec 2) brought the tester Build 9 RULE into
  Mobile but kept the old serial PLUMBING. The tester's Build 11
  plumbing is the difference: analyzer only prepares + offers; ML
  Kit and Tesseract each run on their OWN lane behind their OWN
  LatestOnlyGate; FrameLight rejects lightless frames before either
  lane. That is what "the tester worked good" means mechanically.

Classification: **engine/camera pipeline starvation (ML Kit fed at
Tesseract's pace)** — not a decider-window problem (Dec 1 proved the
5 s window works when reads arrive at ML Kit pace), not shown to be
a list problem.

### What could NOT be established for this run
- Whether the hot list was armed (listfix restore): no export, no
  list_ref. The listfix itself is JVM-proven (46 tests incl. the
  restart round-trips) and the hotlist.csv on the phone is intact —
  but this run's list state is unverified, and whether Corey
  installed the listfix APK (pushed 11:46) over the Decider build is
  his action, invisible from here (Android package-visibility
  filtering blocks Termux from reading installed packages).
- Whether the camera produced any plausible candidates at all today.

### Fix shipped in response (same day)
Build 11 pipeline ported into Mobile (decoupled lanes + FrameLight)
and the Patrol ON/OFF switch added — see HANDOFF.md,
"surnia-mobile-patrol.apk".

## Dec 2 sessions — ANALYZED (watcher run, Dec 2, 16:00 CT)

Four Dec 2 tester zips landed in "SURNIA Tester Uploads" and were
downloaded + extracted into this folder: 035116, 082256, 082414,
160018. Headline first: **in EVERY Dec 2 tester session the target
was never set** (session.json target = ""), so the Build 9 decider
never armed and no alert could fire in the tester — regardless of
reads. The exact reads below are real; the "alert" column is the
counterfactual had the target been armed from session start.

### Morning session 082256 (08:22:56–08:24:14, 78 s, 33 reads)
- Engines: ML Kit 16 reads, Tesseract 17 reads. **All 11 exact
  hotlist reads are ML Kit; Tesseract: 0 exact** (again).
- [demo plate 1] (Corey's): first exact 08:22:58.473 (+2.1 s in), second
  exact 08:22:58.886 (gap 0.41 s) → would alert under 2-in-5 s,
  2-in-10 s, and single-read alike. 9 exacts total through
  08:23:59.579. One look-alike: AAD605 (edit distance 1).
- [demo plate 2] (Haley's): first exact 08:23:25.206 (+28.8 s in), second
  exact 08:23:49.427 — **gap 24.2 s: NO alert under the 5 s rule,
  NO alert under a 10 s window either; single-exact-read is the
  only rule that catches this pass.** This is the first observed
  case where the rule choice actually changes an outcome.
- Session 082414 (08:24:14–08:27:24, 13 reads): junk candidates
  only, no hotlist plate in view — no evidentiary weight.

### Afternoon session 160018 (16:00:18–16:00:35, 17 s, ML Kit only)
- 21 reads, ALL ML Kit (Tesseract lane off/idle this session).
- [demo plate 2]: first exact 16:00:22.364 (+4.4 s), second 16:00:23.120
  (gap 0.76 s) → alerts under every rule.
- [demo plate 1]: first exact 16:00:25.658, second 16:00:25.939 (gap
  0.28 s) → alerts under every rule. Look-alike AAD608 x1.
- When ML Kit is fed at its own pace, both plates pair inside a
  second — consistent with the pipeline-starvation diagnosis.

### Early session 035116 (03:51, 68 s, 11 reads)
- Tesseract 6 / ML Kit 5; 6 junk candidates, neither hotlist plate
  in view. No weight except: no junk candidate equaled a hotlist
  string (false-positive check below).

### Session video
session.json in each bundle claims a session.mp4 (082256: 16
frames encoded, 0 dropped), and matching session.mp4 files DO
exist in the Drive folder — but they are 40–598 byte stubs, not
playable video (ffprobe: no moov atom / invalid). The usable
visual evidence is the stills/crops: still-[demo plate 1].jpg and
still-[demo plate 2].jpg in 082256 (and 160018) show both plates read
from real frames. Treat the video pipeline as broken/empty for
Dec 2 until a playable mp4 lands.

### Decider evaluation, updated with Dec 2 (Dec 1 + Dec 2 combined)
- 2-in-5 s (current): catches Dec 1 170938 (gap 4.83 s), 082256
  [demo plate 1] (0.41 s), 160018 both plates. MISSES 082256 [demo plate 2]
  (24.2 s gap).
- 2-in-10 s: identical outcomes on every observed session — the
  one miss is a 24.2 s gap, far outside 10 s. Pure insurance,
  zero observed benefit so far.
- Single exact read: catches everything above PLUS 082256
  [demo plate 2]. False-alert evidence across Dec 1+Dec 2: ~200 candidate
  frames, dozens of unique junk strings, NONE ever exactly equal
  to a hotlist plate; the near misses (AAD605, AAD608, 77YAY)
  are edit-distance 1 and would NOT alert under exact-match.
- **Recommendation (updated):** the Dec 2 miss was NOT a window
  problem — it was (1) target never armed in the tester at all,
  and (2) a genuinely slow second read on one pass. Fix arming
  first (arm the hotlist automatically at session start — the
  Dec 1 late-arming waste repeated on Dec 2 as never-arming).
  On the rule itself: single-exact-read now has its first real
  catch on record and zero observed false positives across two
  days; if Corey wants [demo plate 2]-class passes caught, that is the
  rule that does it. 10 s window is the conservative middle that
  changes nothing observed. Vesper's call: adopt single-exact
  ONLY paired with automatic arming + the look-alike display;
  otherwise keep 2-in-5 s. Corey's decision, unchanged by fiat.

### Phone SSH retry (Dec 2, ~16:02 CT)
Termux SSH works end-to-end (forwarder 10023 → A16). Downloads /
shared storage: NO Dec 2 SURNIA Mobile export anywhere (only the
pushed APKs: listfix 11:46, pipeline, patrol); Movies/SurniaRec
is empty; Android/data is permission-denied. Mobile-vs-tester
frame-level comparison remains blocked on a re-export from the
app (share → Drive/Download). Absence recorded as a finding,
per the watch brief.
