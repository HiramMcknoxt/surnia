<!-- VESPER · the evening watch -->

# SURNIA Operator Console — UI build notes

This folder holds the operator-console UI drafts, published so they can be
opened and played with directly. **These are design prototypes, not the
production console** — they run on synthetic sample data shaped like the
converged SURNIA 1.2.8 API, and no draft here is connected to a live
system.

**Rename note (Nov 27, 2026):** the system was renamed **SURNIA** on
Nov 27, 2026. Drafts 1–6 were published under the former name, NOCTUA,
and their entries below keep that name as written; draft 7 is the
first under SURNIA.

## Convention

- Every UI draft lands in this folder as a dated, self-contained HTML
  file: `console-draft-YYYY-MM-DD.html`.
- Each draft gets a dated entry in this file on the day it lands: what it
  is, what changed since the previous draft, and what is known to be
  missing or wrong with it.
- Drafts are never edited in place after publication — a fix is a new
  dated draft, so the design history stays readable.
- The production console is built against the final API only after a
  draft passes Corey's hands-on feel test.

## 2026-11-26 — first published draft

File: `console-draft-2026-11-26.html` (single self-contained HTML file;
open it in any browser).

**What it is.** The staging design prototype for the NOCTUA operator
console, built against the converged 1.2.8 API shape. All data is
synthetic sample data (fictional Cabot PD plates, cases, and cameras).

**Surfaces.**

- **Hits Queue** — unverified hits with plate, alert type, case,
  location, camera, and read confidence; disposition actions per hit.
- **Search** — tiered search; Tier 3 (historical) is gated behind a
  judicial instrument + case number + second-supervisor approval, with
  the pending state visible while approval is outstanding.
- **Suppressions & Holds** — suppression and hold management with
  two-key release; under the standing anchor fence the release is
  correctly refused and the attempt is chained to the audit log.
- **Hotlist Approvals** — pending listings with approve/reject.
- **Audit Log** — the hash-chained audit viewer, with keyed `href:`
  plate references.
- **Health** — anchor fence, ceremony, and enrollment states.

**Interaction details.**

- **Confirm & Dispatch** opens a confirmation step before anything is
  dispatched: the dialog summarizes the hit and requires the operator to
  tick **"I verified this plate read"** before the final Confirm button
  dispatches; Cancel leaves the hit untouched.
- **Demo / Clean toggle** in the header: Demo shows the sample data for
  trying flows; Clean shows the empty, production-shaped state (zeroed
  counts, clear queues, empty-state placeholders). Switching back
  restores Demo exactly.
- **Styling** — rounded, modern pass: 20px-radius cards, pill-shaped
  buttons, navigation, and segmented controls, rounded inputs and modal.
- **The NOCTUA owl mark hovers** over the sidebar — gentle idle
  levitation with a pulsing shadow, livelier on hover, blinking eyes;
  reduced-motion preferences are respected.

**Known gap (stated honestly).** This draft predates the
comparison-panels fix Corey directed on Nov 26: the dispatch
confirmation does not yet visually separate the **camera read** (the
plate image and vehicle that generated the alert) from the **hotlist
entry** (the plate and description the system is watching for), so it is
not obvious at a glance which plate is the read and which is the wanted
listing. That fix is in build now and will land as the next dated draft.

## 2026-11-26 — draft 2: the comparison-panels fix

File: `console-draft-2026-11-26-2.html` (single self-contained HTML file;
open it in any browser).

**What changed.** Every hit is now split into the two things an operator
is actually comparing, side by side, so the camera read can never again
be mistaken for the listing it matched:

- **1 — What the camera saw.** The camera frame for the alert, with a
  **Whole vehicle / Plate close-up** toggle; the plate as the camera read
  it; and the vehicle, camera location, time, and read confidence behind
  the read.
- **2 — What's on file in the system.** The watchlist plate, labeled as
  the plate being looked for; the vehicle on file; why it is wanted; and
  the source the listing came from.
- **How they compare.** A match bar under the two panels states the
  comparison in plain language — whether the plate the camera read
  matches the plate the system is looking for, and whether the vehicle
  matches too.
- **Dispatch dialog.** The Confirm & Dispatch confirmation repeats the
  same side-by-side comparison, and its attestation now reads **"I
  compared the camera side (left) with the record on file (right)"** —
  the operator attests to the comparison itself, not just to the read.

**Why.** This came straight out of Corey's hands-on test of draft 1: the
dispatch dialog showed one description and one plate number, and he
could not tell whether that plate was the one the camera had read or the
one the system was looking for. A verification step whose two sides are
indistinguishable makes the attestation meaningless, so the two sides
are now unmistakable at a glance — in the hit rows and again in the
dialog at the moment of dispatch.

Everything else from draft 1 carries over unchanged: the six surfaces,
the Tier 3 gate, two-key release, the Demo / Clean toggle, the rounded
styling, and the hovering owl mark. Still a design prototype on
synthetic sample data, awaiting Corey's hands-on feel test.

## 2026-11-26 — draft 3: the dispatch-dialog repair

File: `console-draft-2026-11-26-3.html` (single self-contained HTML file;
open it in any browser).

**What changed.** Draft 2 put the comparison panels in the hit rows, but
its Confirm & Dispatch dialog still opened on a single merged box — one
plate, one description, and no camera image anywhere — even though the
attestation asked the operator to confirm they had verified the read
"against the camera image." Corey screenshotted it and asked the only
question that matters: **"what am I comparing this to?"** The dialog
itself is now the comparison:

- **An explicit explainer opens the dialog** — "What you are comparing" —
  stating in plain language that confirming a dispatch means comparing
  two different things, and naming them before either is shown.
- **A — Camera photo.** The actual camera frame that generated the
  alert, with the **Whole vehicle / Plate close-up** toggle, and the
  plate read from that photo.
- **B — Hotlist record.** The record the system matched against: the
  plate being looked for — labeled, in the panel, **not a camera read** —
  plus the make/model on file and why it is wanted.
- **An A-vs-B divider** separates the two panels so the eye can never
  merge them into one record.
- **The match bar is rewritten** in the same A/B terms, stating how A
  and B compare.
- **The attestation checkbox names A vs B**: the operator ticks that
  they compared **A (the camera photo, left)** against **B (the hotlist
  record, right)** — the attestation finally describes the act it
  certifies.
- **Queue panels relabeled** to the same A/B terms, so the vocabulary is
  identical from the queue row through the dialog to the attestation.

**Why.** A verification dialog that shows only one side of the
comparison — and references an image it does not display — asks for an
attestation it does not support. Draft 2 fixed the queue and carried
the old dialog along; this draft fixes the dialog, which is where the
attestation actually happens.

Everything else carries over from draft 2: the six surfaces, the Tier 3
gate, two-key release, the Demo / Clean toggle, the rounded styling,
and the hovering owl mark. Still a design prototype on synthetic sample
data, awaiting Corey's hands-on feel test.

## 2026-11-26 — draft 4: the key, and real cars on real roads

File: `console-draft-2026-11-26-4.html` (single self-contained HTML
file; open it in any browser). This draft is larger than drafts 1–3
(1,353,774 bytes) because the four camera photos are real photographs,
inlined into the file as data URIs — the file still has no external
assets beyond the Google Fonts stylesheets drafts 1–3 also used.

**What changed — the fence is now a door with a key.** In drafts 1–3,
Suppressions & Holds stood behind the anchor fence, and every two-key
release was refused: correct behavior, but a dead end for anyone trying
the console. Corey's verdict: **"I've seen the door, now let me see the
key."** The refusal is now the start of a walkable ceremony instead of
the end of one:

- **The Answer Key.** Suppressions & Holds carries a 4-step answer key
  that walks the standing divergence **D-118** the way the real system
  resolves one: open the divergence and compare the two checkpoints
  side by side; accept it as a *second* supervisor; watch fence
  **F-07** clear; then release.
- **Refusals are logged, not just shown.** Acceptance is a two-key act:
  Sgt. Keller — the supervisor who raised the divergence — cannot
  accept his own checkpoint disagreement. Trying it is refused *and the
  refusal is chained to the audit log*; escalating instead is also
  offered, and also logged. A second supervisor (Lt. Osei) can accept,
  and the acceptance is what clears the fence.
- **The fence clears everywhere at once.** On acceptance, the header
  pill, the Audit Log fence state, and System Health all flip to
  Cleared / Unfenced together — one state, three views of it.
- **Releases then complete.** With the fence down, a Release… takes two
  different keys plus a reason, the row flips to **Released**, and the
  holds count drops. Nothing about the two-key rule relaxed to make
  this work — the ceremony was completed, not bypassed.
- **"What gets logged for a release."** An in-page panel in
  Suppressions & Holds answers the question Corey asked while testing:
  both key-turners, the item, the time (CT), the reason, the fence
  state, and the outcome are chained on *every* attempt — blocked
  attempts included — while a suppressed vehicle's raw plate is never
  logged, only its keyed `href:` reference.
- **The Audit Log updates live.** The acceptance, the fence clearing,
  blocked attempts, and completed releases appear at the top of the
  log as they happen, with prev → hash links and a rising entry count,
  so the whole ceremony can be watched in the chain.

**What changed — the camera photos are cars on roads.** Corey asked
for real pictures of vehicles matching the sample descriptions, the
way a roadside camera actually catches a car. All four camera frames
are now roadside-style photographs: a silver Ford F-150 stopped at a
red light in a crosswalk, a blue Toyota Camry in motion on a city road
(side profile), a white Chevrolet Tahoe rolling through an
intersection, and a grey Subaru Outback crossing an intersection. No
readable real plate appears in any of them; the sample plates and the
rendered plate close-ups are unchanged, and the captions say plainly
that the photos are stock stand-ins — the sample data is fictional, so
there is no actual vehicle to photograph. In the real system this
frame is the camera's own capture.

**Correction, recorded honestly.** The first Camry photograph in this
round was a car parked at a residential curb, and the caption under
the queue claimed all four photos were caught on the road in motion —
which overstated that one. The Camry photo was replaced with the
in-motion shot above and the caption corrected before this draft was
published.

Everything else carries over from draft 3: the six surfaces, the A/B
comparison panels and dispatch dialog, the Tier 3 gate, the Demo /
Clean toggle, the rounded styling, and the hovering owl mark. Still a
design prototype on synthetic sample data, awaiting Corey's hands-on
feel test.

## 2026-11-27 — draft 5: the owl, in the tab

File: `console-draft-2026-11-27.html` (single self-contained HTML
file; open it in any browser). The only change from draft 4 is the
page icon — everything else (the answer key, the logging panel, the
roadside photos, the A/B dialog) is draft 4 unchanged. The file grows
to 1,686,547 bytes because the PNG icon sizes are inlined as data
URIs alongside the four camera photos; still no external assets
beyond the Google Fonts stylesheets.

**What changed.** Draft 4's head carried an empty placeholder
favicon, so browser tabs and link cards had nothing to show and fell
back to the host's generic letter. Corey spotted it on his phone —
the console's link card wore a grey "H" — and asked for "the owl icon
you made." The head now declares the NOCTUA owl, the sidebar's own
gold-on-dark-navy mark:

- an **SVG favicon** — the owl mark itself, inlined into the head;
- **PNG icons at 192 and 512** for launchers and previews;
- an **apple-touch-icon at 180**, so a home-screen save gets the owl
  too;
- a **theme-color** matching the mark's dark navy;
- **Open Graph title, description, and image** (the 512 owl), so a
  shared link previews with the owl and the console's name instead of
  a placeholder letter.

## 2026-11-27 — draft 6: sign-ins, not name-pickers

File: `console-draft-2026-11-27-2.html` (single self-contained HTML
file; open it in any browser). The change from draft 5 is who the
console believes you are: the name-pickers are gone, replaced by
simulated sign-ins. Everything else — the A/B dispatch dialog, the
answer-key fence walk, the "What gets logged" panel, the roadside
photos, the owl icon — is draft 5 unchanged. The file grows slightly
to 1,702,855 bytes; still no external assets beyond the Google Fonts
stylesheets.

**What changed.** Playing the earlier drafts, Corey caught the hole
in the ceremony: asked how two users log in at the same time to turn
their keys, he said "It feels like I can just pick a name and do it."
He was right — the two-key flows let you choose whose name turned the
key from a dropdown, so the demo taught the choreography without the
identity check that makes it mean anything. Now the key that turns is
whoever is *signed in*:

- **Three demo accounts.** The answer key on Suppressions & Holds
  lists Keller, Osei, and Alvarez, each with a demo password and the
  6-digit authenticator code their app would generate — printed on
  purpose, because this is sample data. In the real system the
  password is secret and the code comes only from that person's own
  authenticator app or hardware key.
- **A sign-in dialog guards the keys.** Accepting divergence D-118
  and turning either key of a two-key release first opens a sign-in:
  pick the operator, enter *their* password plus their TOTP code —
  or take the simulated FIDO2 hardware-key tap instead. A hint under
  the dialog shows the selected operator's demo credentials.
- **Key 2 cannot be Key 1's person.** Sign in for the second key as
  the operator who turned the first and the sign-in is refused — two
  keys means two people, enforced the same way the real control
  enforces it.
- **Keller still cannot accept D-118.** The fence is holding Keller's
  own checkpoint disagreement; signing in as Keller to accept it is
  refused. The acceptance has to come from a different supervisor.
- **Every attempt is chained.** Each sign-in, failed attempt, and
  refusal is written live to the Audit Log — the chain records the
  refused attempts too, not just the successes. A session pill in the
  sidebar shows who is signed in and offers Switch user / Sign out;
  switching and signing out are logged as well.

## 2026-11-27 — seventh published draft (first as SURNIA)

File: `console-draft-2026-11-27-3.html` (single self-contained HTML
file; open it in any browser). The only change from draft 6 is the
name: the system was renamed **SURNIA** on Nov 27, 2026 (Corey's pick
from a conflict-screened shortlist; NOCTUA collided with a well-known
PC-cooling brand). Page title, link-card metadata, sidebar brand, the
owl's aria-label, body copy, and the footer now say SURNIA. Every
flow — simulated sign-ins, the two-key release, the answer-key fence
walk, the A/B dispatch dialog, the roadside photos — is draft 6
unchanged, and drafts 1–6 are untouched, byte for byte.

## 2026-11-27 — draft 8: the presentation build

File: `console-draft-2026-11-27-4.html` (single self-contained HTML
file; open it in any browser). This is draft 7 hardened for live
presentation — Corey will demo it to officials and colleagues with no
live API and no cameras behind it, so the pass was about the demo
never contradicting or stranding him: every control works, every flow
completes, and every number on every screen agrees with every other.
No design, layout, or feature changes; drafts 1–7 are untouched.

**What changed.**

- **Actions that said "written to audit chain" now write one.** In
  draft 7, hit dispositions (including dispatch confirmations),
  hotlist decisions, quick searches, Tier 3 submissions, and the
  health snapshot toasted a claim the Audit Log never backed — the
  entry count didn't move. All five now chain a real entry through the
  same addAuditEntry path the sign-ins and releases use, and the
  decided rows, result badges, and toasts cite the actual entry
  number.
- **Counts that went stale are live now.** The Verify-chain toast
  hardcoded "88,412 entries", the Refresh toast hardcoded "4
  unverified hits", and the topbar "3 approvals pending" pill never
  changed when approvals were decided. All three compute from the
  current state, and the Demo/Clean toggle keeps the pill truthful in
  both modes.
- **Three data contradictions fixed.** The "Oldest waiting" stat said
  11 minutes; the queue's own timestamps say 33 (oldest hit 22:18:57,
  chain head 22:52:03) — corrected, and it recomputes as hits are
  dispositioned. The decided-this-shift list cited audit #88397 for
  the 18:12 CAB-2026-1160 approval the chain records as #88405 —
  corrected. The verified RTA 610 card said "Confirmed by Ofc. Ruiz
  at 21:58" while the audit entry it cites (#88412) records Sgt.
  Keller at 22:52:03 — the card now matches the chain.
- **Quick search tells the truth about plates it doesn't know.** It
  used to return the same two reads for any plate typed. Results are
  now driven by the five sample reads themselves; an unknown plate
  gets an honest "no reads in the last 24 hours" (the search itself
  is still logged).
- **Live entries keep demo time.** New audit entries were stamped
  with the presenter's real wall clock, breaking the demo's
  Nov 26, 22:52 chronology mid-presentation. The clock now continues
  from the chain head (22:52:03 + elapsed time since page load).
- **Small truths.** A Tier 3 submission now names the operator
  actually signed in (it hardcoded Sgt. Keller), and the link-card
  description carries the framing too: "demonstration with simulated
  data".

**Verification.** Beyond the static audit (every control enumerated
and traced; every number, plate, case, and timestamp reconciled
across screens), the build was driven end-to-end in a headless
browser: 55 assertions covering all six views, the dispatch dialog's
attestation gate, both search tiers, hotlist decisions, the blocked
release under a standing fence, the refused Keller self-acceptance,
the Osei acceptance clearing F-07, the completed two-key release,
failed sign-ins, the hardware-key path, sign-out, the health
snapshot, and the Demo/Clean round-trip — 55/55 passed with zero
page errors. The full record is in the presentation kit's handoff
(`~/workspace/noctua-1.0/presentation/HANDOFF.md`).

## 2026-11-27 — draft 9: presentation build, Claude QA fixes applied

File: `console-draft-2026-11-27-5.html` (single self-contained HTML
file; open it in any browser). Draft 8 after an independent
click-through audit by a Claude seat (Opus 5.5, Medium), which walked
every flow and returned PRESENTABLE WITH FIXES: 3 blockers, 15
should-fixes, and five watch-list rulings. All of them are applied
here, plus the nits. No design or feature changes; drafts 1–8 are
untouched, and no audit rows were added or renumbered — the cited
entries (#88405, #88412) still point at the same events.

**What changed.**

- **Clean view is clean now.** The Demo/Clean toggle used to leave
  sample state behind: the "Oldest waiting" stat, per-camera reads,
  the ingest rate, the audit stats, the Tier 3 badge, and quick-search
  results all kept showing demo numbers in Clean. All are zeroed or
  neutralized in Clean and restored on return, live audit entries
  chained while in Clean stay visible there, and the Health view no
  longer reads as a live deployment — its subhead now says
  "Simulated posture of a fictional deployment" and the footer build
  string is `1.2.8-demo`.
- **Card headers tell the truth after a release.** Completing the
  answer-key release now recounts the Suppressions and Evidence Holds
  card badges ("3 active" / "2 active") instead of leaving them stale
  next to a row that says Released.
- **Refusals look like refusals.** Toasts carried a ✓ even when the
  system was refusing — a blocked release, a missing case number, a
  failed gate. Refusals and gates now carry a warning glyph; the
  Export and New-suppression toasts say plainly "not available in
  this demo", and every hit panel's Record source is prefixed
  "Sample:" so no fictional case reads as a real agency record.
- **The two-key rules hold under probing.** Signing out now refuses
  console actions until someone signs in (nothing silently acts as
  the previous operator); a detective can no longer accept the
  D-118 divergence — acceptance requires a supervisor, and the
  refusal is chained; a hardware-key tap no longer carries across
  operators when the sign-in picker changes; the same person can now
  actually attempt both keys, so the chained refusal the answer key
  promises is reachable in both orders; Escape inside a nested
  sign-in closes only the sign-in; and double-clicking Approve (or a
  disposition) can no longer duplicate entries.
- **Escalation no longer loops the message.** After escalating
  D-118, the blocked-release strings used to tell the presenter to
  "accept or escalate first" — including right after escalating.
  They now say the fence stands until D-118 is accepted by a second
  supervisor, noting that escalation keeps the fence up.
- **Search respects its own controls.** Quick search now filters by
  the camera selector, its label says "Full plate" (matching is
  exact), and a result for a hit already dispositioned no longer
  says "see Hits Queue". The Tier 3 form validates its From/To
  dates, names the missing field when it refuses, and clears after a
  successful submit.
- **The numbers reconcile (watch-list rulings).** The checkpoint
  table's on-file entry count is 88,408 — the head it names is the
  hash after #88408 — with the row marked "advances +1" and the text
  noting the counts "differ only by the checkpoint entry itself".
  Retention reads 14 days everywhere it appears (the Tier 3 default
  window now starts Nov 12, and the pending request whose window
  reaches past retention is annotated as held). Ingest is
  "≈13 reads / min (today's average)" — 512/min contradicted the
  day's 18,442 reads — and the per-camera last-hour counts are
  divided by ~10 to match. The Cameras card says "6 of 14 shown",
  and the Audit subtitle calls the listing what it is: an excerpt.

**Verification.** The draft-8 click-through harness was extended
with assertions for each fixed behavior (85 checks in total: the
original 55, two updated where a fix intentionally changed behavior
— the Key 2 picker is enabled by design now, and the harness signs
back in before the health snapshot because signed-out actions are
refused) and re-run against this build in a headless browser:
85/85 passed, zero page errors. Static greps: zero "NOCTUA",
zero "30-day", zero "512 reads". The full record is in the
presentation kit's fix-pass handoff
(`~/workspace/noctua-1.0/presentation/HANDOFF-DRAFT9.md`); the seat's
report is `~/workspace/noctua-1.0/presentation/claude-qa-report.md`.

## 2026-11-27 — draft 10: multi-agency simulation

File: `console-draft-2026-11-27-6.html` (single self-contained HTML
file; open it in any browser). Draft 9 plus a **simulation layer**
for the proposed countywide design — labeled in the UI, in a banner
on every view: "Simulation — proposed multi-agency design, not in
the 1.2.8 code". All data is synthetic; nothing here changes the
1.2.8 code, and drafts 1–9 are untouched.

**What the simulation adds.**

- **An agency dimension everywhere.** A new Agencies view carries a
  camera board of the 24 agency-assigned cameras — Cabot PD 9,
  Ward PD 8, Lonoke Co. Sheriff 6, Humnoke PD 1 — each with its
  owning agency and active / degraded / inactive status, filterable
  by city/agency, plus a county roll-up (counts and status only).
  A small number of unattributed county points exist on the map but
  are explicitly **not** counted as any agency's cameras. The Health
  view's cameras now carry their Cabot PD tag too.
- **Agency-scoped demo logins.** Alongside the existing Cabot PD
  users (whose presenter flow is unchanged), the sign-in picker now
  offers a Cabot PD patrol officer, a Ward PD detective, a Lonoke
  Co. Sheriff's deputy with a supervisor role, a Humnoke PD officer,
  and a county auditor. Signing in visibly re-scopes the console:
  the hits queue, Tier 3 pending list, tagged audit rows and search
  results show only that agency's data. The auditor's scope is
  labeled non-CJI: all agencies' non-CJI audit material, no plate
  queues, and plate searches are refused as outside scope.
- **Alerts cross lines; history does not.** A scripted Ward PD
  hot-list hit (WDR 731, CAM-W03) surfaces to a signed-in Cabot
  officer as a partner-agency alert with plate, site and time —
  but opening its history is refused, with the reason shown, and
  the refusal is chained to the audit log.
- **Cross-agency search is refused, explained, and logged.** A
  Tier 2 (quick) or Tier 3 attempt on another agency's plate is
  refused before any data moves: the UI explains the path — a case
  number, a partner-agency request to the owning agency, and that
  agency's supervisor as the second key — and the refused attempt
  appears in the audit log. The Sheriff supervisor's roll-up view
  states plainly what it still cannot do, including another
  agency's Tier 3 without that agency's key; supervisors approve
  only for their own agency.

**Verification.** Built by anchored replacements
(`presentation/fix-draft10.py`, 27 fixes, every anchor asserted)
on a pristine draft-9 copy. The click-through harness was extended
with 32 new assertions for the agency behavior — sign-in scoping
for all five new logins, the partner alert and its refused history,
both refused cross-agency searches and their audit entries, the
board counts and filter, and the auditor's non-CJI scope — and
re-run in a headless browser: **117/117 passed, zero page errors**
(the 85 draft-9 assertions pass unchanged; none was weakened,
deleted, or altered). Static greps: zero "NOCTUA", zero "30-day",
zero "512 reads". Full record:
`~/workspace/noctua-1.0/presentation/HANDOFF-DRAFT10.md`.
## 2026-11-27 — draft 11: the verified county inventory

`ui/console-draft-2026-11-27-7.html` — draft 10 with the camera
board, county roll-up and source labeling updated to the VERIFIED
Lonoke County Flock inventory (live scan, 2026-11-27; full record:
`county-spec/LONOKE-COUNTY-FLOCK-INVENTORY.md` in the project
workspace). Still a simulation on synthetic data, under the same
"Simulation — proposed multi-agency design, not in the 1.2.8 code"
banner; no behavior, login, or scoping rule changed.

- **Lonoke County Sheriff's Office: 6 → 9 board cameras.** The
  Sheriff's own Flock transparency portal publishes 9 cameras —
  evidence the Nov 24 findings did not have (they knew LCSO only
  from a FOIA order). Three synthetic cameras (CAM-S07–S09) join
  the board with the same scoping as the existing LCSO rows. The
  FOIA figure is NOT deleted: the on-screen source note carries
  both — portal 9 (whose template counts "LPR and other cameras"
  together) and the FOIA order's 6 plan points at $24,000,
  annual-vs-term unverified.
- **Unattributed group (new).** Nine representative board rows for
  the community-mapped points that fall outside the Cabot / Ward /
  Humnoke place boundaries — including the 2 untagged-vendor
  points on the US-70 corridor east of Lonoke city. The group
  header states the honest accounting: "9 of 27 mapped — 10 of 28
  on the HYAT outline; no operator tag in source data." These rows
  belong to no agency: no hits, reads or searches attach to them,
  and no agency login owns or searches them.
- **The Home Depot point is a private operator row** — the
  county's only operator-tagged mapped point — labeled private,
  never counted as a Cabot PD camera, with a note that whether it
  sits inside Cabot's 9 in-boundary mapped points is unresolved in
  the source data.
- **Source note, on screen.** Counts per the Nov 27, 2026 verified
  scan: Cabot 9 = agency portal; LCSO 9 = agency portal total with
  the FOIA qualifier above; Ward 8 / Humnoke 1 = community-mapped
  points in place boundaries; county total 27–28 mapped by
  boundary method; community-mapped is not an official inventory.
- **"Checked — no cameras found" panel.** Lonoke PD, Carlisle PD,
  England PD, Austin PD, Allport, Coy, Scott, Arkansas State
  Police (in-county), Arkansas Highway Police and neighboring
  agencies, with the caveat: "Checked Nov 27, 2026 — no evidence
  found in mapping, portal, or records sources. Unmapped is not
  proof of nonexistent."
- **Totals.** Agency rows 9 / 8 / 1 / 9 = 27 agency-assigned
  cameras, plus 9 unattributed mapped points and 1 private point
  (37 board rows).

**Verification.** Built by anchored replacements
(`presentation/fix-draft11.py`, 12 fixes, every anchor asserted)
on a pristine draft-10 copy. The click-through harness re-run:
**128/128 passed, zero page errors** — all 117 draft-10 assertions
pass, with exactly four updated where they encoded the old LCSO
count (6) or a total derived from it (board 24 → 37 rows, Sheriff
6 → 9, filter text "8 of 24" → "8 of 37", roll-up "24" → "27
agency-assigned"); each still checks the exact count, and the
changes are documented in `presentation/HANDOFF-DRAFT11.md`. Eleven
new assertions cover the LCSO 9 count, the unattributed group and
its label, the untagged-vendor pair, the private Home Depot row
outside Cabot's count, the checked-none panel, and the source
note's 27 / 28 / FOIA content. Static greps: zero "NOCTUA", zero
"30-day", zero "512 reads".
## 2026-11-28 — draft 12: mobile (patrol-car) ALPR

File: `console-draft-2026-11-28-1.html` (single self-contained HTML
file; open it in any browser). Draft 11 plus **mobile ALPR**:
patrol-car-mounted plate readers as a first-class sensor class in
the multi-agency simulation, under the same banner ("Simulation —
proposed multi-agency design, not in the 1.2.8 code"). All data is
synthetic; drafts 1–11 are untouched.

**What draft 12 adds.**

- **Mobile units on the Agencies board.** Cabot PD gains
  MOB-UNIT-12 (patrol vehicle, 4 cameras) and MOB-UNIT-07 (patrol
  vehicle, 2 cameras); Lonoke Co. Sheriff gains MOB-SUNIT-3 (patrol
  vehicle, 4 cameras). Each row is badged "Mobile", carries Active
  status and a reads count, and belongs to its agency. Counting
  stays truthful: a mobile unit is a vehicle carrying cameras, not
  a camera — the fixed agency counts (Cabot 9 / Ward 8 / Sheriff 9 /
  Humnoke 1 = 27) do not change; the board goes to 40 rows, the
  agency filters label the split ("9 fixed + 2 mobile"), and the
  county roll-up counts the 3 mobile units (10 cameras between
  them) separately from the 27 fixed cameras.
- **A mobile hot-list hit.** PLT 731, read by MOB-UNIT-12 at
  "S Pine St @ E Main St — patrol, moving", sits in the Hits Queue
  badged "Mobile read · Unit 12" with a "Sample:" record source,
  and flows through the same compare / verify / dispatch workflow
  as every fixed hit.
- **MOBILE-tagged audit trail.** The hit's pre-seeded chain entries
  (#88413 hot-list sync for MOB-UNIT-12, #88414 hit raised) carry a
  visible MOBILE tag — the chain head advances to 88,414 entries —
  and entries chained live from the mobile hit or the mobile plate
  (dispatch, searches, Tier 3 events) carry the tag too.
- **Tier 3 parity for mobile reads.** No mobile shortcut and no
  extra mobile barrier: a Tier 3 search for PLT 731 without a
  judicial instrument is refused and the refusal is chained (the
  chained no-instrument refusal now applies identically to fixed
  plates); with an instrument + case number the request pends, the
  requester cannot approve their own request (refused, chained),
  and a second supervisor's approval executes and returns the
  mobile-collected reads, each tagged mobile. Draft 11 pended
  Tier 3 requests forever — draft 12 adds the approve-&-execute
  step on the pending row; the gates themselves are unchanged.
- **System Health.** A Mobile units inventory card lists all three
  units with their agencies and Mobile label; the 14/14 enrollment
  figure is unchanged and labeled fixed-cameras-only.

**Verification.** Built by anchored replacements
(`presentation/fix-draft12.py`, 30 fixes, every anchor asserted) on
a pristine draft-11 copy. The click-through harness was extended
with 18 new draft-12 assertions and re-run headless: **146/146
passed, zero page errors**. Eleven draft-11 assertions were updated
— each a direct, documented consequence of the mobile additions
(queue 4→5 hits, board 37→40 rows, chain 88,412→88,414 entries,
and the filter/count texts derived from them), each still checking
an exact value; all are listed with reasons in
`~/workspace/noctua-1.0/presentation/HANDOFF-DRAFT12.md` before
publishing. Static greps: zero "NOCTUA", zero "30-day" / "30 days",
zero "512 reads", "88,409" exactly once (the D-118 checkpoint
figure). Full record:
`~/workspace/noctua-1.0/presentation/HANDOFF-DRAFT12.md`.

## 2026-11-29 — draft 13: the Administrator view (Corey-proof — no terminal)

File: `console-draft-2026-11-29-1.html` (single self-contained HTML
file; open it in any browser). Draft 12 plus a new **Administrator**
role and view, under its own banner ("Simulation — proposed
administrator surface, not in the 1.2.8 code"). All data is
synthetic; drafts 1–12 are untouched.

**What draft 13 adds.**

- **A system administrator persona** (P. Sandoval, City IT) who
  manages the *system*, not the data: agencies, cameras, people,
  settings, the hot list, and chain health across all agencies.
- **Separation of duties, enforced in the UI.** The administrator
  opening the Hits Queue, Search, Suppressions, or Hotlist Approvals
  is refused ("administrator role has no plate-data access") and the
  refusal is chained; a non-administrator opening the Administrator
  view is likewise refused and chained. The administrator's own
  actions (provisioning, camera disable, settings changes, syncs,
  checkpoint, backup, restore, cleanup, key rotation) chain visibly.
- **No terminal required.** Every real capability inventoried from
  the 1.2.8 scripts and API (provisioning incl. disable / new key /
  authenticator setup / unlock / audit-key pinning, camera and
  patrol-unit registration, case and partner-agency registries,
  per-agency hot-list sync and expiry sweep, all startup settings,
  signed checkpoints, witness publishing, chain verification,
  evidence bundles, backup / restore, retention cleanup, key
  rotation, alert-path test) has a visible, working control with
  plain-language labels (technical names small), consequences and
  confirm ticks before destructive actions, and effects you can
  watch: counts and statuses update, and a live activity feed on the
  Overview shows reads, syncs, and chain events as they happen.
- **Ceilings enforced on screen.** Days-to-keep above the 150-day
  Arkansas ceiling and a "happening now" window above 72 hours are
  refused and chained, exactly as the real server refuses them.
- **Honest gaps stay visible.** Hardware-key enrollment is labeled
  spec-only (not in 1.2.8); unsettled patrol-unit connection fields
  are labeled PROPOSED; the hot-list staleness rule is labeled
  POLICY DECISION STILL OWED, not invented.

**Verification.** Built by anchored replacements
(`presentation/fix-draft13.py`, 9 fixes, every anchor asserted) on
a pristine draft-12 copy. The click-through harness was extended
with 37 new draft-13 assertions and re-run headless: **183/183
passed, zero page errors** (all 146 draft-12 assertions included).
Static greps: zero "NOCTUA", zero "30-day" / "30 days", "88,409"
exactly once. Full record, including the capability → UI-control
coverage checklist:
`~/workspace/noctua-1.0/presentation/HANDOFF-DRAFT13.md`.

## 2026-11-28 — device draft 1: Device Manager & mobile install

File: `installer-draft-2026-11-28-1.html` (single self-contained HTML
file; the first device/installer draft published in this folder — the
Nov 27 Install & Configure wizard draft stayed local).

**What it is.** The admin companion to the operator console, built at
Corey's direction the day mobile ALPR landed: "we need to see it
work." Three views in the console's dark visual language, under a
SIMULATION — SYNTHETIC DATA ONLY banner:

- **Devices.** One inventory for fixed cameras AND patrol-car units.
  Cabot's 9 fixed cameras are listed individually (CAM-06 shown
  silent, as /health would flag it); partner counts stay truthful
  (Ward 8 / Sheriff 9 / Humnoke 1 fixed = 27). The three mobile units
  from console draft 12 — MOB-UNIT-12 (Cabot, 4 cameras), MOB-UNIT-07
  (Cabot, 2), MOB-SUNIT-3 (Sheriff, 4) — appear as cards carrying the
  state an operator actually watches: network path (LTE + WireGuard),
  hot-list copy state and age (MOB-UNIT-07's stale sync is shown, not
  hidden), edge buffer state under the drains-or-deletes doctrine,
  and last read. A mobile unit is one sensor row carrying its
  cameras, never extra camera rows.
- **Add a mobile unit.** The plug-in wizard, grounded field-by-field
  in `installer-ui/INSTALL-UI-SPEC.md` and NETWORK.md §10: unit id
  (duplicate ids refused), agency tag behind its one-way-door
  confirmation (set at provisioning, immutable; retag = new id),
  camera count with each in-car camera's edge name required to equal
  its registered id character-for-character (a mismatch is flagged
  "reads refused" and blocks progress), LTE + WireGuard as the only
  backhaul a moving vehicle can have, a per-unit keypair step, and
  the spec's verification ladder adapted to mobile (D1 tunnel/D2
  registry+agency/D3 hot-list sync/D4 test read with the actual skew
  shown, 0.8 s of the ≤ 5 s rule/D5 first real read as a truthful
  PENDING). Finish stays disabled until D1–D4 pass; a finished unit
  joins the inventory as "registered, awaiting first read" and the
  Done step shows the real `cameras.json` fragment — the only thing
  the engine itself would hold — beside the record-only fields,
  labeled as such.
- **Watch it work.** A step-through replay (Play or Next-step) of the
  PLT 731 hit the console records, across a live data-path diagram
  (car → LTE → WireGuard → POST /reads → Janus → audit chain): the
  unit boots, the tunnel handshakes, the hot list syncs (audit
  #88413 appears, MOBILE-tagged, a91f…77c0 → b7c1…3e9a), patrol reads
  flow, the tunnel drops in a dead zone, a read buffers encrypted,
  the buffer drains marked backfilled, PLT 731 is read and matched
  **in the car** (the in-car alert screen shows plate, source, 95.8%
  confidence, and the list's version/sync time — nothing else), the
  hit crosses via POST /reads into the Hits Queue badged "Mobile
  read · Unit 12", and audit #88414 chains (→ d3f8…6b21; chain head
  88,414 — the console's own numbers, unchanged). One honesty note:
  the replay runs the buffer/drain beat before the hit beat for
  teaching order, and says so on the step — the hit's true timestamp
  (22:52:47) fell between the sync and the dead zone.

**Verification.** Built directly (single file, no fix-script needed —
there was no prior device draft to patch). A new CDP click-through
harness in the presentation pattern
(`installer-ui/audit/device-demo-test.mjs`, runner
`installer-ui/run-verify-device-demo.sh`) drives all three views:
**50/50 assertions passed, zero page errors** — inventory counts and
per-unit states, every wizard refusal path (duplicate id,
unconfirmed agency, missing NDAA attestation, edge-name mismatch,
missing keypair failing D1) before the happy path, and the
simulation end to end (tunnel states, buffer hold/drain, in-car
alert contents, both audit entries, chain head 88,414, reset).
Static greps: zero external references, zero "30-day"/"30 days".

**Known limits.** Like every draft here, this is a design prototype
on synthetic data, not connected to a live system: the "live" states
are scripted, the verification checks simulate the real surfaces the
spec names (bridge /health, POST /reads, registry, skew), and the
engine gaps INSTALL-UI-SPEC.md documents still apply — the engine
knows a camera's id and agency; everything else is record-only until
a future tranche gives it a metadata schema. The Nov 27 fixed-camera
wizard remains a separate local draft; this file extends, and does
not replace, it.

## Device draft 2 — mobile connection settings + settings-first replay (2026-11-28)

The Device Manager & Install demo gains the launch-gate surface Corey
asked for on the Nov 28 evening voice call: "we need to see the
settings menu for exactly how we're going to plug into these mobile
cameras. Like what addresses are we going to need and how do we put
them in? And then we need to be able to simulate that and show it
working." Built by anchored fix scripts on the device-draft-1 source
(`installer-ui/fix-device-draft2.py`, `fix-device-draft2b.py`) — the
published draft-1 file was not edited.

**What changed.** The "Watch it work" replay now opens with a
**connection settings beat**: a human settings form (plain labels,
pickers, defaults — no config-file editing anywhere in the operating
flow) covering, at field level, how the in-car computer addresses its
cameras (addressing mode, in-car network, RTSP pull, RTSP 554 /
ONVIF 80 ports — NETWORK.md §4/§5), the car's road back to the city
store (WireGuard hub endpoint, key provisioning reconciled with the
plug-in wizard, persistent tunnel, in-tunnel ingest address, the
read-only POST /reads door, NTP-to-server, optional station-LAN sync,
data-plan sizing), hot-list sync (ACIC MOU file via the city server,
sync whenever connected, staleness behaviour), and retention /
store-and-forward (14-day Cabot retention — distinct from the
vendor's 30 days and the 150-day Arkansas ceiling — drains-or-deletes
buffer, 14-day edge cap, backfilled marking). Saving the form drives
the replay: settings saved → unit boots → tunnel up → hot-list sync
(audit #88413) → patrol reads → tunnel drop → buffer → drain
(backfilled) → PLT 731 read → in-car alert → POST /reads → audit
#88414, chain head 88,414 — the draft-12 numbers, unchanged.

**Honesty labels.** The settings form is badged **SIMULATION —
PROPOSED SETTINGS SURFACE**: the connection design is settled
(NETWORK.md §10) but no shipping screen collects these fields yet.
Fields the spec is silent on (in-car addressing scheme and subnet,
the WireGuard endpoint's street address/port, the in-tunnel ingest
address, hot-list staleness policy) carry visible **SPEC GAP —
PROPOSED DEFAULT** markers; nothing invented is presented as settled.
The data path is labeled **Variant A — CURRENT BUILT DESIGN**
throughout, with a plain data-path strip (what travels over
LTE + WireGuard vs what stays in the car) and a FIXED-pole contrast so
the two sensor classes' paths cannot be confused. The wizard's Done
step now labels the form the **OPERATING SURFACE** and the
cameras.json fragment **RECORD VIEW — READ-ONLY, NOT AN EDITOR**.

**Verification.** The field list was then reconciled against the launch-walkthrough
settings inventory (§5, fields M1–M48): the spec-silent connection
fields it names — ingest host/port for the car (M7), bridge credential
provisioning (M8), GPS location source (M10), server public key
(M15), tunnel addressing/AllowedIPs (M16), keepalive/MTU (M17), key
enrollment procedure (M18), carrier/SIM/APN (M22), hot-list pull
endpoint (M32), buffer size cap (M41), buffer encryption key (M42),
drain throttle (M43), heartbeat interval value (M46) — all appear,
every one carrying the SPEC GAP marker; key revocation (M19) and the
router management plane (M21) are shown as spec'd rule / decision
owed, and the hot-list staleness rule (M35) is shown as **POLICY
DECISION OWED**, not an invented settable value. The device-demo
harness was extended from 50 to **72 assertions** (settings beat,
sensor-class/Variant A labeling including "no Variant B anywhere",
inventory gap-labeling checks); exactly one prior assertion changed
(replay length 11 → 12 steps, because the settings beat is a real
new step). **72/72 PASS, zero page errors**
(`installer-ui/audit/device-demo-results.txt`). Static greps: zero
external references, zero "30-day"/"30 days", zero "Variant B",
Variant A ×6, SPEC GAP ×18.

**Draft -3 addendum (same evening).** A labeling touch only, after
Corey's parallel-build notice (~21:28 CT): the settings banner now
states on its face that the real mobile settings surface is being
built as the **SURNIA Mobile** app's settings screen (separate
project, build in flight) and that this form is the Variant A design
sketch. No field content changed. Published as
`ui/installer-draft-2026-11-28-3.html` per the never-edit-in-place
convention; harness 72/72 (one assertion added for the banner note).

## 2026-11-29 — draft 14: QA-COUNCIL-3 fixes (separation of duties enforced)

File: `console-draft-2026-11-29-2.html` (single self-contained HTML
file; open it in any browser). Draft 13 plus the fixes from the
QA-COUNCIL-3 adversarial review. Drafts 1–13 are untouched.

**What draft 14 fixes.**

- **Audit Log no longer leaks plates to the administrator.** For the
  admin scope, audit subjects render as keyed plate references
  (`pref:…`) — the way the real chain stores them — with a visible
  note in the admin's audit view. Entries chained during an admin
  session are covered (render-time redaction); other scopes see the
  log as before.
- **Plate-data workers check the role, not just sign-in.** The
  hot-list approval, hit disposition, Tier 3 request/approval,
  dispatch, partner-history, and two-key release functions refuse
  the administrator in the build's refuse-and-chain style: refusal
  banner/toast plus a chained Access REFUSED, no action taken.
- **Administrator functions check the session.** Every admin entry
  and action requires the administrator role; anyone else (including
  a signed-out visitor) is refused and chained under their *actual*
  name — actions are no longer recorded under the administrator's
  name regardless of who acted.
- **Quick search is no longer an existence oracle.** For the admin
  scope it refuses before any lookup, with one uniform message
  whether or not the plate exists, chained.
- **Persona switches re-authorize the screen.** Signing in re-runs
  the current view through the view guard, so the Administrator
  view never stays on screen for a non-admin session. Signed-out
  visitors are likewise gated out of plate-data views, chained.
- **Settings that were decorative now work.** Bind address, port,
  and the checkpoint agency name are read on apply, shown on the
  Overview server card and the settings summary, and written into
  the chained entry — joined by new controls for the case-list
  freshness limit and backup retention days.
- **Cleanup and key-rotation refusals are chained**, like restore's
  already were. The patrol-unit form now stores and displays the
  vehicle and the proposed connection-field values it collects,
  and the chain entry records what was actually entered.
- **Honest hot-list labeling.** The per-agency button is a
  *simulated manual load*: in the real system the ACIC file arrives
  by email 4 times a day and is loaded by hand — automatic import
  is not shipped, and the screen now says so.
- **Honesty fixes.** The People & Access table no longer shows
  hardware keys as enrolled (they read "not enrolled (spec-only)"),
  and the admin banner states that an independent penetration
  test is still owed before any pilot.

**Verification.** Built by anchored replacements
(`presentation/fix-draft14.py`, every anchor asserted) on a
pristine draft-13 copy. Click-through harness: **207/207 passed,
zero page errors** — all 183 draft-13 assertions plus 24 new
draft-14 assertions reproducing each defect above. Full record:
`~/workspace/noctua-1.0/presentation/HANDOFF-DRAFT14.md` and the
QA-COUNCIL-3 commons `99-synthesis/FIX-REPORT.md`.

**Named residue (not built, on the record).** The § 1805 six-month
report, the Tier 3 emergency path, and suppression creation remain
unbuilt surfaces; they are named, not claimed, in the draft-14
coverage checklist.

## Draft 15 — 2026-11-29 (QA-COUNCIL-3 external-council adjudication)

The external AI council (seats in Corey's Gaius Chrome) reviewed draft
14 and returned NOT CONVERGED. Internal QA reproduced every finding
against the local build in the council's own drive order
(`presentation/audit/repro-council3.mjs`) and fixed the real defects
here. Drafts 1–14 are untouched.

- **Five admin panels could never render (blocker).** The first card
  in the Cameras panel was never closed (38 open / 37 close divs), so
  People & access, Cases & partners, Hot list, Settings, and Backups
  were nested inside the hidden Cameras panel. Their controls ran but
  nothing could be seen — the root cause of both the "blank Settings
  panel" blocker and the "nothing visibly takes effect" usability
  failure. The missing close is added; the harness now asserts
  rendered height for every panel, not just the active class.
- **Sign-out left plate data on screen (blocker).** Signing out with
  the Audit Log open kept full plates visible, and the Administrator
  view stayed open signed-out. Sign-out now moves the console to
  System Health, audit-log subjects are masked while signed out (with
  a plain note saying so), and the Audit Log is a gated view for
  signed-out visitors, refusal chained like the other plate views.
- **The audit-key lock is now a two-person demo a presenter can
  finish.** Plain-language label ("Lock the audit key to this server
  (takes two people)"), an on-screen second-person confirm step, and
  a same-person attempt that is refused and chained — the real rule,
  drivable by one presenter.
- **Refuted on the local build, for the record:** the CAM-02 disable
  toggle and the hot-list manual-load timestamp both work (state,
  button, timestamp, chain entry) — their invisibility in the council
  pass was the panel defect above; and the sign-in roster does list
  P. Sandoval (the seat's text fetch could not render the JS-built
  roster). Live bytes during the council run were md5-identical to
  the local draft-14 build, so these were code defects, not stale
  serving — the one serving wart is that the repo's custom-domain
  redirect still lands on http (Enforce HTTPS off).

**Verification.** Built by anchored replacements
(`presentation/fix-draft15.py`, 10 fixes, every anchor asserted) on a
pristine draft-14 copy. Click-through harness: **229/229 passed, zero
page errors** — all 207 draft-14 assertions plus 22 new draft-15
assertions, including rendered-height checks for all seven admin
panels and the council's exact sign-out / revisit sequences (the
standalone council-order reproduction harness passes 20/20).
Full record: `~/workspace/noctua-1.0/presentation/HANDOFF-DRAFT15.md`
and the QA-COUNCIL-3 commons `99-synthesis/ADJUDICATION.md`.

**Still owed:** the council re-run for the four access-blocked seats
(Gemini, Merlin, DeepSeek, Claude seat 1) plus the People / Cases /
Backups coverage pass, once the URL is stable.

## Draft 16 — 2026-11-29 (QA-COUNCIL-3 round-3 adjudication)

The external council re-ran against draft 15 from the
thestoicopposition.com mirror (Claude via Duet was the only seat that
could operate the live demo) and returned NOT CONVERGED: the four
draft-14 blockers all pass, but two new blockers, eleven should-fix
and eighteen watch items. Internal QA reproduced 26 of 27 probes
against the local draft-15 build before fixing (the 27th was a probe
error; the defect was real and is fixed). Drafts 1–15 are untouched.

- **Health lied about key ceremonies (blocker B1).** The anchor fence
  fences the data surface and the releases in the real Janus design;
  key ceremonies are recovery actions and stay available — but Health
  claimed "Fenced · No ceremony open" while ceremonies ran, and never
  updated the last-rotation date. Health now tracks ceremony state
  live: an open ceremony is named with its starter, completion is
  recorded, and rotation moves the recorded date.
- **Any listen address was accepted (blocker B2).** Settings took
  0.0.0.0 silently. The demo now accepts only the loopback or the
  office network (10.10.1.x — the reference network in docs/NETWORK.md
  and the code default in janus.py); anything else is refused and
  chained, as is an empty court-paper set (S7) and a 0-day retention
  (W1).
- **A recorded audit head could change (S2).** Two mechanisms rewrote
  history: the newest-head refresh touched spans inside recorded
  rows, and the admin redaction pass restored a stale cell snapshot
  taken before the checkpoint stamp. Both are fixed; a row's recorded
  head is immutable, verified by harness.
- **One camera inventory (S3).** The Administrator camera list now
  mirrors the county board exactly (27 fixed + 3 mobile, same IDs,
  locations and states), and Overview/Health count the same 27 fixed
  cameras (was "9 of 9" in admin, "14" elsewhere).
- **Settings take effect everywhere (S4, S5).** Applied retention
  updates Health and the live feed; the restore box names the backup
  actually taken, and restores it by that name.
- **Case and partner guards (S6, W8, W9, W10, W11).** Duplicate case
  numbers and cross-agency prefixes are refused and chained; a case
  with a live hit in the queue cannot be closed; the case list covers
  every case the queue names (the Sheriff's felony-warrant case now
  carries its own LCSO prefix); a suspended partner's hot list cannot
  be loaded.
- **Small truths (S1, S8, S9, S10, W2–W7, W12–W17).** A completed
  ceremony closes and cannot be re-confirmed; the expired-entry sweep
  is idempotent; literal \u escape text no longer renders; the
  administrator has a People row and an Administrator role exists;
  Verify-chain writes a chain entry and stamps Health; disabled
  cameras stop claiming a live link; unlock/key actions visibly stamp
  the person row; confirmation checkboxes clear after use; audit
  timestamps never go backwards; five failed sign-ins lock the
  account until an administrator unlocks it; a stale refusal banner
  clears on a clean entry; the second-person confirm is labeled as a
  simulated in-person confirm; sign-out is disabled while signed out
  and refusals name the switch-user path in.

**Verification:** 273/273 headless assertions, zero page errors (229
prior — four amended where the assertion itself encoded a defect:
the C1 bind address, the Ward camera count, the people count, the
"14 fixed cameras" text — plus 44 new draft-16 assertions);
council-order repro 20/20; the draft-15 defect probes reproduce 0/27
against this build. Full record:
`presentation/HANDOFF-DRAFT16.md` and the QA-COUNCIL-3 commons
`99-synthesis/ADJUDICATION-DRAFT16.md`.

**Still owed:** an external council confirmation pass on draft 16
(Claude via Duet at minimum; Gemini/DeepSeek remain seat-limited),
and Enforce HTTPS on this repo's Pages settings (not reachable via
the push-files route).
