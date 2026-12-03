<!-- VESPER · the evening watch -->
# DRAFT release notes — v0.1-soft-launch (NOT yet published)

Status: prepared Dec 2, 2026. The GitHub release itself could not be
created from this environment: the GitHub connector exposes only
read-only release tools (list/get), and the local `gh` CLI is not
signed in. Creating the release needs one human step (sign in to
`gh` once, or create the release in the GitHub web UI), after which
these notes and the two assets below publish as-is.

Tag: `v0.1-soft-launch` · Title: "SURNIA — soft launch, December 2, 2026"

Assets (both verified Dec 2, 2026 to contain NO plate or hot-list
data — every entry of each APK was searched for the test plates and
for hot-list files before clearing it):

- `surnia-mobile-storagemode.apk` — 45,096,071 B —
  sha256 bcf7f73f12918117763d9d255a1ece7328f356c8cc601d1aac41c0b17c3fa4eb
- `surnia-kincade-tester.apk` — 45,067,177 B —
  sha256 02e7f1da97a1b89217595bd73988f351d6721d5ce21773e28e51c5bf59e3c988

Held out, deliberately:
- The Android OCR Tester APK — its dex contains the string of one of
  Corey's own test plates (a baked-in string constant), so it fails
  the no-list rule. The OCR Tester is available as the web build.
- The Janus tablet APK — a file exists in dist/, but its build
  record in janus-packaging/HANDOFF.md was never completed (all
  verification boxes unchecked), so it is not a verified build yet.

---

## SURNIA — soft launch, December 2, 2026

SURNIA is a city-owned, open-source license-plate reader design:
the city runs the system, a citizens commission watches it, and the
code is public so anyone can check what it does. Today it stopped
being a design on paper.

**Field results, December 2, 2026:** the Android patrol build,
running on a Galaxy A16 in a real car, produced hits in the field —
alert pairs 0.76 s and 0.28 s apart, zero false hits. The same day,
the web build was tested on an iPhone and hit immediately.

### In this release

- **SURNIA Mobile** (Android) — the patrol app: loads a hot list,
  scans with the phone camera, alerts on the Decider rule (2 exact
  reads of a listed plate within 5 s). Starts with PATROL off, every
  time.
- **SURNIA Kincade Demo** (Android) — the mayor's demo build: the
  same pipeline with a single demo target you set on the device.

**The apps ship with no hot list.** Nothing about anyone's plates
is inside them. Every operator loads their own list, on the device,
at run time.

**Two storage modes, chosen per device:** Hotlist-only keeps hits
and discards every other read on the spot. Store-all keeps every
candidate read — encrypted text records plus a low-quality crop of
the plate only — under a 14-day retention and a storage cap, for
later query under the tiered authorization rules in the spec.

**Engines, measured:** the Android apps read plates with ML Kit,
which produced every exact read in the Dec 1–2 field tests. The web
builds use PP-OCR in the browser — 11 of 43 plates read exactly on
our Arkansas test set — and are the weaker, demo/backup lane. Web
versions of all three apps (Mobile, Kincade Demo, OCR Tester) run
on any phone, iPhone included:
https://surnia-field-kit.pages.dev/mobile/ ·
https://surnia-field-kit.pages.dev/kincade/ ·
https://surnia-field-kit.pages.dev/ocr-tester/
Background and the public tester page:
https://thestoicopposition.com/surnia.html

The demo and production builds are **offline by design** — no
internet permission, no upload path. What the camera sees stays in
the car.

License: AGPLv3. The code is free to use, study, and share; the
SURNIA name and marks are not licensed — forks must rename.
