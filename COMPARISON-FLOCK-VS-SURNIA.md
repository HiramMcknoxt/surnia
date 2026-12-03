<!-- VESPER · the evening watch -->
# Flock Safety vs. SURNIA — a hardware and value comparison

Written Nov 30, 2026, at Corey's request. This is an engineering
comparison, not a sales sheet: every number below is sourced (see
§7), estimates are labeled as estimates, and the places where Flock
is genuinely better are stated as plainly as the places where
SURNIA is. Where a fact could not be verified, it is left out
rather than guessed.

## 1. Summary — the models differ before the specs do

Flock Safety sells a **networked blanket-capture service**: fixed,
pole-mounted cameras photograph every passing vehicle, extract
plate and vehicle attributes, and upload the reads over cellular
to Flock's cloud, where they are retained 30 days and searchable
across the Flock network by subscribing agencies. The city rents
the outcome; Flock owns the cameras, the data pipeline, and the
network.

SURNIA Mobile is a **city-owned hotlist checker**: a commodity
Android phone in a patrol car runs plate OCR entirely on-device
against a hot list loaded onto the phone, alerts the officer in
the car when a plate on that list is seen, and stores its reads
encrypted on the device under a short local retention window —
in its default Hotlist-only storage mode it keeps only the hits
and discards every other read entirely. Reads never travel over
the air; the app holds no INTERNET permission at all. The city
owns the hardware, the software is AGPL, and the data never
leaves the city's custody.

**Storage, stated plainly (Dec 3, 2026).** The phone *can* store
all scans — that capability is real, and it is disclosed in this
document rather than hidden — but the recommendation is that it
*shouldn't*: Hotlist-only is the shipped default and the
recommended posture, and Store all scans is a deliberate
per-deployment choice under the bounds in the table below
(on-device only, encrypted, plate-crop stills, 14-day /
5,000-record cap, hits exempt). In Corey's words: "they can, but
they shouldn't." (History: Nov 30, 2026 set the hybrid position —
mobile storage preferred off, the capability kept; both modes
were built Dec 2, 2026; Dec 3, 2026 clarified the position as
capability yes, recommended no. The shipped default never
changed.)

Those are different products answering different questions — Flock
answers *"what vehicles have been here?"* for a whole road
network; SURNIA Mobile answers *"is the car in front of me on the
list?"* for one officer. The tables below compare them on the
axes where comparison is meaningful, and §6 names the axes where
it is not.

## 2. Camera

| | **Flock Falcon** (fixed, current fleet) | **SURNIA Mobile** (Samsung Galaxy A16, SM-A166U) |
|---|---|---|
| Sensor | 5 MP (one Flock tech sheet: 2508×2048). Falcon V2's newest board revision: Sony IMX477-based, 12.3 MP, IR-optimized | 50 MP main (f/1.8, 1/2.76″, 0.64 µm), pixel-binned for stills; 5 MP ultrawide; 2 MP macro |
| Resolution the OCR actually sees | Full sensor frame, captured as stills | **1080p (1920×1080) maximum** — the sensor's 50 MP is a stills number; video and camera-analysis output cap at 1080p30. Shipping in the camera-fix build: 1920×1080 analysis with a 2× zoom/crop (built; not yet proven on device) |
| Lens / field of view | 16 mm fixed lens, M12 mount, 1/2″ sensor, IR filter — a narrow telephoto slice: ~20 ft wide at 75 ft | Phone wide lens (~26 mm-equivalent class), a wide scene view; the 2× crop narrows it toward plate work |
| Night | 850 nm custom IR illuminator array + IR-sensitive capture — built to read retroreflective plates in darkness | LED flash only; no IR illuminator. Night reads at distance are not comparable (see §6) |
| Trigger / capture style | Passive-infrared motion detection fires a burst of ~6–12 stills per vehicle | Continuous video analysis; every analyzed frame is a candidate read, reconciled by cluster voting |
| Working distance | 20–90 ft per Flock spec sheets (proposals variously 30–50 ft; Flock's FAQ: motion detection to 75 ft) | Patrol geometry: the plate is read at in-car distances (roughly 5–25 ft) — a different, shorter problem |
| Envelope | Up to 2 lanes, vehicles up to 100 MPH | Whatever passes a patrol car at patrol speeds; not a highway-speed capture device |

**The pixels-on-plate point.** Megapixels are the wrong axis;
what an OCR engine lives on is pixels across the plate itself,
and that is set by geometry. Flock concentrates its 5 MP through
a 16 mm lens onto a ~20-ft-wide slice of road: 2,508 px across
20 ft ≈ **125 px per foot**, so a 12-inch plate gets roughly
125 px of width. The A16 spreads its 1,920 analysis pixels across
a wide phone view — at 20 ft, roughly 34 ft of scene, ≈ 57 px
per foot, so the same plate gets ~57 px — until the 2× crop
narrows the view to ~17 ft and restores roughly **114 px per
foot**, in Flock's neighborhood *at patrol distance*. (Illustrative
arithmetic from the figures above, not a bench measurement.)

So the honest camera verdict is three-part: at the distances
SURNIA Mobile is built for, pixels-on-plate is now in the same
range; Flock's real optical advantages are the ones geometry
can't close — **infrared illumination at night**, a **fixed,
calibrated shot** at a known slice of road, and **motion-triggered
full-resolution stills** of vehicles at highway speed, versus our
analyzed video frames of whatever a moving patrol car passes.

## 3. Compute and system

| | **Flock Falcon** | **SURNIA Mobile (Galaxy A16)** |
|---|---|---|
| Processor | Spec sheet: 1.4 GHz 64-bit quad-core CPU. Independent teardown identified the compute as a Lantronix Open-Q 624A system-on-module | MediaTek Dimensity 6300 (6 nm), octa-core (2× Cortex-A76 @ 2.4 GHz + 6× Cortex-A55 @ 2.0 GHz), Mali-G57 MC2; 4 GB RAM in the base variant (4/6/8 GB exist) |
| Where recognition runs | On the device (plate reading on the module, per teardown), with reads and images uploaded to Flock's cloud | Entirely on the phone. Nothing is uploaded — the app has no INTERNET permission |
| Recognition engine | Flock's proprietary ML pipeline | Tesseract OCR (open source, tess-two port) + SURNIA's cluster voting: 3 reads of the same plate (edit distance ≤ 1) inside a 2.5 s window make a hit decision — no single frame can fire a hit |
| What the ML produces per vehicle | Plate + state, plus **Vehicle Fingerprint**: make, type, color, and distinguishing features | Plate text (and state when read). No vehicle make/model/color classification — see §6 |
| Connectivity | Embedded LTE (Falcon V2: LTE Cat 4) — reads leave the camera in near-real time | None in patrol. Hot lists arrive as files (dock/USB) or by signed Bluetooth relay, lists-in only; reads leave only by physical offload at the shop |
| Storage / retention | 16 GB on-camera (~2 weeks), then Flock cloud, **30 days** standard | 128 GB phone storage; reads AES-GCM-encrypted on device, **14-day default retention** (150-day hard cap per Ark. Code §§ 12-12-1801–1808), 5,000-record cap, hits never auto-purged. **Two storage modes, set per device in Settings:** Hotlist-only (the default — non-hit reads are discarded immediately, never stored) or Store all scans (every read kept, queryable later under the tiered framework: Tier 2 contemporaneous, Tier 3 historical only with a warrant) — **a per-deployment choice, not the recommended posture: the capability is disclosed because it exists; the recommendation is Hotlist-only (Corey, Dec 3, 2026 — "they can, but they shouldn't")**. Every stored read also carries a low-quality plate-crop still (plate region only — see the Vehicle image row), under the same retention and cap |
| Power / deployment | 14 Ah battery + 30 W solar on a 12-ft pole; solar or AC variants; IP65 | 5,000 mAh phone battery, charged in the car it already rides in; IP54 handset, no fixed installation |

On raw silicon the phone is not the weak side of this table —
a 2024 6 nm octa-core against a listed 1.4 GHz quad-core. The
difference is **specialization**: Flock's compute sits at the end
of a purpose-built pipeline (fixed optics, PIR trigger, IR
illumination, a model trained on its own capture geometry), and
every stage of that pipeline is aimed at one shot. SURNIA runs a
general-purpose OCR engine on a general-purpose camera and buys
its reliability back in software — repetition and voting instead
of one perfect frame.

## 4. Output per read

| Per-read output | **Flock** | **SURNIA Mobile** |
|---|---|---|
| Plate text + state | Yes | Yes (state when the engine reads it, else null — recorded as such, never invented) |
| Vehicle image | Yes — full vehicle image with every read | No — never a full vehicle image, and never the full frame. What the current build (Dec 2, 2026) stores is a **plate-crop still**: the plate region only, downscaled to at most 320 px wide, JPEG quality ~60 (low tens of KB), kept with every stored read in Store-all mode and with every hit in both modes — encrypted on device, same 14-day retention, exported with its read so a queried plate shows its crop. **Round 9 (specced, not yet built):** a best-frame image stored with every hit |
| Vehicle attributes (make / type / color) | Yes — Vehicle Fingerprint | No |
| Time + location | Yes (GPS, network time) | Yes — device + GPS timestamps recorded per read |
| Hotlist alert | NCIC / custom-list alerts pushed to the agency, ~10–15 s per Flock proposals | On-device, in-car, at the moment of the voted hit — no network round trip, and no alert leaves the car |
| Searchable by | The subscribing agency, across **Flock's whole network** of cameras, for the 30-day retention window | Whoever holds the device or its verified offload export. There is no SURNIA network to search |
| Data custodian | Flock (AWS cloud) | The agency, on its own device |

## 5. Cost and value

**What Flock costs.** Third-party comparisons list the Falcon at
≈ **$2,500 per camera per year**; a 2023 Flock invoice shows 20
Falcons at $3,000 each per year. The verified local anchor: the
City of Cabot, Arkansas was **invoiced $27,500 in 2026 for 9 Flock
units** — ≈ **$3,055 per unit per year**. That price is a service
price: it includes the cameras, poles, solar, installation,
cellular data, cloud storage, maintenance, and access to the
network. It recurs every year, per unit, for as long as the
cameras are up.

**What SURNIA Mobile costs.** A Galaxy A16 runs ≈ **$50
one-time** — the project's own unit cost $50 prepaid (US street
prices vary by carrier and variant; SURNIA's design point is the
$25–$60 prepaid Android class). The SURNIA software is AGPL: $0 license, no
subscription, no per-unit fee. There is no data plan because
there is no data transmission.

**The arithmetic, shown:**

| | Flock (at Cabot's invoiced rate) | SURNIA Mobile |
|---|---|---|
| Per unit, year 1 | ≈ $3,055 | ≈ $50 (phone) + $0 software |
| 9 units, year 1 | $27,500 (invoiced) | ≈ $450 |
| 9 units, 5 years | ≈ $137,500 (9 × $3,055 × 5) | ≈ $450 — ≈ $900 even if every phone is replaced once |
| Cost per camera-year | ≈ $2,500–$3,055 | ≈ $50 in year 1; ≈ $10/yr amortized over a 5-year phone life |

Per camera-year, the recurring Flock price is roughly **50–60×
the entire one-time hardware cost** of a SURNIA unit — and that
ratio repeats every year, because one side's meter never stops
and the other side has no meter.

**What the Flock dollar buys that ours does not:** an installed,
maintained pole network the city never touches; infrared night
capture at 20–90 ft; highway-speed, two-lane capture; vehicle
attributes with every read; and a 30-day searchable corpus across
every Flock camera in the network, not just the city's own. For
an agency that needs blanket coverage of fixed locations, that
is a real product and this document does not pretend otherwise.

**What the SURNIA dollar buys that theirs does not:** the city
owns the hardware outright and holds its own data — no
third-party custodian, no per-unit subscription, no recurring
bill to keep last year's capability. The privacy posture is
structural rather than promised: a hotlist-only checker with no
network connection cannot contribute reads to anyone's network,
because there is no path for them to leave. And the capability
survives a budget vote: a lapsed Flock subscription turns the
cameras off; a SURNIA phone keeps checking lists the city
already owns.

Not counted on the SURNIA side, stated so the comparison stays
honest: officer time, the patrol car and mount (already in
service), and whatever the city runs Janus on at the shop
(existing city hardware in the kit design). Not counted on the
Flock side: nothing material — the subscription is the product's
whole point.

## 6. Honest gaps

**Where Flock is genuinely better, without qualification:**

- **Range and speed.** 20–90 ft, two lanes, 100 MPH, day and
  night. SURNIA Mobile reads plates at patrol distances and
  patrol speeds. These are not the same envelope and no software
  update closes a physics gap.
- **Night.** An 850 nm IR illuminator array against a phone LED
  flash is not a contest. Flock reads plates in darkness by
  design; SURNIA Mobile's night performance is limited and is
  not quoted here because it has not been measured.
- **Vehicle fingerprinting.** Make, type, and color with every
  read is a real investigative capability SURNIA does not have.
- **Scale.** A Flock subscription buys into every Flock camera
  everywhere. SURNIA's corpus is exactly the phones the city
  owns, and nothing else.

**Where the comparison is apples-to-oranges:** a fixed camera
watching one slice of road around the clock and a phone in a
patrol car are different instruments. Flock's model records
everyone to find the few; SURNIA Mobile's model checks the few
against a list and, in its default mode, keeps no record and no
image of anyone who did not hit — and even a hit keeps only a
small crop of the plate itself, never the vehicle. Whether blanket capture or hotlist-only
checking is the right tool is a policy decision for the city —
this document's job is only to make sure the specs and the
prices on both sides of that decision are real.

**SURNIA's own unproven points, stated the same way:** the
1920×1080 / 2×-crop camera fix is built but has not yet been
proven on the device in Corey's hands; Round 9's best-frame hit
images are specced, not built (the Dec 2, 2026 build's per-read
plate-crop stills ARE built, but have not yet been exercised on
a device); and SURNIA's OCR accuracy figures are
measured numbers from our own logs (see BUILD-REPORT.md), not
independent benchmarks. Flock's accuracy claims are vendor and
proposal claims and are labeled as such above.

## 7. Sources

- Flock Safety camera specifications (5 MP sensor, 2508×2048,
  850 nm IR array, 20–90 ft capture, 1.4 GHz quad-core, 16 GB
  storage, 30-day AWS cloud retention): Flock spec sheets as
  reproduced in municipal proposals, via the alprwatch.org FOIA
  document library.
- Falcon teardown (5 MP, 16 mm M12 lens, 1/2″ sensor, Lantronix
  Open-Q 624A compute): Center for Human Rights and Privacy
  teardown, summarized at deflockapex.org.
- Falcon V2 (IMX477-based 12.3 MP IR-optimized sensor in the
  newest board revision, LTE Cat 4): readback.ofrecord.ca
  hardware research, from FCC filings and teardowns.
- Falcon Flex capture range (~100 ft): Flock product literature
  via alprwatch.org.
- Flock pricing: AirGarage LPR comparison (≈$2,500/camera/year);
  Flock Group Inc. invoice INV-22392 (2023), 20 Falcons at
  $3,000; City of Cabot invoicing records — $27,500 invoiced in
  2026 for 9 units.
- Burst capture (~6–12 photos per vehicle): independent
  reporting on Flock capture behavior.
- Samsung Galaxy A16 5G (SM-A166U) specifications: GSMArena
  full specifications page (50 MP main / 5 MP ultrawide / 2 MP
  macro, 1080p30 video, Dimensity 6300 / Exynos 1330 variants,
  RAM configurations).
- SURNIA Mobile behavior, retention, and permissions:
  `mobile-app/SPEC.md`; cluster voting and camera-fix state:
  Round 8 build record in `mobile-app/HANDOFF.md`; hit images
  and Mode A/B design: `mobile-app/ROUND9-SPEC.md`.

## 8. Measured — December 1, 2026

Sections 1–7 were written Nov 30 from specifications — Flock's
from the manufacturer's published sheets, ours from the design.
This section is different: every SURNIA figure below was
**measured** on Dec 1, 2026, on the Galaxy A16 in Corey's hands
or in replays of his real recorded drives, and each figure names
its source. Flock's side remains manufacturer published
specifications, labeled as such. **No verified Flock
accuracy or capture-rate figure exists in our sources**, so
wherever this section touches accuracy, the comparison is
specification-versus-measurement and says so — there is no
honest way to state a percentage gap against a number Flock
has not published and we have not measured.

What changed since §6 was written: the camera fix (1920×1080
request, 2× zoom) and the current hit rule (the "Decider": no
confidence floor, every candidate checked, exact match only,
alert on ≥2 exact reads within 5 s across either engine) have
now run on the device. §6's "built but not yet proven on the
device" caveat is superseded by the measurements below — for
the **tester** build. The production Mobile and Kincade Demo
builds still carry the older single-read rule with its 0.60
confidence floor (see §8.2, last paragraph); porting the
Decider into them is a separate, pending step.

### 8.1 Fixed-mount, long-range, at-speed, day/night — Flock's designed job

This is the comparison Corey asked for directly — *how much
worse is our engine than theirs?* — and on this use case the
honest answer is that the gap is not a percentage. It is
categorical, and the measurements show why, in three layers.

**Pixels on the plate.** OCR lives or dies on pixels across
the plate. Measured on the batch-1 photo dataset (43 A16
stills, distances estimated from the images, 1–20 ft):

| Distance | Plate width, native frame | Plate width at the app's 1280 px OCR width |
|---|---|---|
| 1–2 ft | ~3,000–4,000 px | — |
| 6 ft | ~800–1,000 px | ~280 px (~47 px/character) |
| 18–20 ft | ~250–280 px | **~80 px (~13 px/character)** |

Flock's published geometry (§2) holds roughly **125 px across
a 12-inch plate across its whole 20–90 ft working range**,
because a 16 mm lens is aimed at one fixed ~20-ft slice of
road — the pixel budget does not decay with distance inside
that slice. Ours decays with the square of distance: at
18–20 ft, before Flock's working range even *starts*, a plate
in our OCR frame is ~80 px wide, ~13 px per character, below
the working minimum of any OCR engine we have tested. The 2×
zoom doubles the plate's share of the frame when it is active,
but it does not change the shape of the curve, and we have no
measured exact-read success at 18–20 ft to set against it.

**The engine.** Given pixels, the engines diverge further.
Tesseract — both the legacy engine the app bundles and the
newer LSTM engine — read **0 of 41** readable dataset stills
exactly, in every preprocessing variant tried, **including
crystal-clear 2 ft close-ups where the plate fills
3,000+ px**. Control probes isolated the cause: the plate is
located and partially read, but glyph classification fails on
this Arkansas plate design (embossed 3D glyphs, a diamond
graphic splitting the glyph row, a textured diamond-plate
border; repeatable confusions include D→Q and S→3/S→5).
Partial-credit character accuracy for the best variant
degrades with distance exactly as the pixel budget predicts:
**0.087 at ≤6 ft → 0.042 at 6–10 ft → 0.018 at ≥10 ft**.
Flock's engine is a proprietary pipeline trained on its own
capture geometry (manufacturer description); we have no
verified capture-rate figure for it, so the engine gap on
stills is stated as *measured 0/41 for general-purpose
Tesseract versus an unmeasured purpose-trained pipeline* —
not as a percentage.

**Speed and night.** Flock's published envelope is vehicles
up to 100 MPH across 2 lanes, captured as a PIR-triggered
burst of ~6–12 full-resolution stills per vehicle, with an
850 nm IR illuminator for darkness. Our measured analysis
cadence in the Dec 1 test was 33 analyzed frames logged over
a 51 s session across both engines — a continuous trickle,
not a per-vehicle burst — and **no drive-by test at any
closing speed has been run**, so our at-speed performance is
unmeasured, not merely worse. Night is likewise unmeasured:
the phone has no IR illuminator, and the only two night
stills in the dataset contain no plate in frame at all, so
they measure nothing. Against a published 20–90 ft,
100 MPH, day/night specification, SURNIA on this use case is
not a weaker entry — it is not entered. Any city that needs
fixed, long-range, at-speed, all-hours capture needs the
class of instrument Flock sells; §5 already prices it.

### 8.2 Patrol-car, close-range, officer-present — SURNIA's designed job

What the Dec 1 on-device test (tester Build 9 "Decider,"
Galaxy A16, stream 1920×1440 with 2× zoom active, both
engines running) actually proved, from the session bundles
the phone itself produced:

- **The alert rule works end-to-end on real hardware.** With
  Corey's own car as the target, the target plate was read
  **exactly 5 times within 9.1 s** (17:10:18.759–17:10:27.850),
  and the alert fired on the 2nd exact read, **4.83 s after
  the first** — the shipped rule (≥2 exact reads within 5 s)
  behaving exactly as specified. A second 9 s session with no
  target set read the same plate exactly 5 more times and
  correctly stayed silent: the reads are there when the plate
  is in view; alerting requires a loaded target.
- **The replay agrees.** Run through the shipped code,
  Corey's real Nov 30 drive log yields exactly 5 frames
  containing an exact read of his plate during the pass, and
  the alert fires once, **4.60 s after the first exact read**.
  Every one of those 5 reads scored **0.13–0.30 confidence** —
  the old 0.60 floor would have kept none of them. Confidence
  is inverted as a gate on this plate design in both
  directions: across the photo harness, **all 15 reads that
  scored ≥0.60 were wrong**.
- **The engine split is not close.** All 5 exact reads in the
  Dec 1 test — and all 5 in the second session — came from
  **ML Kit** (a general-purpose ML text recognizer, not
  plate-trained). Tesseract produced **0 exact target reads
  in 28 reads** across both sessions, consistent with its
  0/41 on stills. On this plate design, today, ML Kit is the
  engine that reads plates in the live app; Tesseract's
  contribution to the hit path in these tests was nil. (The
  photo harness measured Tesseract only — ML Kit was never
  run against the stills, so no stills figure for it exists.)
- **The false-alert guard held.** Exact match only, no fuzzy
  alerting: in the Nov 30 drive log the engine misread the
  target plate as a one-character-off look-alike **4 times in
  ~10 s** (a systematic S→5 confusion). Under the shipped
  rule those reads are recorded and shown to the officer as
  look-alikes and never alert — and the alert itself reads
  "confirm the plate by eye before acting." A repeat-count
  rule over fuzzy matches would have alerted on an innocent
  plate; that failure mode is designed out, at the measured
  cost of requiring two exact reads.
- **One hardware limit is now settled, not suspected:** the
  A16's camera probe reports 4 cameras and **no guaranteed
  concurrent-camera combination** — the conditional
  second-camera mode cannot engage on this handset. The
  single main camera is the configuration, permanently,
  on this phone.

Stated with the same plainness: the Dec 1 test was a
close-range test with the target vehicle in view of a
handheld phone, and **the distance was not logged** — it
proves the rule and the engine at patrol-car distances, not
a maximum range figure, and §8.1's pixel table is the reason
no long-range figure is claimed. And the build measured here
is the **tester**: the production Mobile and Kincade Demo
builds still decide hits with the older rule and its 0.60
floor — the floor this section's data shows discarding every
real exact read in the drive log. Nothing in §8.2 describes
the production builds until the Decider is ported into them.

### 8.3 What is still unmeasured — and the cheap tests that close each gap

- **Drive-by speed.** No pass test at any closing speed
  exists. Closing test: the target car parked, the phone car
  driving past at 25 / 35 / 45 MPH, exact reads per pass
  counted from the session bundle. Cost: one outing, no
  purchases.
- **Night / IR.** Unmeasured (§8.1). Closing tests, in
  order: (1) **free** — the TV-remote test in
  `NIGHT-KIT.md` (point a remote at the A16's main lens in a
  dark room; whether the sensor sees the remote's IR through
  its IR-cut filter is the floor fact); (2) ~$20 — a
  commodity 850 nm IR flood against Corey's car at 20 and
  40 ft. The purchase is a spending decision; the remote
  test is not.
- **ML Kit on stills.** The 0/41 figure is Tesseract-only.
  The harness has engine slots for ML Kit-class engines that
  were never run; until they are, the stills benchmark
  describes one engine, not the app.
- **Test distance logging.** The Dec 1 bundles record
  everything except how far the phone was from the plate.
  Future field tests should note the estimated distance per
  session (the bundle has a notes field) so a range claim can
  eventually be made from data instead of geometry alone.
- **Flock's real-world capture rate.** No verified figure
  exists in our sources. Until one does — an independent
  benchmark or a jurisdiction's audited numbers — any claim
  of the form "SURNIA is X% as accurate as Flock" would be
  invented, and this document will not carry one.

### 8.4 Sources for §8

- Dec 1, 2026 on-device tester sessions (Build 9 "Decider,"
  v1.9, Galaxy A16 SM-A166U, Android 16): session bundles
  `surnia-session-20261201-170938` (51 s, target set, alert
  fired) and `surnia-session-20261201-171029` (9 s, no
  target), REPORT.txt + session.json in each —
  `~/workspace/surnia-ocr-test/incoming/`.
- Nov 30, 2026 drive-log replay through the shipped
  PlateCanon + HitDecider: Build 9 record in
  `~/workspace/surnia-ocr-test/HANDOFF.md`; independent
  five-rule replay and photo-set analysis:
  `~/workspace/ai-compute/harvest/duet-burn-2026-12-01/p1-surnia-analysis/`
  (Duet whole-build analysis, Dec 1, 2026).
- Photo-dataset benchmarks (43 A16 stills, 41 with a plate in
  frame; plate pixel widths vs distance; 0/41 exact; control
  probes): `~/workspace/surnia-ocr-test/eval-harness/INTAKE.md`,
  `out/summary.md`, `out/summary-preproc.md`.
- Night-test protocol: `~/workspace/noctua-1.0/NIGHT-KIT.md`.
- Flock figures: manufacturer published specifications as
  sourced in §7 — unchanged, and labeled as specifications
  wherever §8 uses them.
