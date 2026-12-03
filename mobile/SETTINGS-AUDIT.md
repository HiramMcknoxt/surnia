<!-- VESPER · the evening watch -->
# SETTINGS AUDIT — SURNIA Mobile app Settings screen

**Run:** Nov 29, 2026 (demo-readiness package, Corey's overnight directive).
**Subject:** the Settings screen of the current build, APK SHA-256
`9edf93e1f7bceb4b644ba80e8360b0473e3ad8587bc6fb73b3059681ef1921bb`
(Round 6), source in `app-src/app/src/main/java/org/stoicopposition/surnia/mobile/`
(`MainActivity.showSettings`, `Stores.kt` `SettingsStore`, `Core.kt`,
`Intake.kt`).
**Method:** every field traced from the screen to its store key to every
consumer in source; every JVM-reachable effect re-executed (suite run cold
Nov 29, 2026: **OK (23 tests)**; seven-part `verify-apk.py` gate on the
shipped artifact: **PASS**). `SettingsStore` itself wraps Android
SharedPreferences and is not JVM-reachable; persistence for it is
source-verified (below), and every effect *of* its values that is pure
logic is JVM-tested.

## Persistence mechanism (all fields)

All Settings values live in one SharedPreferences file, `surnia_settings`;
every setter writes immediately (`edit().put…().apply()`), which is the
Android-standard durable store — values survive process death and device
restart. The intake log and offload log are separate append-only files
(`intake_log.jsonl`, `offload_log.jsonl`) in app-private storage; the
offload log survives read wipe by design (SPEC §3.4).

## Field-by-field verdicts

| # | Field (screen label) | Store key / default | Persists | Takes effect — consumer(s) | Evidence |
|---|---|---|---|---|---|
| 1 | Unit ID | `unit_id` / `UNIT-12` (blank save → `UNIT-12`) | Yes | Header status line; `camId = "MOB-<unitId>"` stamped on every read record; export `unit_id` and export filename `surnia-export-<unitId>.json` | Source: `MainActivity.updateStatus`, `onOcrResult`, `doExport`; `Stores.kt` `camId` |
| 2 | Officer / agency label | `agency` / `""` | Yes | Header status line (`agency unset` when blank) | Source: `updateStatus` |
| 3 | List source note | `list_note` / `""` | Yes | List screen "Source note:" line | Source: `showList` |
| 4 | Retention days — non-hit reads | `retention_days` / 14, coerced to 1..150 in both getter and setter | Yes | `applyRetentionAndCap()` runs at `onCreate`, after **every** read is added, and on Settings save → `Retention.purgeable` drops non-hit reads older than N days **from capture time**; hits are never retention-purged | JVM test `retentionPurgesOldNonHitsOnly` (20-day-old non-hit purged at 14; same-age hit kept; fresh non-hit kept) + source |
| 5 | Storage cap (max stored reads) | `storage_cap` / 5000 | Yes | Same funnel → `Retention.overCap` purges oldest non-hits first until the store is at cap; hits never purged | JVM test `storageCapPurgesOldestNonHitsOnly` + source. **Edge, disclosed:** the cap has no lower-bound coercion (unlike retention's 1..150): entering 0 or a negative purges *all* non-hit reads at the next apply — which includes the Save tap itself. That is what the label literally asks (max stored reads = 0), hits still survive, and non-numeric text falls back to 5000. Recorded here so it is a known behavior, not a surprise; a `>= 1` clamp is a one-line pilot-hardening candidate, deliberately not a night-before-demo rebuild. |
| 6 | Offload method label | `offload_label` / `USB / dock` (blank save → `USB / dock`) | Yes | Offload screen heading "Offload — <label>" | Source: `showOffload`. A label by SPEC §3.5 design — the offload itself is the system file picker; the label names the department's method on the custody screen. |
| 7 | Demo mode toggle | `demo_mode` / false | Yes | At `onCreate` and on Settings save: seeds the demo hot list (`DemoData.DEMO_CSV` — PLT 731 + 3 more, 1 expired); header gains the DEMO tag + kit-stage line and the demo location/unit line; List screen gains the two Bluetooth-push simulation buttons | **Runtime-proven** in the streamed Appetize sessions (toggle + save → list loaded, header updated) — cited, not re-proven here. JVM: `demoListLoadsWithExpiredCounted`, `plt731IsTheCanonicalHit`, `expiredNeverMatchesAndNonHitIsNull`. **Observed behavior, disclosed:** turning demo mode OFF does not unload an already-loaded list — the loaded list stays in force (its source file name, `demo-hotlist.csv`, stays visible on the List screen) until another list loads or the app restarts with demo off and a list is loaded. Consistent with the app's list-in-force doctrine (a refused intake never clears the list either). |
| 8 | List verification public key — pinned at provisioning | `pinned_key` / `""` | Yes | The sole gate on signed intake: `receiveListEnvelope` → `ListIntake.receive(envelope, settings.pinnedKeyB64)`; blank key, wrong key, tampered bytes, unsigned envelope, or non-v1 envelope are all refused and logged, prior list stays in force | JVM `IntakeTest` (5 tests: `signedListAccepted`, `tamperedListRefused`, `wrongKeyRefused`, `unsignedAndUnpinnedRefused`, `unsupportedEnvelopeVersionRefused`). **Standing disclosure (QA-COUNCIL-1 A-1, carried by QA-COUNCIL-2):** the key is an editable plaintext Settings field — the provisioning model is Corey's call; the disclosure wording stands in KIT.md and VARIANT-DECISION.md. **Demo note:** the simulated-push buttons generate a demo keypair on first use and auto-pin its public half into this field (overwriting what was there) — demo mode only; KIT.md scopes the demo seed/key exception to demo phones. |
| 9 | Intake log (view, not an input) | `intake_log.jsonl` | Yes (file) | Every envelope receipt — accepted or refused — appends one line via `receiveListEnvelope`; Settings shows the last 20 lines | Source: `MainActivity.receiveListEnvelope`, `ReadStore.appendIntakeLog`, `showSettings` |

Not a UI field: `demo_priv` (demo signer seed) persists alongside, so the
demo keypair is stable across restarts; production keys never live on the
phone (Intake.kt header).

## Completeness against SPEC

SPEC §3.5 promises exactly: Unit ID; officer/agency label; list source
note; retention days (default 14, cap 150, from capture time); storage cap
(oldest-first purge of non-hits, hits never auto-purged); offload method
label; demo mode toggle; "Settings persist across restarts." The screen
carries all seven, plus the SPEC §3A pinned-key field and intake log.
**No promised field is missing; no field on the screen is decorative** —
each one is read by at least one consumer outside the Settings screen
itself (fields 2, 3, 6 are display labels *by spec*, and they render
where the spec puts them).

## Verdict

**No settings fix is required; no rebuild was made.** The demo-day
landmine class the audit hunted — a field that saves but does nothing —
does not exist in this build. Two behaviors are disclosed above rather
than fixed (storage-cap lower bound; demo-off list persistence), plus
the standing A-1 key disclosure. All three are recorded here and in
DEMO-READY.md so none of them is discovered mid-demo.
