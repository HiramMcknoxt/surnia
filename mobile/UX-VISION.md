<!-- VESPER · the evening watch -->
# SURNIA Mobile — UX Vision (Corey, voice call, Nov 30, 2026)

Corey's direction, in his terms, from the drive-home call after the Round 7
field test. This is the design target for the patrol UX; Round 8 (voting +
landscape fix) is the first step, not the whole of it.

## Two postures, one app
- **Landscape = patrol mode.** Phone sits in a MagSafe mount (easy on/off,
  one hand). Small live video feed (about a quarter of the screen, top-left
  area) — never full-screen; the reads list and counts stay visible.
- **Portrait = review mode.** On a hit, the passenger (or the officer, once
  stopped) grabs the phone off the mount, flips it to portrait — how people
  naturally hold a phone — and scrolls the hit: what the system was looking
  for next to what it actually read, with a zoomed-in crop of the plate so
  they can verify it with their own eyes, in the car.

## Patrol screen contents
- Live feed (small), counts at a glance: reads, scans, non-hits.
- Hit alert, unmissable but not chaotic: big red letters — "1 HIT" (then
  "2 HIT" as more land) — pulsing about once a second, plus an announcement.
  Red letters, not a full red screen.
- The zoomed plate crop on the hit, beside the hotlist entry it matched —
  the same "here's what they're looking for / here's what hit" compare the
  desktop console does.

## Look and feel
- Match the existing desktop consoles' style — professional, sturdy,
  familiar. The users are officers: it must read as a serious tool, warm
  and pretty enough to feel good, never fussy. Corey explicitly rejected
  neo-brutalism for this surface.

## Console (desktop) posture
- Keep the console as it is: calm, shows scanning activity.
- On a hit, the same big-red pulsing "1 HIT" treatment + announcement.
- A hit can be pushed to the car's computer screen — bigger surface, easier
  read. (Mechanism is the open design question below, not a solved piece.)

## Two-device system — DECIDED (Corey, Nov 30, 2026, ~22:15 CT)
- Phone = the scanner (mounted up front, camera always on the road; the
  phone's own screen carries its live feed for the camera itself).
- Tablet = Janus console in a browser (mounted, bigger, easier to read;
  the officer never unhooks the camera to use it). NOT dispatch software —
  the same patrol tool on two screens.
- The link is local only — the phone keeps NO INTERNET permission. On a
  HIT, the phone alerts the tablet: the tablet dings, refreshes, and shows
  the hit (big red pulsing count + zoomed plate) for verification.
- **BOTH transports are options, per Corey's options principle (below):**
  Bluetooth AND local Wi-Fi (the phone's own hotspot, tablet joins it).
  Test both; Corey expects Bluetooth to win for the hit-push, but Wi-Fi
  stays a real, supported option — not a stub.
- What crosses the link: the hotlist goes tablet → phone (provisioning);
  hit alerts go phone → tablet. (Exact payload = spec work.)
- **Runs-on-anything rule (Corey, verbatim intent):** it must work on
  Android, on iPhone/iPad (including an old Lightning iPad), and on a $50
  Walmart Onn tablet. Design for vendor weirdness — Samsung, Motorola,
  and Google each do their own strange things; the system absorbs that,
  the user never fights it. Platform-agnostic is the point of the product.

## Corey's options principle (stated Nov 30, 2026 — applies to ALL builds)
"Aut viam inveniam aut faciam" as a design rule: when there are two viable
ways, make BOTH possible — within reason, not to the point of burden or
two versions of the same thing — and let testing decide which one wins.
Never silently narrow to one route when both are cheap to keep open.

## Open questions (not decided)
- Phone↔console pairing UX and the exact hit-alert payload (plate crop
  crosses? counts?).
- Whether the tablet half is the existing Janus console as-is or a
  patrol-specific big view.
- Announcement form on hit (tone? voice? both?) — keep it calm.
