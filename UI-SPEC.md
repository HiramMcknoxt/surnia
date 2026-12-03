# SURNIA / Janus — Web Interface Spec

> Commissioned by Corey, Nov 24, 2026: "at work I can log into a claims
> system... I want this thing to feel legit." Build AFTER 1.2.3 converges
> and the Claude audit lands. One page, binding on scope.

## Principles

- **Served by janus.py itself.** Stdlib only, no frameworks, no new
  dependencies — the UI is pages the same auditable program serves.
  The whole system stays ~2 MB and human-readable.
- **Same auth, same roles.** The UI logs into the accounts and roles the
  engine already has (officer / supervisor / auditor / admin). No second
  user database, no UI-only permissions. If the API forbids it, the UI
  cannot do it.
- **The UI never gets its own write path.** Every action goes through the
  existing endpoints, so every action is chained and attributed exactly
  as an API call would be.
- **Demo mode is a mode, not a fork.** A seeded demo dataset behind a
  config flag, visibly badged DEMO on every screen, for council demos.

## Screens

1. **Login** — username/password, role shown after sign-in, session
   timeout. Failed logins throttled and chained like everything else.
2. **Dashboard** — the /health numbers made visible: chain status
   (green/red), cameras reporting, reads today, hits today, suppressed
   count, migration_status, chain_scrub_flags. Read-only.
3. **Plate lookup** — enter a plate, see the read/hit — or see it
   SUPPRESSED with the live protection order that suppressed it.
   The most important screen in the system.
4. **Protection orders** — list (one row per order, per R1), place an
   order, release an order with the two-key flow rendered as an explicit
   second-user confirmation screen.
5. **Audit log viewer** — browse chained entries (attributed, per R13),
   with a Verify button that runs sentinel verification live and shows
   the result.
6. **Reports** — retention status, registry breaches, evidence bundle
   lifecycle; the exports the Citizens Commission receives, generated
   from the same functions retention.py uses (no reimplementation, per
   the R8 spirit).

## Out of scope

- No public/citizen-facing portal in this build.
- No camera live-view (SURNIA is an audit/access layer, not a viewer).
- No user self-registration; accounts are provisioned as today.

## Acceptance

- Every UI action produces the same chain entries as the equivalent API
  call (diff-tested).
- UI works with the demo dataset and against a real 1.2.3 install.
- A non-technical user can log in, place and release a protection order,
  and run a chain verification without instructions — that's the
  "feels legit" bar, tested with a human, not asserted.

<!-- VESPER · the evening watch -->

---

## Addendum — Corey, Nov 24, 2026 (design phase, after code phase)

1. **Second demo agency: Ward, Arkansas.** Add Ward PD as a partner agency in DEMO mode alongside Cabot, so the demo can show (a) inter-agency sharing under the Compact — a Cabot search reaching Ward data and vice versa, each with case-number validation and full chaining on both sides — and (b) RECIPROCAL AUDITING: each agency's auditor can verify the other's chain and run the Compact audit lottery against the partner, including the audit-lapse auto-suspension behaving visibly. Demo users for Ward mirror Cabot's roles. (Corey first said Austin, then corrected himself Nov 24: he was thinking of Ward. Vesper checked the DeFlock/OSM mapping Nov 24: Austin has NO mapped cameras and is not a tracked city; Ward is well documented — 8 mapped points within Ward's place boundary on the howyouaretracked/OSM layer, and the Atlas of Surveillance records Ward PD operating 7 Flock Safety ALPRs as of September 2025, sourced from EFF public records. Demo camera count for Ward: use 7–8; the mapped-vs-operated gap is the same class as Cabot's and should be presented as such if it ever comes up publicly.)
2. **Agency seals in the UI.** Source the official department patch/badge images for Cabot PD and Ward PD. When a user is logged in, their agency's seal shows in the top-right corner (and on the login screen's agency picker, if any). If Ward PD has no publicly available official patch image, flag it at design time rather than inventing one — a generic labeled placeholder until the department supplies art.

---

## Addendum — mobile (patrol-car) sensors (Nov 28, 2026)

Scope of record: `mobile-alpr/MOBILE-ALPR-SCOPE.md`. The console
treats a patrol car as a first-class sensor, not a special case:

1. **Inventory.** Mobile units appear wherever cameras are listed
   (dashboard counts, camera board), badged MOBILE with their unit id
   and camera count ("UNIT-12 · 4 cameras · Mobile"), distinct from
   fixed rows at a glance. Counts stay truthful: a unit is one sensor
   row carrying N cameras, never N silent rows.
2. **Hits.** A hit raised by a mobile unit shows "Mobile read ·
   Unit 12" and the patrol location on its face, and flows through
   the same review/confirm workflow as a fixed hit — no separate
   queue, no separate rules.
3. **Audit log.** Entries concerning mobile reads, hits, alerts, and
   dispositions carry a visible MOBILE tag. A reader of the chain can
   follow a mobile hit from in-car alert to disposition without
   leaving the log.
4. **Search parity.** Plate lookup and Tier 3 results show the sensor
   class of every read returned. The Tier 3 gate does not ask how a
   read was collected: a historical search reaching mobile-collected
   reads requires the same judicial authorization, case number, and
   second approver as any other — the UI offers no mobile shortcut
   and imposes no mobile surcharge.
5. **In-car alert screen** (the officer's surface, distinct from this
   console): plate, hot-list source, match confidence, and the hot
   list's version/last-sync time — nothing else. It is an alerting
   surface, not a search terminal: no historical search originates
   from the car.

<!-- VESPER · the evening watch -->
