<!-- VESPER · the evening watch -->
# SURNIA on iOS — the state of it (Dec 2, 2026)

## Today: the iOS version is the web version, and it works

There is no SURNIA app in the App Store. The iOS version of SURNIA
today is the same three web builds Android users get in a browser:

- SURNIA Mobile (web) — https://surnia-field-kit.pages.dev/mobile/
- SURNIA Kincade Demo (web) — https://surnia-field-kit.pages.dev/kincade/
- SURNIA OCR Tester (web) — https://surnia-field-kit.pages.dev/ocr-tester/

This is not a placeholder claim. On Dec 2, 2026, Corey ran the web
build on his own iPhone and it produced a hit immediately — the same
day the Android patrol build hit in the field. The web lane is the
proven iOS lane.

**Install it like an app:** open any of the three links in Safari,
tap Share → **Add to Home Screen**. As of Dec 2, 2026 the pages ship
a web app manifest, an apple-touch icon, and the Apple web-app meta
tags, so the home-screen copy launches full-screen with the SURNIA
owl icon and name — no browser chrome, like a native app.

## What the iOS/web version is, honestly

- **Engine:** PP-OCR (a real neural OCR) running in the page via
  ONNX Runtime Web. On the 43-photo Arkansas plate test set it read
  11 of 43 plates exactly from a single still; the Android app's
  ML Kit is stronger and remains the reference engine. The hit rule
  (the Decider) is identical in both lanes.
- **Limits that come with the browser:** the camera is whatever
  Safari grants — no CameraX resolution selector, no programmatic
  2× zoom; the page cannot scan while backgrounded or locked;
  `navigator.vibrate` doesn't exist on iOS Safari, so hit feedback
  is visual; browser storage is evictable, so exports matter.
- **Data:** reads in the web Mobile build are stored unencrypted in
  browser local storage (the Android app encrypts at rest under a
  device key). The web lane is the demo/backup lane; production
  stays the offline Android app.

## What a native iOS app would take (not started)

1. **An Apple Developer license** — Corey's to buy, his stated plan.
   No TestFlight or App Store step exists until that license does.
   Nothing has been purchased.
2. **A third OCR engine port.** ML Kit is Android-only and PP-OCR
   is the web lane; a native iOS SURNIA would read plates with
   Apple's Vision framework. That is a different engine from both
   existing lanes, and it would need its own plate validation on
   the Arkansas test set before any claim is made about it — the
   same measuring the other two engines got.
3. The patrol shell itself (list load, the Decider, storage modes)
   ports directly — that logic is platform-independent and already
   specified. The engine is the work, not the app around it.

Until those two things exist, "SURNIA for iPhone" means the web
builds above — which is a true sentence, because they run there
today.
