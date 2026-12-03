# Project SURNIA — a city-owned, open-source ALPR design for Cabot, Arkansas

**Status: design and reference implementation. Nothing in this repository is deployed, and nothing here authorizes capturing a single plate.**

**Scope — "the Council" means the governing body.** SURNIA is written as a model for any law-enforcement agency, not for one city. Where this repository says "the City Council" or "the Council," read *the governing body with authority over the deploying agency* — a city council for a municipal police department, a quorum court for a county sheriff's office, or the equivalent body for any other agency. Cabot, Arkansas is the case this draft was written against, not a limit on who can adopt it.

**Name (Nov 27, 2026):** this system was renamed **SURNIA** — for the northern hawk-owl, *Surnia ulula* — on Nov 27, 2026. It was developed and reviewed under the name NOCTUA; the review-round records, version folders, and UI drafts 1–6 in this repository keep that name, as the record of what they were.

## Get the apps — access is gated

**The working scanner builds are not public downloads.** As of
December 2, 2026, every hosted build sits behind a per-person sign-in,
and access is granted one person at a time through a request the
project owner approves. A plate scanner is dual-use; the gate is the
accountability trail — access is personal, activity is tied to the
sign-in identity, and misuse is the user's own responsibility. The
full workflow is documented in
[`ACCESS-WORKFLOW.md`](ACCESS-WORKFLOW.md), and the gate's source is
in [`access-dashboard/`](access-dashboard/).

**Web apps — any modern phone browser, Android or iPhone, nothing to
install.** On iPhone, open a link in Safari and use Share → Add to
Home Screen to run it like an app. Each link asks for sign-in first;
without an approved grant it stops at the login:

- **The Front Door (start here)** — https://surnia-field-kit.pages.dev/portal/
  — the one link that is shared: the tester, every gated build, the
  APK tester download, and this repo, behind the same approved
  sign-in. It is its own grant in the dashboard (key: `portal`).
- **SURNIA Mobile (web)** — https://surnia-field-kit.pages.dev/mobile/
- **SURNIA Kincade Demo (web)** — https://surnia-field-kit.pages.dev/kincade/
- **SURNIA OCR Tester (web)** — https://surnia-field-kit.pages.dev/ocr-tester/
- **About page (public)** — https://thestoicopposition.com/surnia-tester.html

**Request access:** fill in the
[SURNIA Access Request form](https://docs.google.com/forms/d/e/1FAIpQLScafIIx4byNz4j24pW5S-oKkHVBxldy2cJzNhrRZ6HqSyiFIA/viewform)
(who you are, your organization, the email you will sign in with, and
why you need it). Approved requests are added in the access dashboard;
sign-in starts working within about 15 minutes of approval.

**Android apps (APK)** are offline by design — no INTERNET permission,
nothing to sign in to — so no sign-in can be enforced inside them. The
OCR Tester APK therefore downloads from behind the Front Door's gate,
with the terms in plain sight next to the download (access is
personal; misuse is the holder's responsibility — the canonical text
is [`TESTER-CONSENT.md`](TESTER-CONSENT.md)); the other Android builds
are hand-delivered to approved testers, and every hand-out is recorded
in the dashboard. The apps contain **no hot list** — every operator
loads their own.

**Feedback:** feedback@autviam.net — test reports, breakage, and
questions all go there. The feedback channel and the tester consent
are documented in [`FEEDBACK.md`](FEEDBACK.md); how the loop improves
the builds is in [`FEEDBACK-LOOP.md`](FEEDBACK-LOOP.md).

> ## ⚠️ DEVELOPMENT BUILDS — NOT DEPLOYMENT-READY
>
> Every version in this repository — including the newest, **1.2.8** — is a
> **development build**. None is approved for deployment, and none may be used
> to operate a live ALPR system. The multi-round hostile review process
> documented here has found real vulnerabilities in successive versions
> (including a fail-open two-factor authentication defect in 1.2.4, found by
> Security Round 1, and three blocker findings in 1.2.6, found by Round 9);
> each round's findings are published in that round's synthesis, and later
> versions exist because earlier ones were **not** good enough. The current
> version, 1.2.8, has passed its builder battery and an independent cold
> verification, and the code loop has **converged** under the project's own
> criteria 1–4 (Round 10 record and convergence addendum, in `council10/`).
> Convergence is a code-review outcome only — it certifies nothing about
> deployment readiness and lifts none of the gates below. Independently
> of code state: **no camera goes live until a non-waivable, independent
> penetration test of the deployed pilot has been completed**, the governing body has adopted the written policy, ACIC's terms are in place, and the governing body separately authorizes a pilot after a public hearing. See
> [RELEASES.md](RELEASES.md) for the per-version record.

**Round 10 update (Nov 26, 2026):** Round 10 — the final code gate for
1.2.7 — closed **NOT CONVERGED**, on a single branch of one criterion
(criterion 2): an anchor-fence reason-promotion gap in 1.2.7, in which a
genuine checkpoint disagreement evaluated while the anchor fence stands for
a file-state reason is never promoted into the fence record, so a later
clean evaluation could clear the fence with the disagreement leaving no
trace. The commissioned scoped **1.2.8** micro-build fixed that branch
(and the round's remaining ceremony and hotlist items); the chair's
independent cold verification of 1.2.8 passed (full battery SUCCESS, W
battery 6/6), and by the convergence addendum to the Round 10 synthesis
the **code loop is CONVERGED under criteria 1–4 at 1.2.8**. The full
Round 10 record is in [`council10/`](council10/). Convergence is not a
deployment approval: the builds here remain **DEVELOPMENT BUILDS — NOT
DEPLOYMENT-READY**, and the deployment gates (the non-waivable
independent penetration test of the deployed pilot, the city attorney's
answers, and the policy / Commission / governing-body authorization gates) all
stand.

Cabot, Arkansas (pop. ~26k) currently leases 9 Flock ALPR cameras (8 Falcon + 1 Flex; $27,500 invoiced in 2026 — invoiced, not shown paid — on staggered 24-month tranches; the hardware remains Flock's). The department's own reported figures for Jan. 1 – Jun. 30, 2026: 8,040,000 plates scanned, 688 hot-list matches (8.56 per 100,000 reads), 7 stolen vehicles recovered, 19 arrests.

This repository is the working design for a possible city-owned alternative: commodity LPR cameras, open-source detection/OCR, all data on a city server, designed in the open by a Citizens Commission, and implemented only if the governing body separately authorizes it after a public hearing. SURNIA is named for the northern hawk-owl (*Surnia ulula*) — the owl that watches in the open; the formal documents keep their plain titles.

## NOCTUA 1.0 (Nov 24, 2026)

The production rewrite lives in [`1.0/`](1.0/): Janus 1.0 (two-key Tier 3, evidence export, cumulative statutory-report counters, dead-man heartbeats, provisioning/backup/restore tooling, Frigate bridge, verified demo dataset), the network/install/operations guides, CONTINGENCIES and CANT-DO, the failure-mode simulator, and the integration record explaining what the simulation findings changed. The v0.9 reference build below it in this repo is preserved as history.

## The development record, 1.2.3–1.2.8 (Nov 24–26, 2026)

Development continued in the open after 1.2.2. Each version folder
(`1.2.3/` … `1.2.8/`) contains that build's code (Janus, Sentinel, and the
operations scripts), its build report (`TRACK-*-REPORT.md`), and — where an
independent cold verification was run — the verification record
(`VESPER-VERIFICATION-*.md`). The hostile multi-AI council review continued
round by round; each round's brief, the individual seat reviews, and the
chair's synthesis are published in `council3/` … `council10/` and
`security-round/` (a dedicated threat-model round on 1.2.4). Every seated
round returned **NOT CONVERGED** — that is the process working as designed,
and it is why the warning above applies to every version here. Round 10,
the review of 1.2.7, closed NOT CONVERGED on a single criterion-2 branch;
the commissioned 1.2.8 micro-build addressed that branch, the chair's cold
verification passed, and the code loop converged by addendum to the
Round 10 synthesis. [RELEASES.md](RELEASES.md) indexes
every version with its battery result, verification status, and reviewing
round.

Two design documents are published as **draft specifications — not built**:
the **Prytaneum** credentialing mechanism (`credentialing/`), under which a
credentialing foundation could certify cities to run SURNIA on 90-day timed
certificates and revoke certification for abuse, and **ARGUS v0.2**
(`argus/`), a read-only advisory LLM monitor design (no system credentials,
its output never a daemon input).

## Field test — December 2, 2026

The mobile app left the emulator on December 2, 2026. The instrumented
OCR test build (v1.11-pipeline) ran a 52-second session on a Samsung
Galaxy A16 — daylight, close range — against a voluntary two-plate demo
hot list: the builder's own vehicles. Its frame-level log is the
evidence for everything in the first list below. The patrol build of
SURNIA Mobile ran the same afternoon and, by the operator's direct
report, alerted almost immediately in both landscape and portrait; the
patrol build's reads stay in its encrypted on-device store and are not
exported, so that part rests on the operator's report, not a log.

**What the data proves:**

- 85 plate reads in the session, every one of them from the on-device
  ML Kit recognizer. The alert rule (two exact reads within five
  seconds) closed its pair 0.76 s after the first exact read of one
  hot-list plate (22 exact reads) and 0.28 s after the first exact
  read of the other (15 exact reads).
- Zero false exact matches in the session's 85 reads — and none across
  roughly 200 candidate frames logged on December 1–2. Look-alike
  reads (one character off, or truncated) were displayed and never
  alerted.
- That morning, on the previous pipeline, the same phone produced the
  two exact reads of one plate 24.2 s apart — a miss under the alert
  rule. The ML-Kit-first pipeline removed that miss pattern.

**What it does not prove:** drive-by speed, night or infrared
lighting, longer distances, rain or glare, oblique angles, battery
and thermal behavior over a long patrol, and anything on iOS. None of
those has been tested yet.

**Stated plainly:** the second OCR engine (Tesseract) contributed zero
exact reads across December 1–2 — the ML Kit recognizer carries the
pipeline, and no dual-engine claim is made. The test build's
session-video recorder currently produces empty files; the session's
visual evidence is its logged reads and still frames. And the gates
below are unchanged and unwaived: this was the builder testing his own
vehicles, not a pilot, and nothing here is deployed.

## Build update — December 3, 2026

- **Hit-link build.** The scanner (`surnia-mobile-hitlink.apk`) now
  pushes a Decider-confirmed hit over a local Bluetooth link to the
  Janus console: plate, timestamp, unit id, the captured still AND the
  zoomed plate crop, and the vehicle description on file. A hit counts
  as sent only on the console's receipt; otherwise it waits in an
  AWAITING LINK state with the reason shown — nothing is silently
  dropped. The console (Janus v1.5.0-link) sounds its own alert,
  raises the pulsing red 1 HIT state, and auto-opens the verification
  window (still + crop + plate + description; Confirm/Dismiss written
  to the audit chain). The tablet+scanner build is v1.4.0. The
  two-car demo hotlist ships loaded, survives restart, and the app
  states its loaded count at startup. The scanner's manifest carries
  no INTERNET permission — the link is local by design. Bench state:
  APK verification passed and the protocol test suite is green
  (74 JUnit tests, 13 of them new hit-link tests; console bench
  harness 25/25 with image hashes matching in and out). The on-device
  Bluetooth pairing run is still owed and is not claimed here.
- **Storage position, final:** capability yes, recommended no.
  Store-all is a per-device option a deployment may choose; the
  shipped default and the stated recommendation remain hotlist-only.
- **ARGUS is live in the lab** on the project's own hardware (a 2016
  GTX 1050 Ti) — read-only, no Janus credential. Access is gated at
  https://argus-access.autviam.net (request form + owner approval);
  the public demo is the simulation-only Colab copy. The ARGUS v1
  convergence council has not finished; no hard launch before it
  converges. Council status: `argus/COUNCIL-STATUS.md`.

## The gates come first

Nothing in this design goes live until, in order:

1. The governing body adopts a written ALPR policy (in Arkansas, Ark. Code § 12-12-1805(a)(3)) — a draft is in `spec/written-policy-draft.md`.
2. ACIC answers, in writing, how hot-list access works for a city-operated system — Path A (matching stays on the dispatch/ACIC side), Path B (the city server is a CJIS system, priced before any build), or Path C (approved vendors only; the pilot stops). *(Update, Nov 25, 2026: ACIC answered — a no-vendor, city-operated system can receive the hot-list file under an MOU; the file is delivered by ACIC email four times daily and there is no real-time interface. The answers rest on ACIC policy, not statute; the legal questions remain with the City Attorney.)*
3. The Citizens Commission (7 volunteers) reports, and the governing body votes to authorize a limited pilot after a public hearing, with an automatic sunset.

The design is built on **labeled assumptions**: Path A is the planning assumption; the historical-search authorization is a configurable gate pending the City Attorney's opinion. An answer that changes a path changes settings and prices, not the architecture.

## What's here

| Path | Contents |
|---|---|
| `index.html` | Front door — routes to the demo handout (`ui/demo-handout.html`) |
| `sim/index.html` | Pilot simulation — the Nov 23, 2026 pilot spec as a working model, locked to Cabot's real match frequency; synthetic data |
| `cpd-console.html` | Demonstration operations console — simulates its backend; the production console is this interface wired to the Janus API |
| `spec/` | Pilot spec v1, pilot spec v2 (current), and the draft written policy |
| `deploy/` | The deploy package: Janus (the front-door service), Sentinel (the witnessed audit chain), retention job, Frigate configuration, runbook |
| `sim/` | The auditable Python simulator core, its report, and the council demo script |
| `council/`, `council2/` … `council10/` | The hostile multi-AI review rounds and their syntheses — disagreements preserved |
| `security-round/` | The dedicated threat-model round on NOCTUA 1.2.4 |
| `1.0/` … `1.2.8/` | The versioned builds, oldest to newest — all development builds, none deployment-ready |
| `credentialing/` | The Prytaneum credentialing-foundation spec (draft — not built) |
| `argus/` | The ARGUS v0.2 advisory-monitor spec (draft — not built), plus `COUNCIL-STATUS.md`: the Dec 2, 2026 ARGUS council record — full six-seat bench, dispatched in parallel, findings pending |
| `RELEASES.md` | The per-version index: battery results, verification status, reviewing round |
| `ACCESS-WORKFLOW.md` | The access gate: how builds are gated, the request/approve flow, the dashboard, and the sync |
| `access-dashboard/` | The gate's own source: dashboard Worker, policy reconciler, 2FA and god-mode requirements, and the backup-admin / break-glass provision (`BACKUP-ACCESS.md`) |
| `TESTER-CONSENT.md` | The canonical tester acknowledgment — one wording, used in the request form, the feedback doc, the testers' Space, and beside the front door's APK download |
| `FEEDBACK.md`, `FEEDBACK-LOOP.md` | How testers report back and share test reads, and how the daily loop turns reports into measured build improvements |
| `THREE-DEVICE-LINK.md` | The three-device patrol spec: scanner, tablet console, and the city phone as gateway — signed list packages down, receipt-gated scan bundles up, signal-loss behavior included |
| `COMPARISON-FLOCK-VS-SURNIA.md` | The side-by-side record: the incumbent vendor system vs. this design, costs and rules |
| `builds/` | Current mobile build notes, the v0.1 soft-launch release notes, and the iOS route |
| `field-tests/` | The December 2, 2026 on-device field-test session analysis |
| `mobile/` | The mobile app's spec, test plan, settings audit, and QA records |
| `ocr-eval/` | The web OCR engine evaluation (PP-OCR vs. Tesseract on a 43-photo Arkansas plate set) |
| `foundation/` | The SURNIA Foundation structure and handoff report — the governance council is staged with all seven seats briefed; its findings panel stays marked PENDING until the council actually reports |
| `FIXED-NODE.md`, `NIGHT-KIT.md` | Fixed-node design (weatherproofed phone nodes) and the 850 nm IR night kit notes |

## The design in one paragraph

Every access goes through one front door (**Janus**): named individual accounts only, every search tied to a validated case number with a stated justification, historical searches behind a judicial-authorization gate, and the outside auditor read-only. Every allowed *and* blocked action is written to an append-only, hash-chained audit log (**Sentinel**) whose entries never contain plate text (keyed references only); the chain streams to an outside sink and is anchored by daily signed checkpoints held outside the department. Non-hit reads are deleted at 14 days — really deleted (secure-delete + vacuum), except records under legal hold. The statutory six-month report (Ark. Code § 12-12-1805) is a designed output, compiled from plate-free outcome records preserved 18 months.

## What the review found

This design was put through a hostile review by four AI systems before any of it was shown to anyone (see `council/`). Their unanimous verdict: proceed with the Commission and the gated pilot; do not authorize operational replacement yet; and do not oversell what is proven. The fixes they forced — including two defects found in this code and repaired the same day (plate text in the audit chain; deletions that weren't erased at the file layer) — are folded into spec v2 and the current deploy package. The rounds that followed (3–9 and Security Round 1) kept finding real defects in successive builds; the record is published in full so any reader can check that claim round by round.

## License

The SURNIA code in this repository is licensed under the **GNU Affero General Public License v3 (AGPLv3)** — see [`LICENSE`](LICENSE) for the full text. The AGPL's copyleft, including its network-use clause, means anyone who distributes the code or runs a modified version as a network service must offer that version's source under the same license: no one can close it and sell it back.

The license covers the code only. It does **not** license the SURNIA name or the owl mark, which are reserved to the project's distributing steward, The Stoic Opposition. Forks are welcome under the AGPL, but a fork may not call itself SURNIA or use the owl.

## Trademark

**SURNIA™** and the owl mark are trademarks of The Stoic Opposition (claimed with ™; not federally registered). Trademark use is free only as allowed by [`TRADEMARK.md`](TRADEMARK.md) — truthful reference and unmodified redistribution are permitted at no charge; modified versions, commercial services, and any use implying endorsement require prior written permission. Trademark permissions are granted in the steward's name by the SURNIA Foundation (working name of the planned stewardship body; not yet a formed legal entity — until it is formed, The Stoic Opposition itself is the licensor). See also [`NOTICE`](NOTICE) for attribution and third-party notices.

Built for public reuse by any city asking the same questions. Read the spec's source notes before quoting any figure: other cities' numbers are reported figures, not quotes, and Cabot's cost figures are qualified planning estimates, not bids.
