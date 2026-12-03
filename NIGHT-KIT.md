<!-- VESPER · the evening watch -->
# SURNIA Night Kit — cheap infrared for patrol vehicles (concept + test plan)

Corey's idea, Nov 30, 2026: sell a persistent infrared transmitter
mounted on the front of the patrol vehicle, so the phone gets
Flock-style IR plate illumination at commodity prices. This note
captures the engineering shape and the one measurement that decides
whether it works. **Status: concept. Nothing bought, nothing built.**

## Why it can work

- License plates are **retroreflective**: they return light back
  toward its source. An illuminator mounted near the camera's line
  of sight makes the plate bloom bright while the rest of the scene
  stays dark — exactly the Flock night look.
- 850 nm IR illuminators are a commodity security-camera part:
  ~$15–40, 12 V, weatherproof, sized from a fist to a light bar.
  A patrol-vehicle kit (illuminator + mount + fused 12 V tap +
  switch) plausibly lands under ~$75 in parts.
- 850 nm is the right wavelength: cheap, strong, and the faint red
  glow at the diodes is a non-issue on a marked patrol vehicle.
  (940 nm "no-glow" costs more and phone sensors hear it worse.)
- Patrol geometry helps us: the phone is inside the windshield, the
  illuminator on the push bumper/grille — a few feet of separation
  at 20–40 ft is a small observation angle, well inside what plate
  sheeting returns efficiently.

## The one unknown that decides it

Phone main cameras carry an **IR-cut filter**. How much 850 nm
reaches the A16's main sensor is unmeasured, and it varies by phone.
If the filter is strong, the illuminator still helps some (leakage
plus the car's own headlights) but will not produce the Flock look.
Everything below is ordered to answer this question for $0 first.

Also honest: at night the patrol car's **headlights already light
plates retroreflectively** in visible light, which is the common
case. The kit's added value is lights-off or low-light patrol and
extra plate contrast — a booster to test, not a gap to assume.

## Test protocol (in order)

1. **$0 sensor check (tonight, 2 minutes).** Dark room, A16 camera
   app open on the main lens, point a TV remote at the lens and hold
   a button: a visible purple-white blink = the sensor hears near-IR
   at least somewhat. Repeat with the front camera for comparison.
   This is a floor test only — a remote is milliwatts; step 2 is
   the real measurement.
2. **~$20 illuminator test.** One commodity 850 nm IR flood
   (security-camera type, 12 V with a bench supply or vehicle
   power). Dark street/driveway, Corey's own car at 20 ft and
   40 ft: (a) headlights only, (b) headlights + IR, (c) IR only.
   Run the field-kit tester / voting tester on each and record
   reads + confidence + the voting outcome. Legibility gain in
   (b) vs (a) is the product question; (c) tells us the lights-off
   story.
3. **Decision gate.** If (b) clearly beats (a): the Night Kit is a
   real accessory SKU; spec the mount/wiring and add "night mode"
   exposure notes to the Mobile build (lock exposure/focus for the
   bright-plate case). If the sensor is deaf: fallbacks below.

## Fallbacks if the phone sensor won't hear 850 nm

- **Kit v2 — dedicated night sensor:** a no-IR-cut USB (UVC) board
  camera with its own 850 nm ring (~$40–70) as the kit's camera,
  phone stays the brain. More hardware than the pitch prefers, but
  still ~1/40th of one Flock camera-year.
- **Visible-light boost:** the vehicle's own scene lighting. Works,
  but white light has driver-glare and policy optics IR avoids.
- **Do nothing:** headlights + 1080p + 2× crop may carry the night
  patrol case on their own; step 2 measures that too, for free.

## Limits to state wherever this is described

- Persistent illumination, not a synced strobe: Flock freezes
  100 mph motion with a flash and a fast shutter; we will not.
  The kit targets parked and slow traffic — the patrol use case.
- Eye safety: commodity 850 nm floods are safe at vehicle
  distances; do not stare into the array at arm's length.
- Nothing here changes the data story: illumination is a light,
  not a sensor network. Reads stay on the phone, as always.
