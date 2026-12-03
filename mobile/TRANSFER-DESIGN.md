<!-- VESPER · the evening watch -->
# TRANSFER-DESIGN — SURNIA Mobile hotlist transfer: phone utility, computer sender, demo packet

**Commission:** Corey, Nov 30, 2026 — "We're going to have to get a packet
ready to demo the hotlist transfer… a utility in the apk that they use to
[connect] to the device that's going to be sending the push and configuring
all of that… think through how to deliver, how to make it easy for meat
puppets to set up, and how to show them the tech working in a demo
environment."

**Audience for this document:** the builder who implements it after the
reskin lands, and (in spirit) the police leadership and council members
the demo is performed for. Plain language wins over engineering language
everywhere the two conflict.

**Status:** DESIGN ONLY. No code was changed by this document. Every claim
in §1 is from a read-only audit of the shipped source on Nov 30, 2026.

---

## 1. Audit — what exists today, what is missing

### 1.1 What is genuinely built (verified in source)

| Capability | Where | State |
|---|---|---|
| Ed25519 sign / verify (Bouncy Castle, pure Java — works below API 33) | `Intake.kt` — `ListCrypto.generateKeyPair / sign / verify` | REAL |
| Signed envelope, one format, v1: JSON `{format:"surnia-list-envelope", version:1, source, list_b64, sig_b64}`; signature is over the **exact list-file bytes** | `Intake.kt` — `ListCrypto.buildEnvelope`, `ListIntake.receive` | REAL |
| Verification gate: refuses malformed JSON, bad format, **any version ≠ 1** (QA-COUNCIL-1 D1 fix), missing signature ("unsigned"), no pinned key, bad Base64, and signature mismatch ("tampered or wrong key") | `Intake.kt` — `ListIntake.receive` | REAL, JVM-tested (`IntakeTest.kt`, 5 tests: signed accepted, tampered refused, wrong key refused, bad version refused, unsigned/unpinned/malformed refused) |
| Single intake entry point — dock file loads that arrive as envelopes are routed through the **same** verification as radio deliveries | `MainActivity.kt` — `receiveListEnvelope(...)`; file-picker path checks `ListCrypto.isEnvelope(...)` first | REAL |
| Refusal logging: every delivery, accepted or refused, appended to an on-device intake log (time, claimed source, accepted?, reason) that survives list changes | `Stores.kt` — `appendIntakeLog` / `intake_log.jsonl`; shown on the Settings screen | REAL |
| Prior list stays in force on refusal; a refused list never partially loads (verification completes before `loadHotList` is ever called) | `MainActivity.receiveListEnvelope` | REAL |
| CSV/TSV hot-list loader: header-aware (`plate,state,reason,reference,expires`), positional fallback, quoted-field handling, malformed rows counted and skipped (never fail the load), expired entries load but never match | `Core.kt` — `HotListLoader`, `HotListMatcher` | REAL |
| List screen status: source file name, load time, **hours since load**, arrival path, entry count, expired count | `MainActivity.showList` | REAL (with a labeling caveat — §8.3) |
| Demo of both halves, transport simulated / cryptography real: on-device demo keypair, signed push accepted, tampered push (PLT731→PLT999 swapped after signing) refused | `MainActivity.simulateBtPush` | REAL |
| Demo world: `DemoData.DEMO_CSV` = PLT731 (Sample detective hotlist entry), ABC123 (stolen), XYZ890 (warrant), OLD111 (expired 2020); fed frames ZZQ 204 (non-hit), PLT 731 (hit), KRM 552 (non-hit) | `Core.kt` — `DemoData` | REAL |

### 1.2 What is missing (the work this design commissions)

1. **There is no Bluetooth at all.** The manifest declares CAMERA,
   VIBRATE, ACCESS_COARSE_LOCATION only — **no BLUETOOTH permission**, and
   there is no RFCOMM/BLE code anywhere in the app. KIT.md says it
   plainly: the relay is "designed, not built"; only the delivery is
   simulated. The intake *brain* is done; the intake *pipe* does not exist.
2. **There is no sender.** SPEC §3A assigns signing/packaging to "the
   city-side packaging step, which is kit equipment, not this app." That
   tool was never built. The only signer in existence is the demo keypair
   the phone generates for itself.
3. **There is no computer-side anything** for lists: no key wizard, no
   pairing view, no send log. (The SURNIA Install utility on Goliath is an
   *APK installer*, a different job — it is the delivery pattern to copy,
   not the sender.)
4. **The envelope binds nothing but the list bytes.** No issued-at time,
   no sequence number, no signer identity inside the signature. SPEC §3A
   already names the consequence: a genuine older signed list, replayed,
   is accepted — signing stops *forged* lists, not *replayed* ones. The
   `source` field is a self-claimed label, not an identity.
5. **Trust provisioning is a paste box.** The pinned verification key is a
   free-text field on the Settings screen ("List verification public key —
   pinned at provisioning (Base64, Ed25519)") that an installer is expected
   to paste 44 characters of Base64 into, correctly, by hand. It is
   editable by anyone who can open Settings, and stored as plaintext in
   SharedPreferences (`Stores.kt` — `pinned_key`). This is the single
   biggest gap between the crypto (strong) and the setup experience
   (expert-only), and it is the gap Corey's "meat puppets" remark points
   straight at.
6. **The loaded list does not survive an app restart.** The accepted list
   lives in `MainActivity` fields (`hotEntries`, `listLoadedAt`,
   `listFileName`); `Stores.kt` persists reads, the offload log, and the
   intake log — but **not the list**. Restart the app (or the phone) and
   the list is gone until another load (demo mode re-seeds; a production
   phone just comes up empty). "Prior list stays in force" is true only
   within one process lifetime today. A transfer feature that delivers a
   list the phone then forgets overnight is not a transfer feature.
7. **No transfer UX at all:** no pairing, no discoverability window, no
   progress, no result screen. Intake outcomes surface as a toast carrying
   the raw engine reason string (e.g. "signature verification FAILED
   (tampered or wrong key)") — correct, but written for engineers.
8. **No delivery confirmation path.** The app implements no Bluetooth
   transmit of any kind (by design — see §8). A sender therefore currently
   gets *no* signal back: not "accepted," not "refused," nothing.

---

## 2. The shape of the whole thing (one paragraph)

An agency runs **SURNIA Sender** on one Windows computer (the patrol-room
PC or the car's onboard computer). Sender holds the agency's signing key.
Once — once ever — each phone is pointed at a QR code Sender displays, and
from that moment the phone trusts lists signed by that key and no other.
After that, updates are one button on each side: the officer taps
**Receive a list** on the phone, the dispatcher clicks **Send list** on
the computer, the phone checks the signature, and both screens say in
plain words what happened. No network is involved at any point; the demo
runs in airplane mode to prove it.

---

## 3. Phone-side utility — "List Transfer"

A new **List Transfer** area, reached from the List screen (one tap from
Patrol; do not bury it in Settings — Settings is where the intake *log*
lives today, and officers should never need Settings). All presentation
code; the only new plumbing is §3.4–§3.6.

### 3.1 Status card (always visible at the top of List Transfer)

Shows, in this order, in words:

- **List in force:** "Detective hotlist — 4 entries" (entry count from the
  loaded list; expired entries called out separately: "1 expired — will
  never alert," matching `LoadReport.expiredCount` semantics).
- **Issued:** "Issued Tue 3:15 PM" — from envelope v2 `issued_at` (§6.1).
  For v1/dock lists, which carry no issue time, show **"Loaded Tue
  3:15 PM"** and never the word "issued." (Honesty rule: the phone may
  only claim what the envelope actually says.)
- **Age:** "2 hours old" — computed from `issued_at` when present, else
  from load time, and labeled accordingly ("since it was issued" /
  "since it was loaded").
- **Signed by:** the **fingerprint of the pinned key** (§4.2), e.g.
  "Agency key ···· 7F3A-9C21". Never the envelope's self-claimed `source`
  string presented as identity — until v2 binds a signer name into the
  signature (§6.1), the source label renders as *"says it is: Records
  Division"* if shown at all.
- **Last delivery:** "Yesterday 4:02 PM — accepted" / "— REFUSED (see
  below)," read from the existing intake log (`Stores.kt`).

### 3.2 Receive mode

One large button: **Receive a list now**.

- Tapping it starts a **2-minute receive window**: the phone becomes
  Bluetooth-discoverable for 120 seconds (Android's discoverability
  intent, maximum duration), opens the RFCOMM listener on the SURNIA
  service UUID, and shows a live screen: a countdown ring, "Waiting for
  the sender computer…", and a **Cancel** button. When the window ends
  with no connection, discoverability ends and the screen says so.
  **The phone is never discoverable outside this window.** This is both
  a security property and a sentence the presenter can say out loud.
- First-ever connection from a sender triggers the Android system
  Bluetooth pairing dialog (OS-level, numeric comparison handled by the
  OS). After bonding, later receives skip it. Pairing is a *transport*
  convenience only — the signature check in `ListIntake.receive` remains
  the actual gate; a paired-but-wrong sender still gets refused (§9,
  negative test N3).
- During transfer: sender name (the bonded device's Bluetooth name),
  bytes received / total, and a progress bar. The framing layer (§6.2)
  buffers the **complete** envelope before anything is handed to
  `ListIntake.receive` — a partial envelope is never parsed, never
  loaded.
- On completion the window closes (discoverability off) and the result
  screen (§3.3) replaces it.

### 3.3 Result screens — plain language, one per outcome

The engine already produces a reason for every outcome
(`IntakeOutcome.reason`). The transfer UI maps each to officer language.
The engine string goes in small type underneath ("Details for support:")
— never removed, never the headline.

| Engine outcome (today's strings) | Headline on the phone | Body |
|---|---|---|
| accepted — "signature verified" | **New list is live.** | "184 entries · issued 3:15 PM · signed by your agency's key. The old list has been replaced." |
| "signature verification FAILED (tampered or wrong key)" | **This list was NOT accepted.** | "It was changed after it was signed, or it did not come from your agency's sender. **Your current list is still active.** This refusal has been logged." |
| "unsigned (missing signature)" | **This list was NOT accepted.** | "It arrived without your agency's signature. Unsigned lists are never accepted. **Your current list is still active.** This refusal has been logged." |
| "unsupported envelope version: …" | **This list was NOT accepted.** | "It was made by a newer version of the sender program than this phone understands. **Your current list is still active.** Tell your administrator the sender needs matching software." |
| "no verification key pinned at provisioning" | **This phone is not set up yet.** | "It doesn't know your agency's key, so it can't check any list. Setup takes one scan — see your administrator." (Button: **Set up now** → §4.) |
| "malformed envelope …" (any variant) | **This list was NOT accepted.** | "What arrived wasn't a complete, readable list. **Your current list is still active.** Try the send again." |
| Transfer interrupted / timed out (new, framing layer) | **Nothing was changed.** | "The transfer didn't finish, so no new list was loaded. **Your current list is still active.** Try again." |
| Replay / rollback — v2 sequence at or below highest accepted (§6.1) | **This list was NOT accepted.** | "This list is older than the one already on the phone. Newer lists only. **Your current list is still active.** This refusal has been logged." |

Accepted = green, refused = red, not-set-up = amber — the console palette
the reskin already ports (`Skin.kt`). Every refusal screen carries the
same reassurance sentence, because that sentence *is the product
promise*: a bad list can never leave an officer with no list or a fake
one.

### 3.4 What must be added on the phone (and nothing more)

1. **Bluetooth transport:** RFCOMM server socket on a fixed SURNIA UUID,
   length-prefixed framing (§6.2), active only during the receive
   window. Manifest gains `BLUETOOTH` + `BLUETOOTH_CONNECT` (+
   `BLUETOOTH_SCAN` only if sender-initiated discovery is ever added —
   v1 of this feature does not need it; the phone is the discoverable
   side). **No INTERNET permission is added. Ever.** (§8.)
2. **List persistence:** the accepted list bytes + its metadata (source
   label, arrival path, loaded-at, issued-at/sequence when v2) stored in
   `filesDir` alongside the existing stores, reloaded at startup, so the
   list in force survives restarts. Until this lands, §1.2.6 stands and
   no demo script may claim otherwise.
3. **Envelope v2 verification** (§6.1) in `ListIntake`, keeping v1
   acceptance during transition (see §8.2 for why this needs care — the
   current gate refuses any version ≠ 1, by design).
4. **QR provisioning** (§4) writing the existing `pinned_key` setting —
   same storage, new front door — plus the dual-key slot (§6.3).
5. **The receipt frame** (§6.4) — the one deliberate, narrow exception
   to "the app never transmits," requiring Corey's explicit sign-off
   before build (flagged in §9.4).

Everything else — loader, matcher, intake log, refusal semantics — is
reused exactly as audited. `ListIntake.receive` stays the single code
path for dock envelopes, demo simulation, and real Bluetooth delivery.

---

## 4. Trust provisioning — the QR ceremony (one time, per phone)

Goal: a person who has never seen a cryptographic key gets a phone
trusting the right key, with no typing, and can *see* that it worked.

### 4.1 The flow

1. On the Sender computer, the administrator opens **Agency Key** →
   **Show phone setup code**. Sender displays a full-screen QR code with
   the agency name above it and the key fingerprint below it (§4.2).
2. On the phone: **List Transfer → Set up this phone → Scan the setup
   code.** The camera the app already has (CameraX is already integrated)
   opens with a viewfinder square. Point, done — typically under two
   seconds. The QR payload is a small JSON document:
   `{"format":"surnia-key","version":1,"agency":"<agency label>","pubkey_b64":"<44 chars>","fingerprint":"7F3A-9C21-…"}`.
   QR decoding uses **ZXing** (Apache-2.0, open — consistent with SPEC
   §2's open-components rule; ML Kit stays banned).
3. The phone shows a confirmation screen: **"Trust lists signed by
   [Agency label]?"** with the fingerprint in large type, and the
   instruction: *"Check these characters match the sender computer (or
   the printed key card)."* Buttons: **Trust this sender** / **Cancel**.
4. On Trust: the key is written to the existing pinned-key setting, the
   provisioning event is written to the intake log ("provisioned —
   agency key ···· 7F3A-9C21"), and the status card (§3.1) now shows the
   signer. Total elapsed time for a first-timer: under a minute.

### 4.2 The fingerprint

`SHA-256(public key)`, shown as the first 8 hex characters grouped
`XXXX-XXXX`, uppercase — short enough to read aloud over a radio,
long enough that a demo audience can watch two screens agree. The full
fingerprint (16 chars, `XXXX-XXXX-XXXX-XXXX`) appears on the printed key
card and in Sender's key screen for anyone who wants the longer check.

### 4.3 Fallbacks and rules

- **Fingerprint comparison is the fallback, not a second ceremony:** if
  the camera can't read the code (cracked lens, glare), Sender shows the
  fingerprint and agency label; the phone's setup screen offers
  **"Type the code from the key card"** — a short **setup code**, not the
  raw key: Sender prints a card carrying the QR *and* an 8-character
  one-time setup code; the phone, given the code, still needs the key
  itself from somewhere — so the honest fallback chain is: QR scan →
  reprint/re-display the QR → administrator re-provisions in person.
  **There is no type-the-Base64 path in the officer-facing UI.** The
  existing Settings text field remains for installers only, behind the
  same screen where it lives today, and the runbook never points an
  officer at it.
- **Re-provisioning is deliberate:** if a key is already pinned, **Scan
  the setup code** first shows "This phone already trusts [Agency] ····
  7F3A-9C21. Replace it?" — replacing a key is a two-tap, logged event,
  never a silent overwrite. (This rule exists because of a real hazard
  found in the audit — §8.1.)
- **The printed key card** (Sender generates a one-page PDF/printout:
  agency name, QR, full fingerprint, "keep in the safe" footer) is the
  agency's offline backup of its own public identity. The public key is
  not secret; the card is a convenience, not a vulnerability. The
  *private* key never prints, ever (§5.2).

---

## 5. Computer side — SURNIA Sender (Windows GUI)

Project rule: tools Corey ships to other people are **GUIs, not batch
files**. Sender is a single double-click Windows program — no installer,
no console window, no command line. (Implementation note for the
builder: a single-file C# WinForms/WPF executable is the natural fit —
Windows 10/11 has RFCOMM in the OS (`Windows.Devices.Bluetooth.Rfcomm`),
and Ed25519 comes from the same Bouncy Castle lineage the phone uses, so
sender and phone signatures are testable against each other byte-for-byte.
Keep it dependency-light and portable-folder, in the spirit of the
SURNIA Install utility.)

### 5.1 Main screen — four things, nothing else

1. **The list.** A file well: "Drag the hot-list file here, or **Browse**."
   On selection, Sender parses it with the *same rules the phone uses*
   (CSV/TSV, `plate,state,reason,reference,expires`) and shows the phone's
   own vocabulary back: "184 entries · 2 expired (will never alert) ·
   0 broken rows skipped." If Sender's count and the phone's later count
   disagree, that is visible immediately — the parse logic must be a port
   of `HotListLoader`, not a reinvention.
2. **The phones.** A list of paired phones (Bluetooth name + the unit ID
   the phone reports in its receipt identity, §6.4): "Unit 12 — last list
   Tue 3:15 PM — up to date / 2 sends behind." Checkboxes to send to one
   phone or the whole fleet.
3. **The button.** One large **Send list to checked phones**. Disabled
   until a list is loaded and at least one phone is checked. Nothing else
   on the screen competes with it.
4. **The result.** Per phone, live: *Sending… → Waiting for the phone to
   check the signature… →* **"Unit 12: ACCEPTED — new list is live (184
   entries)"** or **"Unit 12: REFUSED — signature check failed. The
   phone kept its old list."** The words come from the phone's receipt
   (§6.4), not from Sender's optimism: "bytes sent" is never presented
   as "delivered." If no receipt arrives (phone walked away mid-send),
   the row says **"No answer from Unit 12 — check the phone's screen"**
   and nothing stronger.

### 5.2 First-run key wizard — "Create agency key"

Shown once, on first launch, full-screen, three steps:

1. **"This computer will sign your hot lists."** One paragraph: the key
   is how every phone knows a list really came from you. Button:
   **Create agency key**. (Under an "Advanced" disclosure: *Import an
   existing key* — for the second Sender PC / a restored backup.)
2. Sender generates the Ed25519 keypair (same `ListCrypto` semantics as
   `Intake.kt`), shows the fingerprint big, and requires two saves
   before continuing, because the private key is the agency's crown
   jewel:
   - **Backup file** (`.surnia-key`, password-encrypted at rest) saved to
     a location the admin picks — the wizard *recommends in writing* a
     USB stick in the office safe, and says why: "If this computer dies
     without a backup, every phone must be re-set-up with a new key."
   - **Printed key card** (§4.3) — public QR + fingerprint.
   The private key itself is stored on the PC only inside the encrypted
   backup format / OS-protected storage — never as a plaintext file,
   never in the send log, never on screen after this step.
3. **"Now set up each phone"** — the QR screen (§4.1), with a counter:
   "Phones set up with this key: 0" that increments as receipts arrive.
   Button: **Done — go to the main screen**.

Demo mode: Sender ships with a clearly separated **Demo key** (the
packet's demo keypair, §7.1) — loading it switches the
whole window's frame to an amber **DEMO** banner so a demo key can never
be mistaken for the agency key on a projected screen.

### 5.3 Where Sender gets fresh lists

- **Now (v1 of this feature): a local file.** The ACIC MOU reality
  (ACIC-REPLIES-2026-11-25.md; KIT.md item 7): the list file is emailed
  to the agency 4×/day under MOU. The records clerk saves the attachment
  to a known folder; Sender watches nothing and automates nothing — the
  human picks the file (§5.1), sees the entry count change, and clicks
  Send. That is the correct v1: the newest list is a deliberate act.
- **Later (notes only, not in this build):** (a) a watched folder —
  Sender notices the newly saved ACIC attachment and pre-loads it (human
  still clicks Send); (b) the **patrol-computer pattern** Corey described
  Nov 30 — the *computer* polls a secure published URL on a cadence
  (e.g. every 5 minutes) and stages the result for sending. Both keep
  the invariant: **the computer may have a network; the phone never
  does.** The phone-side design in this document does not change one
  line for either future.

### 5.4 Send log

A plain table, kept on the PC (and exportable as CSV): time, list file
name, entry count, envelope issue time + sequence (§6.1), per-phone
outcome exactly as the phone reported it, and the receipt's list hash.
This log plus the phones' intake logs are the two halves of the custody
story — the same two-halves pattern the offload log already uses
(SPEC §3.4).

---

## 6. Protocol changes (v2 envelope, framing, keys, receipt)

### 6.1 Envelope v2 — bind time, sequence, and signer into the signature

v1 signs the list bytes and nothing else (SPEC §3A's named replay hole).
v2 signs a **manifest + list** together:

```json
{ "format": "surnia-list-envelope", "version": 2,
  "source": "<signer label, e.g. 'Cabot PD Records'>",
  "issued_at": "2026-12-01T15:15:00Z",
  "seq": 1042,
  "list_sha256": "<hex, over the exact list bytes>",
  "list_b64": "…", "sig_b64": "<Ed25519 over: manifest-fields || list bytes>" }
```

The signature input is the canonical concatenation of
`issued_at`, `seq`, `list_sha256`, and the list bytes — so changing the
issue time or rolling the sequence back invalidates the signature, and
the phone cross-checks `list_sha256` against the decoded bytes before
verifying. New refusal rules in `ListIntake` (all logged, all keeping
the prior list):

- `seq` **at or below** the highest sequence already accepted from this
  key → refused ("older than the list already on the phone").
- `issued_at` in the future beyond a small skew allowance (5 minutes —
  phones and PCs both drift; the app already thinks in skew terms for
  read records) → refused as malformed-time.
- Expired-*list* handling is unchanged: individual expired **entries**
  still load and never match (loader semantics); the envelope itself has
  no expiry — freshness is the sequence's job.

Sender owns `seq`: a counter persisted with the agency key, incremented
on every signing, never resettable from the UI. Two Sender PCs sharing
one key must share the counter via the key-backup file's metadata, or
the agency designates **one** signing computer (the recommended policy,
stated in the wizard).

### 6.2 Framing — RFCOMM is a stream, envelopes are not

A 4-byte big-endian length prefix + the envelope JSON bytes, one frame
per send, connection closed after the receipt (§6.4) or a 30-second
idle timeout. The phone buffers until the frame is complete or the
connection dies; a dead connection mid-frame produces the "Nothing was
changed" screen (§3.3) and **no intake-log entry** (nothing was
delivered — the intake log records deliveries, and §9 test N5 pins this
distinction). A size ceiling (e.g. 16 MB of envelope) refuses absurd
frames at the framing layer before memory becomes a question on a
$40 phone.

### 6.3 Two key slots — rotation without a flag day

The phone stores **two** pinned keys: *current* and *next* (each with
its fingerprint + highest-accepted-sequence). Intake accepts a list
signed by either; the first list accepted under *next* promotes it to
*current* and retires the old. This is what makes §10's rotation story
possible without re-scanning every phone on the same day. Settings
storage grows from `pinned_key` to a small key record; the QR ceremony
(§4) targets whichever slot the administrator chooses ("Set up" →
current; "Prepare key change" → next).

### 6.4 The receipt — one narrow transmit, flagged for sign-off

Sender cannot honestly show "ACCEPTED" unless the phone says so. The
receipt is a single small frame sent by the phone **on the same RFCOMM
connection, in reply to a list delivery, and at no other time**:

```json
{ "format": "surnia-list-receipt", "version": 1,
  "unit_id": "UNIT-12",
  "outcome": "accepted" | "refused",
  "reason": "<the IntakeOutcome.reason string>",
  "list_sha256": "<hash of the list now in force>",
  "entries": 184, "highest_seq": 1042 }
```

It contains **no read data, no plate from any read, no location, no
history** — only facts about the list the sender itself just sent (the
hash is of the sender's own file). The intake log already records the
same facts on the phone. If Corey does not approve even this, the
fallback is designed and acceptable: Sender's result row permanently
reads **"Sent — check the phone's screen for the verdict,"** and the
officer-facing result screens (§3.3) carry the demo. The rest of this
document works either way; the build plan (§9) sequences the receipt
last so the decision never blocks the pipe.

---

## 7. The demo packet

A physical + digital kit, assembled once, demoed many times. **Demo
material is visibly demo material at every layer** — the demo honesty
rule (SPEC §3A) extends from the crypto to the packaging.

### 7.1 Contents

| # | Item | Notes |
|---|---|---|
| 1 | **Demo phone** — the Galaxy A16, SURNIA Mobile installed (via the existing SURNIA Install utility), demo mode available but the transfer demo run with demo mode's *simulated* buttons **off-limits** (see runbook) | A dedicated demo handset; never Corey's provisioned test phone with his real plate list on it |
| 2 | **Demo laptop** (Goliath or any Windows laptop) with SURNIA Sender installed and the **DEMO key** loaded — amber DEMO banner showing | The demo keypair is generated for the packet, labeled DEMO everywhere, and is **not** any agency's key and not the key in Corey's personal test list |
| 3 | **Demo hotlist file** (`demo-hotlist.csv`) — exactly `DemoData.DEMO_CSV`: PLT731 detective hit, ABC123 stolen, XYZ890 warrant, OLD111 expired | The expired row is a talking point, not filler: "it loads, it shows, it can never alert" |
| 4 | **Tampered demo list** — produced live by Sender's demo-only **"Send a tampered copy"** button (signs the real list, then changes PLT731→PLT999 in the payload — the same mutation `simulateBtPush(tamper=true)` performs today) | Never a pre-made file someone could mistake for a real list |
| 5 | **Demo key card** — printed QR + fingerprint for the DEMO key, watermarked DEMO | For the provisioning moment in the runbook |
| 6 | **The APK** (current release build per `mobile-app/HANDOFF.md`) + SURNIA Install utility | For the "and here's how it gets on a $25 phone" beat if asked |
| 7 | **One-page runbook** (§7.2), printed, laminated if we're fancy | The presenter never improvises the order |
| 8 | A printed **PLT 731 plate card** (the demo plate, large) for the live-camera finale | The fed-frame path also works if the room's lighting defeats the camera |

### 7.2 The one-page runbook (exact order)

**Setup (before the audience arrives):** airplane mode ON on **both**
devices, then Bluetooth turned back ON on both (airplane mode kills
Bluetooth too — turning BT back on while Wi-Fi/cellular stay off *is
the point*, and the presenter says so). Demo phone's list cleared to the
"no list loaded" state. Sender open on the demo list, demo key loaded,
DEMO banner visible.

1. **The problem (30 seconds, no touching anything).** "A hot list is
   only useful if it's current, and getting it onto the phone is where
   every other system phones home to a vendor cloud. Watch the radios:
   both devices are in airplane mode. Nothing in this demo touches a
   network."
2. **Provisioning (the one-time scan).** Presenter taps **Set up this
   phone** on the phone, scans the demo key card's QR, the audience
   watches the fingerprint on the phone match the fingerprint on the
   card, presenter taps **Trust this sender**. *"That is the entire
   setup. No typing, no account, no server. This phone now trusts lists
   signed by this key — and no one else's."*
3. **Money shot A — the clean push.** On the phone: **Receive a list
   now** (the countdown ring appears — "see, it only listens when the
   officer tells it to"). On Sender: **Send list**. Both screens land
   together: Sender shows **"Unit 12: ACCEPTED — new list is live (4
   entries)"**; the phone shows **"New list is live."** Presenter opens
   Patrol, feeds the demo frame (or holds up the PLT 731 card):
   **HIT — PLT 731 — Sample detective hotlist entry**, full-screen,
   buzzing. *"The list arrived 30 seconds ago. The phone has never been
   on a network. It just caught the car."*
4. **Money shot B — the tampered push.** "Now we cheat." Presenter
   clicks Sender's **Send a tampered copy** — and narrates what it does:
   "Same list, same signature — but we changed one plate *after* it was
   signed. This is what a forged list looks like." Phone: **Receive** →
   **"This list was NOT accepted… Your current list is still active."**
   Sender echoes the refusal. Presenter immediately feeds PLT 731
   again: **it still HITs** — the old list never blinked. Then opens
   the intake log on the phone: the refusal, timestamped, with its
   reason, in the permanent record. *"A bad list can't take a plate
   off, can't put a fake plate on, and can't even fail silently. It
   gets refused, the old list keeps working, and the refusal is
   written down."*
5. **Close (the invariants, §8, as four sentences).** No network on the
   phone — it has no internet permission to use. Lists only travel
   *in*; reads only leave in person, at the dock, verified before
   deletion. Every list is signed; every refusal is logged. And the
   whole kit is commodity phones and open source — the agency owns
   every piece of it.

**Fallback (honesty clause):** if the live Bluetooth transfer fails in
the room (RF pairing gremlin, dead battery), the presenter says so,
and falls back to the app's existing simulated-push buttons — with the
standing disclosure, already in the UI copy today, that the *transport*
is simulated and the *cryptography is real*. The demo never silently
substitutes the simulation for the radio.

---

## 8. Security invariants (must hold; the demo says them out loud)

1. **The app has no INTERNET permission.** Not "doesn't use it" — the
   permission is absent from the manifest (verified in the shipped APK,
   and re-verified by `verify-apk.py` on every build). Nothing in this
   design adds it.
2. **Bluetooth carries lists IN only.** The only data the phone ever
   transmits over Bluetooth is the §6.4 receipt — facts about the
   sender's own list — and only if that narrow exception is approved.
   **Reads never leave the phone by Bluetooth. There is no code path
   that sends a read anywhere over any radio.** Reads leave by physical
   offload at the dock, verify-then-delete (SPEC §3.4), unchanged.
3. **Signature verified before acceptance** — the audited
   `ListIntake.receive` gate, unchanged, for every radio delivery. No
   unsigned list is ever accepted over the air. (Dock/USB file loads
   remain a physical-custody path per SPEC §3A; a signed envelope
   arriving by dock is verified through the same gate, as today.)
4. **Refusals are logged** in the on-device intake log (time, claimed
   source, outcome, reason) — the log survives list changes and is
   shown in the app.
5. **The prior list stays in force** until a valid list replaces it —
   on refusal, on interruption, on malformed data, on replay. Once §3.4.2
   lands, this holds across restarts too.
6. **The phone is discoverable only inside a user-started, 2-minute
   receive window.** No always-on listener, no background acceptance.
7. **Production private keys never live on a phone.** (The demo keypair
   the app generates in demo mode is a labeled exception that §8.1
   quarantines; it is not a precedent.)

---

## 9. Where the existing design fights this UX — and the resolutions

### 9.1 Demo mode can silently re-pin the phone to the demo key — REAL HAZARD
`simulateBtPush` writes the freshly generated **demo public key over
`settings.pinnedKeyB64`** and stores the demo **private** seed on the
device (`demoPrivB64`). On a demo handset that's the honest stand-in the
code says it is. On any phone that was ever provisioned with a real
agency key, one tap of "Simulate Bluetooth push" silently replaces the
agency's trust with a key whose private half is sitting in the same
phone's preferences — every subsequent real list would be *refused*
(best case) and the phone would happily accept lists signed by a key it
carries (worst case). **Resolution:** (a) demo pinning writes to a
separate demo slot, consulted only while demo mode is on; the agency
slot is never touched by demo code; (b) turning demo mode on with an
agency key pinned shows a warning naming exactly this; (c) the demo
packet uses a dedicated handset (§7.1.1) as policy *and* code
separation as the real fix. This is Phase 0 work — before any real
provisioning happens anywhere.

### 9.2 The version gate vs. envelope v2
`ListIntake` refuses any version ≠ 1 (the QA-COUNCIL-1 D1 fix — correct
behavior, deliberately strict). Shipping v2 envelopes therefore requires
a coordinated app update *first*: the new app accepts v1 **and** v2
(sequence rules enforced on v2 only — a v1 envelope carries no sequence,
so it gets v1's known replay exposure, stated plainly), Sender switches
to v2-only output once the fleet is updated, and a later app release
retires v1. The demo packet always ships matched Sender + APK versions
so the demo never trips its own gate.

### 9.3 "Staleness" is measured from load, not issue
The List screen's staleness figure is hours since `listLoadedAt` —
SPEC §3.2 describes staleness from the file's *issue* time, but v1
envelopes carry no issue time, so load-time is all the phone honestly
has. v2's `issued_at` (§6.1) closes this; §3.1's labeling rule (never
say "issued" for a v1/dock list) keeps the UI truthful in the meantime.

### 9.4 The receipt vs. "no transmit path"
SPEC §3A says the app "must not implement any Bluetooth transmit path
for reads" — the receipt (§6.4) transmits no reads and is not a reads
path, but it *is* the app's first Bluetooth transmission of anything,
and it should be a named decision by Corey, not a builder's
interpretation. Build order (§10) puts it last; the no-receipt fallback
is fully designed.

### 9.5 `source` is a claim, not an identity
Until v2, the intake log and status screens record the envelope's
self-declared `source`. Any UI (or presenter) that reads "demo-city-
signer" as *proof* of origin is wrong — proof is the pinned key. §3.1
and §4.2 route all identity display through the key fingerprint;
`source` renders only as a claim. (In the log this matters forensically:
log lines should gain the fingerprint of the key that was checked, so a
refusal record shows *which* trust it failed against. Small change, add
it in Phase 0.)

### 9.6 Settings is doing three jobs
Today the pinned-key field *and* the intake log both live on the
Settings screen. The Transfer design moves day-to-day surfaces (status,
receive, results) to the List screen and leaves Settings as the
installer/administrator surface — key slots, log, and the advanced
manual key field. No behavior changes; it's the same data with the
audiences separated.

---

## 10. Production path — from demo packet to a real agency

1. **Key ceremony (30 minutes, two people).** The agency designates its
   signing computer (the one PC rule, §6.1). Two staff run the wizard
   together; both read the fingerprint aloud from the screen and from
   the printed key card and confirm they match; the encrypted key
   backup goes to the safe/USB; the card is filed. Names + date are
   written on the card — the ceremony is a record, not a vibe.
2. **Fleet provisioning.** Each phone: scan the card's QR (§4), confirm
   fingerprint against the card, done. A 20-phone fleet is an afternoon
   of one person walking a room — that sentence is the sales pitch and
   it happens to be true.
3. **Real list source.** The ACIC MOU file flow the agency already has
   (emailed file, 4×/day): clerk saves, Sender loads, counts are
   eyeballed against yesterday's ("184 vs 181 — plausible"), Send.
   Nothing about the phone changes when the list source improves
   (§5.3).
4. **Key rotation (planned, e.g. annually or on staff change).** New
   keypair on the signing PC → QR into each phone's **next** slot
   (§6.3) during any normal shift week → Sender starts signing with the
   new key → first accepted list promotes it fleet-wide, phone by
   phone, no flag day, no phone ever distrusts a mid-rotation list.
5. **Revocation / lost phone.** There is no network path to a phone, so
   there is no remote kill — and the design doesn't pretend otherwise.
   What protects the agency: the lost phone's **reads are encrypted at
   rest** (AES-GCM, Android Keystore — audited in `Stores.kt`) and leave
   only by the dock flow; the **list on it is a copy**, not a source;
   and the agency rotates the key (§10.4) so the lost phone can never
   accept a *future* list — its trust is frozen at the moment of loss.
   (Stated limit: until rotation completes, the lost phone would still
   accept lists signed with the old key — one more reason rotation after
   a loss is a same-week task, and the runbook for it is §10.4.) The
   KIT.md open items ride along unchanged: no maximum-days-between-
   offloads rule and no key escrow exist yet; a totaled/seized car
   procedure is the agency's policy work, flagged in KIT.md item 7.
6. **Personnel change on the Sender side** = key rotation. The key is
   the agency's, not the operator's; the backup in the safe is what
   makes that true.

---

## 11. Build plan (one builder, after the reskin lands) + test plan

Sequenced so every phase ends with a working, demoable artifact and the
full JVM suite + `verify-apk.py` gate green. The reskin builder owns
`MainActivity.kt` presentation right now; Phase 0 starts from their
handed-off tree.

**Phase 0 — Core hardening (JVM-only, no UI, no radio).**
Demo/agency key-slot separation + §9.1 warning; key record with
fingerprints; intake log gains the checked-key fingerprint; **list
persistence** (§3.4.2) + reload-at-startup; envelope **v2** in
`ListCrypto`/`ListIntake` (accept v1+v2, sequence + issued-at rules on
v2). *Exit:* suite green with new tests (T1–T4 below); shipped-APK
permissions unchanged.

**Phase 1 — The pipe.** Manifest Bluetooth permissions; RFCOMM listener
+ framing (§6.2); receive window wired to the existing
`receiveListEnvelope`. A throwaway command-line sender (test harness
only, *not* the product) pushes real envelopes over real Bluetooth to a
real phone. *Exit:* A16 + laptop, airplane mode: signed list lands,
tampered list refused, on hardware — money shots A and B on the bench,
recorded as evidence, before any polish.

**Phase 2 — The phone UX.** List Transfer screen (§3.1 status card,
§3.2 receive mode, §3.3 result screens with the full mapping table);
QR provisioning (§4, ZXing) targeting current/next slots; Settings
re-homed per §9.6. *Exit:* a non-technical tester, given only the
one-page runbook draft, provisions a phone and receives a list
unassisted — timed, observed, runbook fixed where they stumbled.

**Phase 3 — SURNIA Sender (Windows GUI).** Key wizard (§5.2, incl.
encrypted backup + printable key card), main screen (§5.1) with the
`HotListLoader`-ported parser, send log (§5.4), demo key + DEMO banner +
tampered-copy button (demo build flavor only). Receipt handling wired
if §6.4 is approved; otherwise the "check the phone's screen" result
state. *Exit:* Sender ↔ phone interop matrix green (T5), including a
sender-signed list verified by the phone and a phone-demo-key list
refused by a production-pinned phone.

**Phase 4 — The packet.** Assemble §7.1; print the runbook; two full
dress rehearsals timed end-to-end in airplane mode, one of them with a
presenter who didn't build any of it. *Exit:* rehearsal log + the
packet inventory checked against §7.1 line by line.

### Test plan (in addition to the existing 23-test suite staying green)

*JVM / unit:*
- **T1** v2 envelope: valid accepted; `seq` equal → refused; `seq`
  lower → refused; higher → accepted; `issued_at` beyond skew → refused;
  `list_sha256` mismatch → refused; signature over tampered manifest
  field (issued_at edited post-signing) → refused.
- **T2** v1 envelope still accepted by the transition build, logged as
  v1 (and the replay exposure is a *documented* acceptance, not a
  surprise).
- **T3** Key slots: list signed by *next* accepted; promotion on first
  acceptance; old-key list after promotion refused; demo-slot key never
  accepted with demo mode off.
- **T4** Persistence: accept list → simulate restart → list in force,
  metadata intact; refuse list → restart → prior list still in force.

*Negative tests (the ones the demo brags about — all must refuse, log,
and preserve the prior list):*
- **N1** Bad signature (tampered payload — the PLT731→PLT999 mutation).
- **N2** Expired-entry handling is *not* a refusal: a validly signed list
  whose entries are expired loads, counts them expired, never matches
  (regression-guard the loader semantics); a validly signed list that is
  *stale by sequence* (N-replay) is refused — the distinction is a test,
  because it is the distinction presenters will be asked about.
- **N3** Wrong sender key (a different, perfectly valid keypair —
  including the *demo* key against a production-pinned phone).
- **N4** Unsigned envelope; malformed JSON; unsupported version (v1
  regression tests already exist — extend to v2's fields).
- **N5** Interrupted transfer: kill the connection at ~50% of bytes.
  Expected: no intake-log entry, no list change, "Nothing was changed"
  screen; then a clean retry succeeds.
- **N6** No key pinned: receive attempt on an unprovisioned phone →
  the not-set-up screen, refusal logged with that reason.
- **N7** Oversized frame (> ceiling) refused at framing; garbage bytes
  on the UUID refused without a crash; a second simultaneous connection
  during a receive window cannot interleave frames.

*Interop / field:*
- **T5** Sender↔phone matrix: {clean, tampered, wrong-key, replayed}
  × {receipt approved build, fallback build} — Sender's displayed
  outcome must equal the phone's intake-log outcome in every cell.
- **T6** The demo itself, cold, in airplane mode, from the printed
  runbook, by a non-builder — twice. Any step the presenter has to
  improvise gets rewritten in the runbook before the packet ships.

---

*End of design. Companion documents: SPEC.md §3A (the requirement this
implements), KIT.md (the kit this ships in), SETTINGS-AUDIT.md (the
settings surface this re-homes), PHONE-TEST-PLAN.md (the on-phone test
discipline Phase 1 evidence follows).*
