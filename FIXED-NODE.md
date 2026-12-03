<!-- VESPER · the evening watch -->
# SURNIA fixed nodes — phones as unattended pole/box cameras (concept)

Corey's design, Dec 1, 2026 (~00:07 CT): if a cheap phone can be
kept outdoors without rotting, give it cell service and Termux and
let it run until it breaks — the app exports to Downloads, a
Termux-side agent pushes the bundle to the central server, the
server ingests it, and **the app wipes only after it receives
confirmation that the data was ingested.** This note records the
architecture, the survival engineering, and the one governance
decision it settles. **Status: concept/spec. Nothing built.**

## 1. What this is

The Round 9 spec (`mobile-app/ROUND9-SPEC.md`) designed a patrol
phone + a dock that *pulls* verified export bundles over the
tailnet, with wipe kept manual because the patrol architecture has
no return channel (§9.3 of that spec, default: no). The fixed node
**inverts the dock**: the phone has its own connectivity, so the
flow is push + acknowledgement, and Corey has decided the §9.3
question **for this deployment form**: confirmed-ingestion wipe is
the design. (The patrol phone's default stays manual-wipe; the
return channel exists here because the node carries service.)

## 2. The loop (two-phase: nothing is deleted on a promise)

1. **Capture.** The node runs SURNIA Mobile in Mode A by default
   (§5) on a duty cycle (§4). Reads accumulate encrypted on-device,
   exactly as in the patrol build.
2. **Export.** On a cycle (daily, or when the store crosses a size
   threshold), the app runs the Round 9 End-Patrol machinery
   unattended: export bundle (ZIP + manifest + per-image hashes) →
   self-verify → write to `Downloads/SurniaExports/`. A failed
   self-verification keeps everything and retries next cycle.
3. **Push.** A Termux agent (Termux:Boot + cronie + a watchdog
   script) watches the exports folder and uploads new bundles to
   the central server (Minerva) over the node's own connection —
   HTTPS/SFTP direct, or the tailnet; the transport is replaceable,
   the protocol is not.
4. **Ingest.** The server runs the standalone bundle verifier from
   Round 9 §8 (recompute hashes, coverage rules), files the bundle,
   and only then returns a **receipt**: the bundle's SHA-256 +
   server timestamp, signed with the server's key.
5. **Confirmed wipe.** The Termux agent delivers the receipt to
   the app (the app exposes a local intake for receipts — same
   shape as the signed list intake: verify signature, match the
   hash to a pending export, *then* wipe exactly that export's
   reads/images and log the WIPE to the offload log). No valid
   receipt, no wipe — a dead week, a dead SIM, or a dead server
   delays data; it never loses it. Storage pressure is handled by
   the existing caps: the node degrades (oldest non-hit records
   purge per retention rules) rather than failing silently, and
   hits are never auto-purged.
6. **Heartbeat.** The agent also posts a small signed check-in
   (unit id, store counts, battery, last export hash) on the same
   cycle. The server flags any node that misses two check-ins —
   silence is the failure alarm, because an unattended node cannot
   ask for help.

## 3. Keeping a phone alive outdoors ("without rottin")

Rain is the easy problem. **Heat and the battery are the killers.**

- **Enclosure:** IP65/66 project/junction box (~$15–30) with a
  glass optical window for the camera (glass over acrylic: acrylic
  UV-yellows and scratches; both are cheap, glass stays clear).
  White or reflective finish, mounted in shade where the site
  allows — a black box in Arkansas summer sun cooks its contents.
  The A16 is IP54 (splash-resistant) on its own; the box is the
  weatherproofing, the phone is the computer.
- **Battery rot:** a Li-ion cell held at 100% charge in heat
  swells — in a sealed box that is the fire scenario. Mitigations,
  in order: (a) Samsung's battery-protection charge cap (~80%)
  where the model offers it; (b) a charger on a timer/smart plug
  that lets the node cycle 40–80% instead of pinning at full;
  (c) treat the battery as a consumable with a service interval.
  Never seal a swelling-risk cell in an airtight box at full
  charge in the sun and forget it — the design point is "runs
  until it breaks," with the break modes made boring, not fiery.
- **Power:** 20–30 W solar + the phone's own battery as buffer
  (Flock's answer is 30 W + a separate 14 Ah pack), or mains where
  the mount has it. A phone running duty-cycled camera+OCR draws
  roughly 2–5 W — the budget closes with margin.
- **Theft/tamper:** mount high; the asset is ~$120 all-in, data is
  encrypted at rest, the device is remotely lockable/wipable, and
  the node holds nothing the server hasn't already got (post-ACK)
  except the current cycle.

## 4. Duty cycle and the Android tax

- Continuous 24/7 full-rate OCR cooks the SoC and the battery.
  The node duty-cycles: low-rate frame differencing as the motion
  trigger, full OCR bursts on change — the phone's analogue of
  Flock's PIR trigger. Parked-node geometry (fixed camera, known
  lane) makes frame-diff reliable in a way a moving patrol car
  never gets.
- Unattended Android fights back: OEM battery-killers, updates
  that reboot, Termux being reaped. Countermeasures are known
  (Termux:Boot, wake locks, battery-optimization exemptions,
  update deferral) and the heartbeat (§2.6) catches whatever they
  miss. Honest expectation: nodes run for months, not forever;
  the protocol above makes every failure a delay, not a loss.

## 5. Governance (unchanged, and it binds harder here)

A fixed node is blanket-capture-shaped in a way a patrol phone is
not, so the defaults matter more, not less:

- **Mode A (hotlist-only) is the fixed-node default**: no image of
  any plate that did not hit. Mode B on a fixed node requires the
  Round 9 attestation gate, same as anywhere.
- **The same recommendation governs patrol phones** (Corey,
  Dec 3, 2026 — capability yes, recommended no): a patrol phone
  *can* store all scans — the capability is built and disclosed —
  but it *shouldn't*; hotlist-only is the shipped default and the
  recommended posture there too, and store-all is a deliberate
  per-deployment choice. (Position history: Nov 30, 2026 hybrid —
  mobile storage preferred OFF, capability kept; both modes built
  Dec 2, 2026; clarified Dec 3, 2026. The default never changed.)
- Retention, encryption at rest, and the Tier 3 judicial-
  authorization binding from Round 9 §5.4 apply unchanged.
- The node has connectivity for *exports and receipts*, not for
  queries: no remote search of the node, no live feed. The
  server's corpus is what Tier 3 governs; the node is a capture
  device that empties itself into custody and forgets.

## 6. The dollar comparison (extends COMPARISON-FLOCK-VS-SURNIA.md)

Per node, rough street prices (estimates, labeled as such):

| | Flock Falcon | SURNIA fixed node |
|---|---|---|
| Hardware | leased, $0 purchase | ~$50 phone + ~$30 enclosure + ~$40 solar ≈ **$120 once** |
| Service | included in subscription | data-only SIM ≈ $10–15/mo |
| Year 1 | ≈ $3,055 (Cabot's verified per-unit rate) | ≈ **$240–300** |
| 5 years | ≈ $15,275 | ≈ **$770–1,070** (incl. one phone replacement) |

What the Flock dollar still buys that this does not: the IR night
sensor at range, highway-speed stills, a maintained installed
network, and someone else's problem when a unit dies. What this
buys that Flock does not: the city owns the node, the data, and
the off switch — and a dead node is a $50 errand, not a contract.

## 7. Open questions

1. SIM sourcing at fleet scale (IoT/M2M plans vs prepaid) — a
   spending decision, Corey's, when a pilot is real.
2. Mounting/attachment rules for city poles and right-of-way —
   Corey's council world; engineering assumes a lawful mount.
3. Receipt-intake surface in the app: reuse the signed-envelope
   intake (TRANSFER-DESIGN) vs a narrower receipt-only verifier.
   Builder's call at build time; the signature requirement is not
   negotiable.
4. Node management at >5 units (provisioning, key rotation,
   heartbeat dashboard) — deliberately out of scope until a pilot
   exists.
