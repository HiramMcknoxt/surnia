<!-- VESPER · the evening watch -->
# SPEC — SURNIA Mobile, v1 proof-of-concept (Variant B in-car app)

Written Nov 28, 2026, coordinator. Base of record:
`../mobile-alpr/MOBILE-ALPR-SCOPE.md` (Variant B addendum + evening
sharpening note) and `../INTERFACE.md` (mobile addendum). Where this
spec and the scope disagree, the scope governs; where the scope flags
an item "not yet designed," this spec designs the PoC version and
labels it **[PoC design]**.

## 1. What this is

An Android app that turns a commodity pay-as-you-go Android phone into
a complete Variant B mobile ALPR unit: the hot list is pushed TO the
phone as a file, the phone runs plate OCR on board, matches locally,
shows a glanceable hit indicator, stores reads encrypted on the
device under the storage mode the deployment chose (see §3.5 —
**Hotlist-only**, the default, discards non-hit reads entirely;
**Store all scans** keeps every read), and gives the reads up only
by physical offload at the shop (dock/USB), verified before the
on-device copy is deleted (verify-then-delete). Reads never travel
over the air.
The app is the engine of the SURNIA Mobile Kit (see KIT.md).

## 2. Design constraints

- **Hardware target:** the $25–$60 prepaid Android class (Android Go
  class CPU/RAM). Low-end is the design point. If the OCR engine
  cannot run acceptably on a constrained profile, report measured
  numbers — never silently retarget to a flagship.
- **Airplane-mode by design:** no IP-network permission is required
  for any path. The demo flow must run with IP networking off.
  (v1 should request no INTERNET permission at all; if the OCR
  library forces one, document why and prove the flow still runs
  offline.) The one radio the app uses is Bluetooth, for signed list
  intake only (§3A) — it carries lists in, never reads out, and every
  list it delivers is signature-verified before acceptance.
- **Open OCR only:** an open-source engine with on-device inference
  (e.g. Tesseract via an Android port, or an Apache-licensed OCR model
  on an open runtime). No cloud recognition. No Google ML Kit.
- **AGPLv3.** SURNIA name held by The Stoic Opposition.

## 3. Screens / flows

1. **Patrol screen (default).** Live camera preview; OCR runs on
   frames on-device. Every candidate is checked against the loaded
   hot list. What happens to a non-hit read is the **storage mode's**
   call (§3.5): in Hotlist-only mode it is discarded immediately —
   never written anywhere; in Store-all mode it is stored silently.
   Either way a small counter tracks reads this shift, and the
   current storage mode is named on the Patrol screen and on the
   app-wide status line. On a match: the **hit indicator** takes over —
   full-screen, high contrast: `HIT`, the plate in large type, and the
   list reason; an audible/vibrate alert is acceptable. One tap
   dismisses back to patrol. Nothing else competes with the hit.
2. **List screen.** Shows the loaded hot list: source file name, load
   time, entry count, staleness (hours since the file's issue time),
   and how it arrived (dock load or Bluetooth push — see §3A).
   "Load list" imports a file (system file picker / USB / share sheet):
   the loader accepts the ACIC MOU file shape — design for a delimited
   text/CSV file with at least plate, state, reason/category,
   case-or-reference, expiry columns; tolerate header rows and extra
   columns; reject and report malformed rows rather than failing the
   whole load. **[PoC design]** the PoC loader accepts CSV/TSV with a
   documented minimal column mapping (see §6) because the exact ACIC
   file layout is the agency's; the mapping lives in one place in code.
3. **Reads screen.** The shift's stored reads (plate, time, hit or
   not), count, and storage used. Rows whose read carries a
   plate-crop still (§4) are marked "plate crop". No network
   actions exist here.
4. **Offload screen.** "Export shift reads" writes one export file
   (JSON, shape in §5) to a user-chosen destination (USB/dock folder
   via the system picker). Flow is **verify-then-delete**: after export,
   the app re-reads the export file, verifies count + a SHA-256 over
   the canonical read records against the on-device store, and only
   then offers "Wipe exported reads." The deletion is per-export (reads not in
   the verified export are never deleted) and is a file rewrite — the
   deletion itself is not attested (the settled phrasing from the
   Round-1 wording settlement, as carried in KIT.md and
   VARIANT-DECISION.md). The export event (time, count,
   hash) is recorded in an on-device offload log that survives the deletion
   — the device's half of the chain-of-custody record.
5. **Settings screen.** Human UI, operable by a non-programmer
   installer: Unit ID (e.g. UNIT-12); officer/agency label; list
   source note (where the file comes from — free text + last-loaded
   file); on-device retention days (default 14, hard cap 150 per
   Ark. Code §§ 12-12-1801–1808, computed from capture time); storage
   cap with oldest-first purge of non-hit reads (hits are never
   auto-purged); **storage mode** (below); offload method label
   (USB/dock); demo mode toggle. Settings persist across restarts.

   **Storage mode (Dec 2, 2026 — the both-ways setting).** SURNIA
   Mobile supports BOTH storage postures, chosen per
   device/deployment in Settings — never hard-coded:
   - **Mode A — Hotlist-only (the Mobile default).** Every
     candidate is checked against the loaded hot list; hits are
     recorded and alerted; **non-hit reads are discarded
     immediately** — no text record, no image, nothing written.
     Retention and cap govern the hits that are kept.
   - **Mode B — Store all scans (deliberate opt-in).** Every
     candidate plate read is stored (text record + plate-crop
     still, §4), encrypted at rest, under the retention days and
     storage cap above, and is queryable later via Janus under
     the tiered framework — Tier 2 contemporaneous queries, Tier 3
     historical searches only with a prior warrant or court order.
     The mode changes what is KEPT; it never changes those gates.
   - **The recommendation (Corey, Dec 3, 2026): capability yes,
     recommended no.** Mode B is a real capability and it is
     disclosed here rather than hidden — a patrol phone *can*
     store all scans — but it *shouldn't*: Mode A is both the
     shipped default and the recommended posture, and choosing
     Mode B is a deliberate per-deployment decision, made on the
     record, under the bounds above (on-device only, encrypted,
     plate-crop stills ≤320 px, 14-day / 5,000-record cap, hits
     exempt from purge). *History: Nov 30, 2026 — the hybrid
     position (mobile storage preferred OFF, kept technically
     possible if a deployment requires it); Dec 2, 2026 — both
     modes built as a per-device setting; Dec 3, 2026 — a brief
     same-night direction to make store-all the default was
     refined by Corey himself before it shipped ("they can, but
     they shouldn't"). The shipped default never changed.*
   The setting persists across restarts, takes effect immediately
   when changed (the very next read), and the current mode is
   shown on the Patrol screen and the app-wide status line and
   recorded in every export (§5) — the device's posture is
   auditable at a glance.
6. **Demo mode.** Seeded demo hot list + demo frames so the whole flow
   runs at a launch table with zero real data. Demo list contains
   **PLT 731** (Sample detective hotlist entry — the canonical demo
   hit from the console's sample world) plus a handful of other Sample
   plates. Demo mode can run OCR against bundled sample plate frames
   (fed frames through the same OCR pipeline) so the flow works on an
   emulator whose camera cannot see a plate. Demo stages carry the kit
   story labels: **Unbox → Load list → Patrol → Hit → Dock → In the
   database** (the last stage is the verified export file, labeled as
   what Janus ingest will consume).

## 3A. Bluetooth list push (design input, Corey, Nov 28, 2026 ~21:42 CT)

The decision paper's single open axis — in-shift list freshness vs.
dock-only sync — gets a car-local answer: **the phone stays
network-silent in every variant** (no SIM, no plan, no outbound
anything). The car's **onboard computer** (an existing MDC, or a small
dedicated box) is the networked device: it receives the ACIC list
file on the 4×/day cadence and **relays it to the phone over
Bluetooth**. Reads never leave the phone except by physical offload
at the shop — Bluetooth carries lists IN, never reads OUT; the app
must not implement any Bluetooth transmit path for reads.

**Safeguard — signed lists, verified before acceptance (hard
requirement).** Bluetooth is a radio anyone in range can attempt. An
unsigned push channel is an injection hole: a forged list could
suppress real plates or inject fake hits. Therefore:

- Every list delivered over Bluetooth must be **cryptographically
  signed by the city side** (the signer is whoever the city designates
  to issue list files — the same authority that hands the file to the
  dock; signing happens where the ACIC file is received and packaged).
- The app holds the city's **public verification key, pinned at
  provisioning** (entered/shown in Settings by the installer; never
  fetched over any channel). Settled caveat (the same Round-1 wording
  settlement VARIANT-DECISION.md carries): do not read "pinned key"
  as tamper-proof — in the PoC the verification key is an editable
  field in Settings, entered by whoever sets up the phone;
  production key provisioning, edit-protection, and rotation are
  undesigned.
- **Replay / rollback limit (same settlement, as stated in
  VARIANT-DECISION.md):** the current envelope signs the list bytes
  only — there is no issued-at time and no sequence number yet — so
  signed lists can be replayed or rolled back within their validity
  window: a genuine older signed list, re-delivered, would be
  accepted. Signing stops *forged* lists; it does not yet stop
  *replayed* ones, and a replayed list could suppress plates added
  since. Fix direction, as in the decision paper: bind a monotonic
  sequence number and issued-at time into the signed envelope, and
  refuse any envelope at or below the highest sequence already
  accepted.
- The app **verifies the signature before accepting ANY
  Bluetooth-delivered list**. Verification failure — unsigned,
  tampered, wrong key, malformed envelope — means the list is
  **refused**, the refusal is recorded in an on-device intake log
  (time, claimed source, failure reason), and the previously loaded
  list stays in force. A refused list never partially loads.
- Dock/USB file loads (§3.2) travel a physical custody path and are
  accepted as files; a department may apply the same signature check
  to dock loads, and the loader must not object if a dock file arrives
  signed. The signature requirement is mandatory for the radio path,
  where there is no custody.
- Signature scheme: an Ed25519 signature over the exact list-file
  bytes, carried in a small envelope (detached signature file or a
  header block — one format, documented in code, produced by the
  city-side packaging step, which is kit equipment, not this app).
- **Demo honesty rule:** demo mode shows both halves ONLY if the
  verification is genuinely implemented — a properly signed demo list
  accepted, a tampered or unsigned list refused, both through the same
  code path a real Bluetooth delivery uses (the transport may be
  simulated on an emulator; the cryptography may not). If genuine
  verification does not land in v1, this section stands as the hard
  production requirement and BUILD-REPORT.md names it as
  not-yet-implemented. The check is never faked, stubbed to "pass,"
  or simulated in the demo.

## 4. Read record (on device)

Per INTERFACE.md mobile addendum + Janus `POST /reads` fields:
`plate` (canonical), `plate_raw` (as OCR'd), `state` (if read, else
null), `conf` (OCR confidence), `cam` (= the unit's camera id, e.g.
`MOB-UNIT-12`), `sensor_class: "mobile"`, `unit_id`, `ts` (device
capture time, ISO-8601 UTC), `cam_ts` (same source as ts on a phone),
`gps_ts` **[PoC design]** — GPS time captured alongside device time as
the Variant B timestamp-trust cross-check the scope calls for;
`event_id` (UUID minted on device), `hit` (bool), `hit_reason`
(list reason when hit), `list_ref` (which loaded list file/entry
matched). Stored encrypted at rest (AES-GCM, key in Android Keystore).

**Which reads exist at all is the storage mode's decision (§3.5):**
in Hotlist-only mode only hits become records; in Store-all mode
every candidate read does. Retention (from capture time) and the
storage cap apply to the records that exist; hits are never
auto-purged by either.

**Plate-crop still (Dec 2, 2026).** Every stored read also carries
a **plate-crop still**: a JPEG of the plate region ONLY — the
recognized plate text's area of the frame, cropped and downscaled
to at most 320 px wide at quality ~60 (low tens of KB) — never the
full frame and never a vehicle image. Hits carry their crop in
BOTH modes (it is the hit's evidence); in Hotlist-only mode a
non-hit leaves no still because it leaves nothing at all. Stills
are stored encrypted at rest alongside their records (companion
blob, same AES-GCM discipline and key), under the SAME retention
and cap rules: a still dies with its record — purged, capped, or
wiped, they go together. In the export (§5) stills ride as a map
from `event_id` to Base64 JPEG, so a stored scan is verifiable
downstream: in Janus, a queried plate shows its crop.
Chain note: Sentinel entries never contain plate text (keyed HMAC
`plate_ref` only) — that hashing happens server-side at ingest; the
device stores plate text because the device IS the originating sensor,
and the export file is a custody artifact, not a chain entry. Stated
here so nobody "fixes" it the wrong way.

## 5. Export file shape

One JSON file: `{kit: "surnia-mobile", version: 1, unit_id,
exported_at, storage_mode: "hotlist_only" | "store_all",
list_ref: {file, loaded_at, entries}, reads: [ <read
records as §4, minus on-device-only fields> ], stills: { <event_id>:
<base64 plate-crop JPEG>, … }, sha256: <hash over the
canonical reads array>}`. The export names the storage mode the
device ran under — a hotlist-only export with few reads is a mode,
not missing data. The `reads` array elements are shaped so a
thin ingest bridge can POST each to Janus `/reads` unchanged in the
fields Janus knows (ts, cam, plate, plate_raw, state, conf, cam_ts,
event_id) with sensor class + unit id carried as the mobile addendum
requires. The bridge itself is server-side kit equipment (KIT.md),
not part of this app.

## 6. Hot list file (PoC mapping)

Minimal accepted format: delimited text (CSV or TSV), optional header.
Columns, by header name when present, else by position:
`plate, state, reason, reference, expires`. Plate matching is
canonical (uppercase, spaces/hyphens stripped) — the same
canonicalization Janus applies. Expired entries load but never match,
and the list screen reports how many loaded entries are expired.

## 7. Performance budget (measure, don't assert)

On the constrained emulator profile (≤2 GB RAM guest, 2 vCPU, API 30
Android Go-class image if available): report OCR latency per frame
(median + p90), sustained reads/minute on fed frames, and app memory
footprint. No pass/fail threshold is invented here — v1 reports the
numbers; the launch material quotes them as measured.

## 8. Explicitly out of scope for v1

Live streaming of reads (forbidden by Variant B, not deferred);
any phone-side cellular/Wi-Fi list channel (the freshness axis is
answered by the Bluetooth relay in §3A — the phone itself never joins
a network); any Bluetooth path that carries reads OUT (forbidden, not
deferred); iOS; multi-officer accounts; the server-side
ingest bridge (kit equipment, specced in KIT.md only); production
hardening (key attestation, MDM, tamper evidence) — named as
production work in BUILD-REPORT.md, not silently absent.

## 9. Done criteria

APK builds and installs; on the constrained emulator profile (and real
hardware if reachable) the demo flow runs end to end with networking
off: list load → live-or-fed-frame read → hit indicator on PLT 731 →
export file produced → verify passes → wipe offered/executed. Measured
OCR numbers in BUILD-REPORT.md. Anything short of this is reported as
the furthest honest state, with the blocker named precisely.
