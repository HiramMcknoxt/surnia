<!-- VESPER · the evening watch -->
# The SURNIA Mobile Kit — package definition

*One page. Written Nov 28, 2026 for the SURNIA soft launch (Sun Nov 29,
2026). The kit is the deliverable; the app is its engine.*

## What it is

A complete mobile ALPR package a small department receives and runs,
built from **commodity pay-as-you-go Android phones** instead of vendor
hardware. Homebrew is the identity: commodity hardware, open software,
city-owned everything. A patrol car gets a phone in a mount; the phone
runs **SURNIA Mobile** (the Variant B app, SPEC.md in this folder);
the shop gets a dock. Nothing about the kit rents anything from
anybody, and the app sends no plate data over the air — reads
move only by cable at the dock (what that claim does and does not
cover is stated plainly in *The cellular answer*, below).

## What's in the kit

| # | Item | What it is |
|---|------|-----------|
| 1 | **Phones** | Pay-as-you-go Android phones (see price table), SURNIA Mobile installed, one per patrol car plus one spare per department. Bought at retail, owned outright. |
| 2 | **The app** | SURNIA Mobile (AGPLv3, this folder): on-board plate OCR with an open engine, hot list loaded as a file, local matching, glanceable hit indicator, every read stored encrypted on the phone, verify-then-delete offload (the export is verified before the on-device copy is removed; the deletion itself is not attested — see *The cellular answer*). |
| 3 | **Car kit** | Windshield/dash mount + car power (USB charger + cable) per car. Generic commodity parts. The car's onboard computer (existing MDC or a small dedicated box) doubles as the list relay: it receives the ACIC file 4×/day and pushes it to the phone over Bluetooth. (The relay transport is **designed, not built**: in the proof of concept the intake and signature verification are real, the Bluetooth delivery is simulated. The onboard computer is itself a connected system — the relay moves the network question to it rather than erasing it.) |
| 4 | **The dock** | At the shop: a USB hub/cradle on the SURNIA shop computer. Shift start: the current hot-list file goes TO the phones. Shift end: the phones' reads come off by cable, the export is verified, and the phone copies are then deleted (a file rewrite, not an attested wipe — see item 7). For reads, the dock is the designed path out, and it operates at the shop; lists can additionally arrive by the Bluetooth relay in item 3, designed not built. |
| 5 | **Ingest bridge** | A small open-source program on the shop computer that takes a phone's verified export file and posts its reads into the SURNIA database (Janus `POST /reads`, mobile-tagged with unit id), where they join the Sentinel audit chain like any fixed camera's reads. The export's verification (count + hash) proves the copy matches the phone's store, not that the batch was authored by that phone — pre-ingest trust is procedural until on-device signing exists; the bridge itself is unbuilt. |
| 6 | **Setup & operator guide** | Plain-language: unbox → install → set the unit ID → load the first list → run a patrol → dock and offload. Written for an installer who is not a programmer; the app's Settings screen is the only configuration surface. |
| 7 | **Policy & MOU paperwork** | The ACIC hot-list MOU (the list file is ACIC's, emailed to the agency 4×/day under MOU), the department's retention setting (14-day default, from capture time), the offload chain-of-custody log form (named operator, export hash, export verified before the on-device copy is deleted), and the tier rules one-pager (Tier 1 in-car alerts; Tier 2/3 gates unchanged for mobile reads). Includes the **list-signing step**: list files are signed with the city's signing key where the ACIC file is packaged; each production phone holds only the public verification key (a phone that has run demo mode additionally holds the demo signing seed — see BUILD-REPORT.md — so "only" does not describe demo-mode phones) — in the proof of concept that key is **entered by the installer in the app's Settings**, an editable field, not tamper-proof pinning; production key provisioning, edit-protection, and rotation are undesigned. The paperwork also names an open item honestly: hits are retained on the phone until offload (non-hits purge on schedule), and there is today **no maximum-days-between-offloads rule and no key escrow**, so reads on a totaled, seized, or long-parked car stay encrypted on the handset — the max-offload rule and the seized/totaled-car procedure are open policy/design items for the Commission. |

## The cellular answer — plainly

**The core model needs NO cell plan at all — and neither does the
fresh-list variant.** The phones are never activated; no SIM, no
plan. The sync paths, stated precisely: hot lists go in and reads
come out **by dock/USB at the shop** — hot list in at shift start,
reads out at shift end — by design, not by policy memo; shop Wi-Fi
is used for **setup only**, never as a path for reads. In-shift list
freshness (the Variant B decision paper's single trade-off axis) is
answered without a plan: the car's **onboard computer** — the MDC
already in the car, or a small dedicated box — receives the ACIC
list file on its 4×/day cadence and **relays it to the phone over
Bluetooth** (relay designed, not built; the PoC's intake and
signature verification are real, the Bluetooth delivery is
simulated). The **app** itself joins no network, in any variant —
it holds no INTERNET permission and has no radio path for reads.
That governs the app, not the whole phone or car: the phone's OS
and vendor software are outside the app's control absent device
management (undesigned, unpriced), and the onboard computer that
relays the lists is itself a connected system. And because
Bluetooth is a radio anyone in range can attempt, every pushed list
is **cryptographically signed by the city side and verified by the
app before acceptance** — an unsigned or tampered list is refused
and logged. Signing stops *forged* lists on that path: a forged list
cannot inject fake hits. It does **not yet stop *replayed* ones**:
the envelope signs the list bytes only, with no issued-at time or
sequence number, so a genuine older signed list re-delivered would
be accepted and could suppress plates added since — binding a
monotonic sequence and issued-at time into the envelope is a named
open problem. One more scoping: the signature check is mandatory on
the Bluetooth path; dock/USB file loads travel a physical-custody
path and are accepted as files in the current design, so the
forged-list protection above is a claim about signed delivery, not
about every way a file can reach the phone. Reads do not leave the
phone by radio in any variant in the design; the Bluetooth path
carries lists IN only.

## What the phones cost (real prices, seen Nov 28, 2026)

Retail prepaid Android phones, Walmart.com listings (crawled Nov
25–28, 2026) and BestBuy.com (crawled ~Nov 22, 2026). Prices move with
promotions; these are the prices as seen, not a quote.

| Device (prepaid, carrier-locked — never activated in kit use) | Price seen | Where |
|---|---|---|
| BLU View Speed Ultra 5G (Tracfone / Walmart Family Mobile / Total Wireless) | **$29.88** | Walmart.com |
| BLU View Pro 5G, 128GB (Straight Talk) | **$29.88** | Walmart.com |
| TCL K33 5G (Boost Mobile; Verizon Prepaid on rollback) | **$29.88** | Walmart.com |
| Samsung Galaxy A16 5G, 128GB (Straight Talk) | **$39.88** | Walmart.com |
| Motorola Moto G Play 2024, 64GB (Tracfone) | **$39.88** | Walmart.com (deal verified Oct 15, 2026) |
| Motorola Moto G Play 2026, 5G, 64GB (Tracfone) | **$48.99** | BestBuy.com |
| Motorola Moto G Play 2026, 5G, 64GB (Straight Talk / Cricket / Verizon Prepaid) | **$49.88** | Walmart.com |
| Motorola Moto G Play 2023, 32GB (Tracfone) | **$57.72** | Walmart.com |

Kit planning price: **$50/phone** (mid-table; the floor of the class is
$29.88). Carrier lock is irrelevant to the kit — the phones are never
activated; no SIM, no plan; setup runs over Wi-Fi/USB.
(Per-model first-boot behavior varies; the operator guide includes the
no-activation setup path and it is verified per model before a
department standardizes on one.)

## What the mount, power and dock cost (real prices, seen Nov 28, 2026)

The kit's non-phone hardware, priced from retail listings the same
way as the phones above — Walmart.com / BestBuy.com / Amazon listing
data, seen Nov 28, 2026 (QA-COUNCIL-1 numbers-fix pass; full price
table in `qa-council-1/numbers-fix/FIXES.md`). Commodity parts, not
ruggedized enterprise gear. Each leg carries a low / planning / high
pick from real listings, so every total below derives from the line
items — no asserted endpoints.

| Leg | Low | Planning pick | High |
|---|---|---|---|
| Windshield/dash phone mount | $17.99 — iOttie Easy One Touch 6 dash & windshield mount, BestBuy.com (Black Friday deal price, ends Nov 28) | **$19.97** — ToughTested Dashboard & Windshield Car Phone Mount, Walmart.com | $22.99 — Bracketron TripGrip 2.0, BestBuy.com (same mount $19.97 at Walmart.com) |
| Car charger (12V USB) | $17.96 — Scosche 32W USB-C/USB-A car charger, Walmart.com | **$19.98** — Belkin BoostCharge 42W dual-port car charger, Walmart.com | $21.37 — Anker Nano 75W car charger, Walmart.com (Walmart Business) |
| USB cable (car + dock) | **$7.97** — Anker Braided USB-A to USB-C Cable, 6 ft, Walmart.com (same cable at all three points) | $7.97 | $7.97 |
| **Mount & car power, per car** (mount + charger + 1 cable) | **$43.92** | **$47.92** | **$52.33** |
| Shop dock — powered 7-port USB 3.0 hub | $26.99 — Sabrent 7-Port USB hub with switches, Woot, Nov 4, 2026 | **$37.99** — Sabrent 36W 7-Port USB 3.0 Hub with power adapter (HB-BUP7), Amazon | $42.49 — Sabrent 48W Powered USB Hub, Amazon |
| Shop dock — cables (5 × $7.97 Anker cable above) | $39.85 | $39.85 | $39.85 |
| **Shop dock, per department** (one hub + 5 cables) | **$66.84** | **$77.84** | **$82.34** |
| **Dock share, per car** (dock ÷ 4 cars) | **$16.71** | **$19.46** | **$20.59** |

Two honesty notes. First, this **replaces** two earlier unsourced
allowances — a "$25 mount & car power allowance" and a "≈ $10 dock
share" — which no listing ever supported; the sourced figures are
higher, and the kit totals below use them. Second, the dock is a
*data* dock (list in, reads out), so the hub is a powered USB 3.0
data hub, not a charge-only station; the phones also charge through
it at the hub's per-port rate. A hardwired install is not required:
the kit's car power is the plug-in charger above (a USB-C hardwire
kit, if a department prefers one, retails at $9.59–$29.99 on Amazon —
Gebildet / Pelsee / REDTIGER / ROVE listings, seen Nov 28, 2026 —
still nowhere near the $150–$300 allowance an earlier research file
carried for mount/hardwired power).

## The comparison — per car, Year 1

Vendor figures from `../mobile-alpr/MOBILE-ALPR-SCOPE.md` (planning
estimates with named sources, Nov 28, 2026). Kit mount/power/dock
figures are the sourced listing prices in the section above.

| Route | Per car, Year 1 | Run rate | Who owns the data |
|---|---|---|---|
| **SURNIA Mobile Kit** | **≈ $91–$123** (planning ≈ $117) — phone $29.88–$49.88 (planning $50) + mount & car power $43.92–$52.33 (planning $47.92) + dock share $16.71–$20.59 (planning $19.46) | **$0/mo** — no plan, no subscription, no per-camera fee | The city, on the phone, then in the city's database |
| Open mini-PC route (scope §7.1; research §4.4) | $2,800–$4,800 | data line $40–$50/car/mo (Variant A return path) | The city |
| Turnkey city-hosted (Genetec/ELSAG class) | $12,000–$18,000 | + optional warranty ≈ $3,700/kit-yr (Genetec OMNIA contract figure; no ELSAG warranty figure appears in the research) | The city, if the contract says so |
| High route — full 4-camera turnkey (scope §7.1), the class vendor-cloud mobile (Vigilant / Axon) occupies | $20,000–$29,000 | subscription (vendor-cloud) | The priced anchors (Victoria TX ELSAG, Genetec overtime kit, Lomita Vigilant) are mostly city-hosted-capable systems, and Axon contributes no anchor; a true vendor-cloud contract puts the data with **the vendor** — third-party under the successor ordinance, whatever car carries it |

**Per department (4 patrol cars, 1 spare phone, one dock):**
kit ≈ **$392–$541 all-in** (planning ≈ $520: 5 phones $250, 4 car
kits — mount & car power — $191.68, dock hub/cables $77.84,
paperwork $0) — against ≈ **$48,000–$72,000** for four turnkey
city-hosted cars. One turnkey car costs roughly **100–150×** one kit
car (102–153× at the planning figures). A full 4-car kit costs
**2.2%–4.5% of one turnkey car** (planning ≈ 2.9%–4.3%) — and
roughly **1% of a four-car turnkey fleet** (0.5%–1.1% across the
ranges). The kit's honest caveats ride with the numbers: the open OCR
engine's moving-vehicle accuracy is unbenchmarked (BUILD-REPORT.md
reports **host-measured** OCR performance only — measured on the
build host, not on a phone; the on-device measurement rung was
**not reached**, so no phone performance has been measured yet), a
phone camera is not a purpose-built ALPR camera, and reads are
retrospective after offload — Tier 2/3 access waits for the dock.
That is the Variant B trade, taken openly.

## Demo framing — the kit story in six stages

The app's demo mode (SPEC.md §3.6) carries the kit story as stage
labels on the same flow the soft launch shows. This is the *designed*
kit story, told as a script — not a record of an observed run: the
PLT 731 HIT screen in the Hit stage below has never been observed at
runtime on any build (an earlier build crashed in the OCR pipeline
before it; the current build ran on Appetize's emulator Nov 29 —
zero crashes over ~150 OCR reads, stability proven — but the
demo-frame path never produced the plate read there either).

| Stage | What the audience sees (designed demo script) |
|---|---|
| **Unbox** | A $50 prepaid phone. This is the hardware. There is no other hardware. |
| **Load list** | The hot-list file goes onto the phone by cable — data pushed TO the car. |
| **Patrol** | The phone scans plates with its own camera and brain; airplane mode is on. |
| **Hit** | *Designed stage, not yet observed at runtime:* PLT 731 matches the detective hotlist entry: full-screen HIT, plate, reason. The officer needed no network and no permission — that's Tier 1. |
| **Dock** | Back at the shop, the shift's reads come off by cable; the export is verified, then the on-device copy is deleted — a file rewrite, with no crypto-erase and no attestation that storage is empty; wipe attestation is a named hardening item. |
| **In the database** | The verified export file — what the (unbuilt) ingest bridge will post into SURNIA, where the reads join the audit chain tagged *mobile*. Verification proves the copy matches the phone's store; the batch's authorship rests on the custody procedure until on-device signing exists. |

Shipped-state confirmation for the demo labels lives in
BUILD-REPORT.md; if any label did not make the v1 build, the report
names it and this table is the script the presenter tells over the
stages that exist.
