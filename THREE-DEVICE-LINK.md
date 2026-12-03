<!-- VESPER · the evening watch -->
# THREE-DEVICE-LINK — SURNIA patrol data plumbing: scanner, tablet, city phone

Corey's direction, Dec 2, 2026 (~21:13 CT): *"We need to think through
a way to push the data from one device to another, and I'm thinking
from a 3rd. So if the police have city issued phones that gets the
list push to either push to the tablet and the phone or to both
devices and the phone can upload its scans to the cop's phone and we
need an interface to be able to plumb all that together."*

**Status: DESIGN ONLY.** No code was changed by this document. It
extends the decided two-device patrol system (`mobile-app/UX-VISION.md`,
Nov 30) and the fixed-node custody protocol (`FIXED-NODE.md`, Dec 1)
to three nodes, and it builds on the list-transfer design
(`mobile-app/TRANSFER-DESIGN.md`) rather than replacing it: the signed
envelope, the QR trust ceremony, and the refusal semantics are reused
exactly as designed there.

**One deliberate amendment, named up front.** `SPEC.md` §3A and
Round 9 held that reads never leave the scanner except by physical
offload at the dock, and that Bluetooth never carries reads. Corey's
Dec 2 direction supersedes the first half for this architecture: scan
bundles now move scanner → city phone (directly, or relayed by the
tablet) over the **local Wi-Fi link**. What does **not** change:
Bluetooth still never carries reads (it carries alerts, list deltas,
acks, and receipts — small payloads only); the scanner still has **no
INTERNET permission and no upload path of any kind** — every transfer
is to a paired fleet device in the same car, over local links; and the
wipe rule is not weakened by the new path, it is extended across it
(§4.3: only the final signed ingestion receipt authorizes a wipe — a
relay's "got it" never does). The dock pull (Round 9 §8) remains as
the at-station fallback and the test-rig path.

---

## 1. The three node roles

| Role | Device | Connectivity | Holds | Never does |
|---|---|---|---|---|
| **Scanner** | SURNIA Mobile phone on the mount (the A16 class device) | Local links only. No SIM dependence, no INTERNET permission — the manifest is the proof | Current hotlist (versioned), its own scan store (encrypted at rest), queued export bundles | Talk to any network; accept an unsigned list; wipe a bundle without a verified ingestion receipt |
| **Tablet** | Janus console (tablet APK / browser build) | Local links only | Console state, hit display, a byte-identical copy of the current signed list package (relay cache), relay queue for bundles | Originate or alter a list (it can *carry* and *re-serve* a signed package; it cannot sign); mark a bundle ingested |
| **City phone** | Officer's city-issued phone, running the Janus companion app (§8, Q1) | **The only connected node:** cellular/Wi-Fi uplink when available + local links to the other two | The list-source role (§2.1), the uplink queue, ingestion receipts in transit down | Hold a list-signing key in v1 (it carries signed packages; signing stays at the station packaging step, §2.2); alter a bundle in transit |

A fourth, off-car role completes the picture and already exists in
the design corpus: the **station** — SURNIA Sender (the packaging /
signing step, TRANSFER-DESIGN §5) and the central Janus ingestion
point (the FIXED-NODE server role). The station is not a patrol node;
the city phone is its field arm.

### 1.1 Identity and pairing (one ceremony, three devices)

Pairing reuses the TRANSFER-DESIGN §4 pattern — QR, no typing — and
generalizes it from "phone trusts a key" to "the car's devices trust
each other":

- Each device generates an **Ed25519 device identity key** at first
  setup and has a human name: role + unit (e.g. `Scanner — Unit 12`,
  `Tablet — Unit 12`, `City phone — Officer Reyes, Unit 12`). Names
  are set once at pairing and shown everywhere the device appears.
- The **tablet hosts the pairing ceremony** (it has the big screen
  and the Link panel, §6): it displays a QR carrying its identity
  pubkey + role + unit name. The scanner scans it (camera already
  integrated), then displays its own QR for the tablet (or the city
  phone) to scan back. Mutual scan = mutual trust. The city phone
  pairs the same way, with either device.
- Pairing records are stored on each device: peer pubkey, role, name,
  paired-at time. Unpairing is a deliberate, logged action on either
  side. A device accepts link traffic **only** from paired peers —
  pairing is the admission gate; signatures (§2.2, §4.3) remain the
  content gate, so a paired-but-wrong sender still cannot forge a
  list or a receipt.
- The agency list-signing key is provisioned exactly as
  TRANSFER-DESIGN §4 already designs (QR from Sender / key card, two
  key slots for rotation). This spec adds one more pinned key on the
  scanner: the **ingestion key** — the station server's public key,
  against which wipe-authorizing receipts are verified (§4.3). It is
  provisioned in the same ceremony, from the same key card family.

---

## 2. The list, as a versioned signed unit

### 2.1 The list source is a role, not a device

Reality (ACIC-REPLIES-2026-11-25.md): under the MOU, the hotlist file
is **emailed to the agency 4×/day** — there is no live feed. So the
design treats **list source** as a role: *whichever fleet device most
recently received a complete, validly signed list package and holds
the newest version.* In the standard shift flow that is the **city
phone** (it has the mailbox and the uplink). If a list was loaded
onto the tablet at the station (dock/USB, or from Sender in the
patrol room), the tablet is the source until the city phone produces
a newer version. The scanner is never a source. Version comparison
(§2.2) — never device seniority — decides who is current, and the
Link panel (§6) shows which device currently holds the source role.

### 2.2 The package: envelope v2, adopted and named

The list package is the TRANSFER-DESIGN §6.1 **envelope v2**,
unchanged in cryptography: Ed25519 signature over
`issued_at ‖ seq ‖ list_sha256 ‖ list bytes`, verified before
anything loads, refusal logged, prior list always stays in force.
This spec adds the naming the three-device flow needs:

- **List version ID** = `L<seq>` plus the first 8 hex of
  `list_sha256`, displayed as e.g. `L1042 · 9f3ac21e`. Every device,
  screen, log line, and scan record in this spec means this when it
  says "list version."
- The package header shown on receipt (all from the signed manifest,
  never from a carrier's claim): version ID, `issued_at`, entry
  count, expired-entry count, signer fingerprint.
- **Deltas:** a delta package is the same envelope shape with
  `base_seq` set: it carries the full manifest for the *new* version
  plus add/remove entry sets against `base_seq`. A receiver whose
  current `seq` equals `base_seq` may apply it; the result must hash
  to the new `list_sha256` or the delta is refused whole (the prior
  list stays in force — atomicity is verified, not hoped for). A
  receiver on any other base requests the full package instead.
  Deltas exist to make Bluetooth a real list path (§3); full packages
  are always available over Wi-Fi.

### 2.3 Distribution flow

Push paths, all carrying the identical signed package bytes (a relay
re-serves the package byte-for-byte; the signature verifies no matter
who carried it — carriers are untrusted transport):

1. **City phone → scanner** (direct; the standard shift-start push).
2. **City phone → tablet → scanner** (relay; the tablet caches the
   package and re-serves it — used when the scanner is out of the
   city phone's Bluetooth range or its Wi-Fi association is with the
   tablet).
3. **Tablet as source → scanner and/or city phone** (the list was
   loaded on the tablet at the station; the city phone accepts it as
   a carrier copy and may forward it onward, still byte-identical).
4. **City phone → tablet** (so the console displays against the same
   version the scanner is checking — the console's list-version
   display is a display of record, not a second list).

Rules:

- **Per-device acknowledgment.** Every receiver answers with a list
  ack (small frame, §3): version ID now in force, entry count,
  outcome (accepted / refused + reason). The sender's Link panel (or
  companion equivalent) shows per-device ack state; "bytes sent" is
  never presented as "delivered" (TRANSFER-DESIGN §5.1's rule,
  generalized).
- **Atomic swap.** The receiver buffers the complete package, verifies
  signature + hash (+ delta base, if a delta), persists it to the
  staged slot, and only then swaps it into force. Scanning continues
  against the old version throughout; a failed, partial, or refused
  package changes nothing. (Dependency, already specced: list
  persistence across restarts — TRANSFER-DESIGN Phase 0. A list that
  evaporates overnight cannot participate in this flow.)
- **Every scan record is stamped with the list version it was checked
  against.** The read record's existing `list_ref` field (SPEC.md §4)
  is bound to the version ID at capture time. A hit, a non-hit, and a
  later Tier 2/Tier 3 review can all answer "against which list, as
  issued when, signed by whom" from the record itself. A bundle whose
  records span a mid-shift list swap carries both versions in its
  manifest, per record.
- **Staleness is displayed, not hidden.** Janus shows per-device list
  version + issued-at + age; a device running a version older than
  the newest version any node in the car holds gets a **stale
  warning** on the Link panel, and a scanner whose list is older than
  a configurable threshold (default: 8 hours — two missed ACIC cycles)
  shows the same warning on its own List screen. Stale never blocks
  scanning; it is a fact the officer can see.

---

## 3. Transports — both, always (the options principle)

Per Corey's standing rule, both transports are real, supported, and
tested; neither is a stub. Selection is automatic, by payload:

| Payload | Size class | Default transport | Fallback |
|---|---|---|---|
| Hit alert (text) | < 1 KB | Bluetooth — immediate | Wi-Fi if BT is down |
| List ack / hop ack / receipt | < 1 KB | Bluetooth | Wi-Fi |
| List delta | ~1–50 KB | Bluetooth | Wi-Fi |
| Plate crop on a hit (≤320 px, ~4–13 KB) | ~10 KB | Wi-Fi if up, else Bluetooth | The other one |
| Full list package | ~50 KB–2 MB | Wi-Fi | Bluetooth, chunked (slow but real) |
| Scan bundle (esp. store-all mode with stills) | MBs | Wi-Fi only | Queue until Wi-Fi exists — never Bluetooth, never cellular-from-the-scanner |

- **Bluetooth** = the small-payload channel: RFCOMM framing as
  designed in TRANSFER-DESIGN §6.2 (length-prefixed frames, complete
  frame buffered before parsing). It is the always-available path —
  no association, no hotspot, works in a dead zone because it never
  needed a network.
- **Local Wi-Fi** = the bulk channel: a WPA2 hotspot / Wi-Fi Direct
  group among the car's devices. **Host priority: city phone >
  tablet > scanner.** The city phone hosts when present (it is the
  gateway and usually the strongest radio); in two-device mode the
  scanner hosts, per the decided UX-VISION form (tablet joins the
  phone's hotspot); if the tablet is the only larger device present
  it may host for the scanner. Host duty is a Link-panel-visible
  fact, and re-hosting on a device joining/leaving is automatic.
  Joining a local hotspot does **not** give the scanner internet: the
  app holds no INTERNET permission, so the OS has nothing to route —
  the link is a pipe between paired devices, and the spec requires
  the "no-internet network, stay connected" OS prompt to be handled
  once at pairing, not fought per shift (vendor weirdness is absorbed
  by the system, per the runs-on-anything rule).
- **Zero cell signal changes nothing in the car.** Every flow in
  §§2, 4, 5 works with no coverage at all. The only thing coverage
  gates is the city phone's onward forwarding (§4.2, step 4), which
  is store-and-forward by design. The full mid-shift signal-loss
  behavior — queueing, display, recovery — is specified in §4.5.
- Sessions on both transports are authenticated to paired device
  identities (§1.1) and encrypted (Bluetooth link encryption on the
  bonded link; TLS-equivalent session on the Wi-Fi link keyed from
  the pairing exchange). Encryption is defense in depth — the
  signatures in §§2.2 and 4.3 are what make content trustworthy even
  if a transport is someday shown weak.

---

## 4. Scan upload flow — store-and-forward custody, receipt-gated wipe

### 4.1 The bundle (unchanged shape, one addition)

Bundles are the Round 9 export bundles: ZIP + manifest (`export.json`)
+ per-image hashes, self-verified before they are offered for
transfer, contents governed by the scanner's storage mode in force at
capture time — **hotlist-only** (Mode A: hits with their plate stills;
non-hit reads are never in the bundle because they were never kept)
or **store-all** (Mode B: encrypted records + ≤320 px plate-crop
stills, 14-day retention / 5,000-read cap, hits exempt from the cap).
One addition: the manifest gains `prev_bundle_sha256` — each bundle
names the hash of the scanner's previous bundle, making the scanner's
export history an append-only hash chain that any gap or substitution
breaks visibly at ingestion.

**Which mode should a scanner run? (Corey, Dec 3, 2026 —
capability yes, recommended no.)** Store-all is a real, disclosed
capability — a patrol phone *can* keep every scan, on-device only,
under the bounds above — but the shipped default and the
recommended posture is **hotlist-only**. Store-all is a deliberate
per-deployment choice, not the recommendation ("they can, but
they shouldn't"). History: the Nov 30, 2026 hybrid position set
mobile storage preferred OFF with the capability kept; both modes
were built Dec 2, 2026; this clarification was recorded Dec 3,
2026, after a brief same-night direction to flip the default was
refined by Corey before it shipped. The default never changed.

### 4.2 The path up

1. **Scanner → city phone** (Wi-Fi, chunked and resumable: fixed-size
   chunks with per-chunk hashes; an interrupted transfer resumes from
   the last whole chunk, never restarts). The city phone verifies the
   reassembled bundle against its manifest before acknowledging.
2. **Scanner → tablet → city phone** (relay variant): the tablet
   holds the bundle in its relay queue — encrypted, unopened, its
   manifest hash checked on receipt and again on forward — and passes
   it to the city phone when the city phone is present. The tablet
   never verifies *contents* (that is ingestion's job); it verifies
   it is carrying the bytes it was handed.
3. **City phone holds** the bundle in its uplink queue — through dead
   zones, across shift changes, until it has real connectivity.
4. **City phone → station**: when connected, it forwards the bundle to
   the central Janus ingestion point (the FIXED-NODE server role).
   Ingestion runs the standalone bundle verifier (recompute hashes,
   coverage rules, hash-chain continuity) and files the bundle.
5. **Receipt down** (§4.3).

Every hop is store-and-forward with a persistent queue: a device can
power off mid-chain and the bundle resumes its journey when it wakes.
No hop requires the next hop to be present at send time.

### 4.3 The receipt — the only wipe trigger, extended across relays

Adopted verbatim from FIXED-NODE §2.4–2.5 and extended across the
relay chain:

- On successful ingestion — and only then — the station issues a
  **receipt**: `{bundle_sha256, server_timestamp}`, signed with the
  station's ingestion key.
- The receipt travels back down the same chain it came up (station →
  city phone → scanner, or station → city phone → tablet → scanner),
  forwarded **byte-identical** by every relay. Relays cannot mint,
  alter, or replay-suppress it: the scanner verifies the signature
  against the pinned ingestion key (§1.1) and matches the hash to a
  pending bundle.
- **Hop acks are not receipts.** Each relay hop has its own small
  acknowledgment ("tablet received bundle X, hash matches manifest")
  that advances the bundle's *displayed* state (§6) — and authorizes
  nothing. A relay's ack never enables a wipe, never deletes a relay
  copy marked final, and is never shown in language that could be
  mistaken for ingestion. Relay copies may be discarded only when the
  *ingestion receipt* passes back through that relay (or by the
  retention rules below).
- **Wipe rule (unchanged in spirit, now multi-hop):** the scanner
  wipes exactly a bundle's reads/images only on presenting a verified
  ingestion receipt for that bundle's SHA-256, and logs the WIPE to
  its offload log. No receipt → no wipe: a dead city phone, a lost
  tablet, or a down server delays data; it never loses it.
- **Storage pressure** degrades per the existing retention rules
  (oldest non-hit records purge first; hits are never auto-purged) —
  the scanner degrades rather than failing, receipt or no receipt.

### 4.4 Tier binding on the way up

Bundles inherit the tier framework (Nov 19 sponsor draft): while a
bundle is in the field chain it is **sealed custody** — relays carry
it, nobody browses it. Contemporaneous query (Tier 2) happens against
the live devices as the draft provides; historical search (Tier 3)
happens only against the **ingested station corpus**, behind the
warrant/court-order gate — never against a relay queue, never against
the scanner's store. The Link panel shows bundle *metadata* (counts,
hashes, states) to anyone with console access; bundle *contents* are
an ingestion-side concern only.

### 4.5 Signal loss — the city phone's uplink goes dark mid-shift

The gateway losing signal is a normal field condition, not a failure
mode, and the system treats it that way. Two different things can go
dark, and only one of them matters here: the **local links** (the
car's Bluetooth and Wi-Fi) are independent of coverage and are covered
by §3's fallbacks; this section is about the city phone's **uplink**
— its cellular/Wi-Fi path to the station.

**What keeps working — everything in the car.** Scanning, hit alerts
(§5), list checks against the version in force, and bundle assembly
are all local. A dark uplink changes none of them. The scanner never
knows or cares whether the city phone has signal.

**What queues, and where.**

- **Scans queue encrypted, at every hop they have reached.** Bundles
  the city phone already holds wait in its uplink queue (encrypted at
  rest, as held). Bundles still on the scanner or in the tablet's
  relay queue wait there. Every queue is persistent: a device powering
  off mid-outage — including the city phone itself — resumes with its
  queue intact when it wakes (§4.2). Nothing about an outage puts a
  bundle in a volatile place.
- **List stamping continues offline.** Every scan record is stamped
  with the list version in force at capture (§2.3) whether or not any
  uplink exists — the stamp is a local fact about the scanner, not a
  network event. What an outage delays is only the *arrival of newer
  list packages*: the ACIC file lands in the city phone's mailbox when
  it has signal, and until then the car runs the version it has, with
  the staleness display (§2.3) telling the truth about its age. An
  outage shorter than the ACIC cadence (4×/day) usually costs the car
  nothing at all.
- **No record is ever re-stamped.** A bundle assembled during an
  outage keeps its capture-time stamps when it finally moves; the
  custody chain records when it *moved*, separately (§6 receipts log).

**Store-and-forward on reconnect — in order, unattended.** When the
uplink returns, the city phone forwards its queued bundles in capture
order, oldest first, without being asked. Receipts (§4.3) travel back
down as they are issued. A partial reconnect — signal long enough for
two bundles of five — forwards two and keeps three queued; chunk
resumption (§4.2, step 1) applies to the interrupted one. There is no
"sync now" the officer must remember to press; a manual *forward now*
action exists in the Link panel for the impatient, and does exactly
what the automatic path would have done a moment later.

**The wipe rule does not bend for weather.** Nothing wipes during an
outage that wouldn't wipe without one. A bundle the city phone has
held through a three-hour dead zone is still un-ingested data in
custody: hop acks received before the outage advanced its displayed
state and authorized nothing (§4.3), and the scanner's copy is wiped
only when the signed ingestion receipt completes the full trip back —
which, in an outage, is simply later. Delay is the worst case signal
loss can produce. Loss is not on the menu: because nothing is ever
wiped on a relay's word, the scanner still holds every read the dark
gateway was carrying, and a gateway that never comes back — dead
battery, dead phone — costs the shift time, not data. Its queue is
replaced by pulling the same bundles from the scanner at the dock
(§7), deduplicated at ingestion by SHA-256.

**What Janus shows while it's dark.** The Link panel (§6) displays
the outage as a fact, in custody language:

- The city phone's device row shows **uplink: dark since HH:MM** (and
  the last successful forward time), next to its unchanged local-link
  state — the officer can see the car is fine and the road home is
  what's out.
- The transfer queue shows each waiting bundle's state honestly:
  `queued on city phone — waiting on signal`, with the queue depth
  and the oldest bundle's age. A bundle is never rendered as
  delivered, forwarded, or ingested while it is sitting in a queue.
- A **warning** (not an error) appears if the uplink stays dark past
  a configurable threshold (default: 2 hours) or the oldest queued
  bundle passes the same age: *uplink dark — N bundles waiting, oldest
  HH:MM.* It clears itself when the queue drains.

**What the officer does: nothing.** No reboot ritual, no re-pairing,
no manual resend, no phone call to the station to say the light went
out. The system's posture is that an officer mid-shift has a job
already; the plumbing heals itself when signal returns and the panel
proves it did. The one glance worth taking is at shift end — queue
empty, or a named reason it isn't.

**What needs the station.** Three things, and only three:

1. **An outage that outlasts the shift.** Bundles still queued at
   dock time take the Round 9 §8 dock pull instead; the two paths
   dedupe at ingestion, so nothing double-files.
2. **A verification refusal at ingestion** once forwarding resumes —
   a bundle the station's verifier rejects is a station-side event
   with a station-side investigation; the field devices' job is only
   to keep their copies, which the wipe rule already guarantees.
3. **A physically dead city phone.** Its carried copies are abandoned
   in place (they were never the only copies — see above) and the
   scanner's store is the source for the dock pull. Re-pairing a
   replacement phone is the §1.1 ceremony, done at the station, not
   roadside.

---

## 5. Hit alerts — three nodes now

The decided two-device behavior (UX-VISION) is extended, not changed:
on a hit, the scanner alerts **the tablet and the city phone
simultaneously** over whichever local links are up (Bluetooth first
for the text alert — plate, matched entry + reason, list version ID,
capture time, event ID; the plate crop follows on Wi-Fi, or as a
small Bluetooth-carried thumbnail if Wi-Fi is down).

- **Tablet:** the Janus treatment as decided — ding, refresh, big red
  pulsing hit count, zoomed plate crop for verification.
- **City phone:** the companion app raises its own alert surface
  (notification + in-app hit card with the same compare view: what
  was looked for / what was read). The officer holding neither the
  scanner nor a view of the tablet still gets the hit in hand.
- Alerts are **fire-and-log**: a device that was absent or out of
  range during a hit sees the hit in its alert log on next sync,
  marked with its original capture time — never silently dropped,
  never re-dated.

---

## 6. The plumbing interface — the Janus **Link** panel

A new panel in the Janus console (and mirrored, in compact form, in
the city-phone companion app). It is the one place an officer or a
supervisor answers: *what is connected, who has which list, where is
the data, and what is stuck.* Layout (text mock):

```
┌─ LINK — Unit 12 ──────────────────────────────── [Auto: ON] ─┐
│ DEVICES                                                      │
│  ● Scanner — Unit 12      list L1042·9f3ac21e  sync 14:02     │
│    A16 · paired · BT+Wi-Fi · store: 212 reads, 3 hits         │
│  ● Tablet — Unit 12 (this console)   list L1042·9f3ac21e     │
│  ● City phone — Reyes     list L1042·9f3ac21e  sync 14:02     │
│    uplink: connected · source role: THIS DEVICE              │
│                                                              │
│ LIST                                                         │
│  In force: L1042 · issued 13:45 · 184 entries · 2 expired    │
│  Signed by: Cabot PD Records ···· 7F3A-9C21                  │
│  [Push list to all]  [Push to…]   ⚠ none stale               │
│                                                              │
│ TRANSFERS                                                    │
│  bundle 2026-12-02-1315 (86 reads, 3 hits)                   │
│    scanner → city phone → station   ● INGESTED 14:01 ✓ wiped │
│  bundle 2026-12-02-1407 (41 reads, 0 hits)                   │
│    scanner → tablet (queued) → city phone …                  │
│                                                              │
│ RECEIPTS   (newest first)                                    │
│  14:01  bundle …1315  sha 7be0…c4  verified · wipe logged    │
│  11:47  bundle …1040  sha 19aa…07  verified · wipe logged    │
│                                                              │
│ ⚠ WARNINGS                                                   │
│  — none —                                                    │
└──────────────────────────────────────────────────────────────┘
```

Panel contents, as requirements:

- **Devices:** every paired device with role, human name, link state
  per transport, **list version in force**, last-sync time, and (for
  the scanner) store counts and storage mode. The source-role holder
  is marked.
- **Actions:** *Push list* (to all / to a chosen device), *Pull scans*
  (request the scanner's ready bundles now), **Auto mode** toggle —
  auto-push on a newer list arriving, auto-pull when a bundle is
  ready and Wi-Fi is up. Manual actions always remain available with
  Auto on; Auto never does anything the panel wouldn't show.
- **Transfer queue:** one row per bundle and per list push, with the
  per-hop state chain — `queued → sending → delivered (hop-acked) →
  forwarded → ingested (receipt verified) → wiped` — rendered as the
  path it actually took (`scanner → tablet → city phone → station`).
  A bundle sitting in a state longer than a threshold is flagged,
  with the holding device named.
- **Uplink & queue state:** the city phone's uplink state (connected /
  dark since HH:MM, last successful forward), per-device queue depth
  with the oldest waiting bundle's age, and bundle states rendered in
  custody language — a bundle that has not been ingested is never
  displayed as delivered (see §4.5).
- **Receipts log:** every ingestion receipt that has passed through,
  with bundle hash, station timestamp, and the scanner's wipe-log
  confirmation once it lands. This log plus the scanner's offload log
  are the two halves of the custody story.
- **Warnings:** list version mismatch across devices; a list older
  than the staleness threshold; clock skew between any two devices
  beyond 5 minutes (timestamps are evidence; skew is called out, and
  the scanner's GPS-time cross-check from SPEC.md §4 is the tiebreak
  source); a bundle stuck in relay; a device unpaired mid-shift.

---

## 7. Graceful degradation — every subset works

| Devices present | What works | What doesn't |
|---|---|---|
| **Scanner alone** | Full patrol: scanning, hits on its own screen, bundles queue on-device; list updates wait | No console display, no relay — everything catches up on next pairing. This is today's shipped behavior; nothing regresses. |
| **Scanner + tablet** (the decided two-device mode) | Hit alerts to the console, list push tablet→scanner, bundles relay-queue on the tablet | No uplink: bundles wait on the tablet/scanner until a city phone or the dock appears. Receipts — and therefore wipes — wait too. |
| **Scanner + city phone** | List push from the source, bundle upload, receipts, hit alerts in the officer's hand | No big console display; the companion app's compact Link view carries the plumbing. |
| **Tablet + city phone** (scanner absent/off) | List can be received, staged, and displayed; a returning scanner is brought current in one push | No scanning, obviously; the console shows last-known scanner state, labeled as such. |
| **All three** | The full flow in §§2–5 | — |
| **Any + station dock** | The Round 9 §8 dock pull remains an independent at-station path; a bundle that arrived by dock and by city phone is deduplicated at ingestion by SHA-256 | — |

No combination dead-ends data, and no combination silently downgrades
a rule: the wipe rule, the signature gates, and the tier binding hold
in every row of this table.

---

## 8. Security & integrity summary

- **No cloud, anywhere.** Every flow is local-link or the city phone's
  own uplink to the agency's station. No vendor server, no third
  party, no path that gives the scanner internet — the scanner build
  keeps **no INTERNET permission**, re-verified by the standing
  `verify-apk.py` gate on every build.
- **Signed content, untrusted carriers.** Lists are Ed25519-signed
  packages; receipts are signed by the ingestion key; bundles are
  hash-manifested and hash-chained (`prev_bundle_sha256`). Any device
  — including a relay — can carry these objects; none can forge or
  undetectably alter one.
- **Encrypted links, encrypted rest.** Local-link sessions are
  authenticated to paired device identities and encrypted (§3); the
  scanner's store stays AES-GCM encrypted at rest (Keystore) as
  built; relay queues hold bundles encrypted and unopened.
- **Append-only records.** Scan records are never edited in place;
  the bundle hash chain makes gaps and substitutions visible at
  ingestion; every acceptance, refusal, ack, receipt, and wipe is
  logged on the device that did it (intake log, offload log, Link
  receipts log — the custody story is reconstructible from the logs
  alone).
- **Tier binding** per §4.4: field devices are custody, not a query
  surface; Tier 3 historical search exists only against the ingested
  station corpus behind judicial authorization.

---

## 9. Phased build plan

Ordered so the earliest phase is provable with the hardware on hand
tonight: **the A16 (scanner), a tablet (Janus tablet APK / console),
and Corey's iPhone standing in for the city phone.** The iPhone
cannot run the Android companion app — Phases 1–2 are designed so the
third node can be played by a stand-in (manual file carriage, §9.2)
until the companion exists, and the custody chain is proven with the
stand-in before any companion code is written.

**Phase 0 — Foundations (already specced elsewhere; this spec depends
on them).** TRANSFER-DESIGN Phase 0: list persistence across restarts,
envelope v2 verification (accept v1+v2, sequence + issued-at rules),
two key slots, demo/agency key separation. *Proves:* a list that
survives the night and refuses replays — the floor everything here
stands on.

**Phase 1 — Two-device link, live (the decided patrol mode, wired).**
Scanner ↔ tablet: Bluetooth list push (TRANSFER-DESIGN Phase 1 pipe)
+ hit alerts on both transports; list version IDs displayed on both
devices; every scan stamped with its list version; Link panel v1 in
the Janus console (devices, list, push action, warnings — transfers
section shows alerts only). The tablet APK's honestly-marked
"patrol link: not connected" receiver spot is where this lands.
*Proves, on the A16 + tablet, in airplane mode:* signed list lands and
refuses tampered; hit fires the console alert with crop; both devices
agree on the list version in force. *Testable with tonight's
hardware: yes, in full.*

**Phase 2 — The third node, custody end-to-end (stand-in first).**
Bundle transfer scanner → tablet → carrier over local Wi-Fi
(chunked/resumable); ingestion at a station endpoint (the FIXED-NODE
server role, Minerva-class); signed receipt carried back down;
receipt-gated wipe fires. The city-phone leg is first played by
**Corey's iPhone as a manual carrier**: bundle file moved by hand
(AirDrop/files) to the station side, receipt file carried back — the
protocol objects are identical; only the transport is a human. Then
the Android companion app replaces the human on the city-phone leg:
receive package, push list, pull bundles, forward, return receipts,
compact Link view. *Proves:* the full custody chain — no wipe without
a verified ingestion receipt, across a relay, with a device absent
mid-chain. *Testable with tonight's hardware: yes, in stand-in form;
the companion app is the phase's second half.*

**Phase 3 — Fleet form.** Auto mode (auto-push / auto-pull); list
deltas over Bluetooth as the routine in-shift refresh; multiple
scanners per console in the Link panel; staleness and skew warnings
tuned against field use; iOS companion if a department's issued
phones are iPhones (the runs-on-anything rule — the protocol is
platform-agnostic by construction, the companion is the only
platform-specific piece). *Proves:* a shift runs itself — the list
stays current on the ACIC cadence, bundles flow home, and the Link
panel is a status glance, not a chore.

---

## 10. Open questions for Corey

1. **City phone software:** a Janus **companion app** on the issued
   phone (this spec's assumption — it's what makes push/pull/receipts
   automatic), or should v1 treat the city phone as a plain file
   receiver (email in, file share out) with the companion as pure
   Phase 3? The stand-in test in Phase 2 works either way; the
   product shape doesn't.
2. **The central destination:** is ingestion a **station Janus server**
   (a box at the department, FIXED-NODE's Minerva pattern productized),
   or does the city phone forward to an existing records system — and
   if the latter, who owns that interface?
3. **Signing location:** v1 keeps the list-signing key at the station
   packaging step (Sender) and the city phone carries signed packages.
   If a department wants the list packaged *on* the city phone (it
   receives the ACIC email directly), the signing key leaves the
   station — a different custody posture that should be a named
   decision, not a default.

---

*Companion documents: `mobile-app/UX-VISION.md` (the two-device form
this extends), `mobile-app/TRANSFER-DESIGN.md` (envelope, ceremony,
sender — reused, not repeated), `mobile-app/ROUND9-SPEC.md` (bundle
format, dock), `FIXED-NODE.md` (receipt + confirmed-wipe protocol),
`mobile-app/SPEC.md` §3A/§4 (the rule this amends, and the read
record this stamps).*
