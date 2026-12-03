# QA-COUNCIL-1 — SURNIA Mobile app + soft-launch materials

<!-- VESPER · the evening watch -->

**Round:** QA-COUNCIL-1, run the night of Nov 28–29, 2026, at Corey's direction ("run it against the ai council until it's QAd and good to go") ahead of the Sun Nov 29, 2026 soft launch.
**Subjects:** the SURNIA Mobile app (`mobile-app/`: SPEC.md, KIT.md, BUILD-REPORT.md, app-src/) and the soft-launch materials (`presentation/launch-walkthrough/`: walkthrough, SOFT-LAUNCH-SCOPE.md, VARIANT-DECISION.md, FIXED-VS-MOBILE.md, settings-inventory.md, variant-b-hardware.md).
**Method:** four independent audit seats verified claims against source and by execution (council consensus is not evidence); five fix seats corrected what was real; every fix was re-verified by re-run tests, re-captures, or corpus greps. All seats: Muse Wonder (audit seats at full/high effort), each with HANDOFF.md + runner per council protocol. Seat records live in `mobile-app/qa-council-1/` (code-audit/, security/, numbers/, materials/, and the fix folders numbers-fix/, materials-fix/, security-doc-fix/, code-fix/, reconcile/, micro-fix/).

## Verdict

**CONVERGED for the soft launch.** The app's security-critical claims reproduce under independent execution; every launch document now agrees with the verified builds and with the sourced numbers; the absolutes that would not have survived a competent critic are gone, replaced with the project's own candid framing. What remains open is labeled below — deployment blockers and Corey's decisions, none of which block a communications-event soft launch that says "not deployment-ready" on its face.

## Dimension 1 — Code/spec audit (seat record: qa-council-1/code-audit/AUDIT.md)

Every security-critical claim **CONFIRMED by execution**: on-device OCR only (Tesseract; no network code or endpoints anywhere in the APK); permissions exactly CAMERA / VIBRATE / ACCESS_COARSE_LOCATION (seat's own `aapt` on the shipped APK — no INTERNET); verify-then-wipe gate (re-read + count + event-id set + SHA-256) with tamper probes executed; Ed25519 signed-list intake single-path, refusals logged, prior list stays in force; retention computed from capture time (boundary probe exact); PLT 731 demo seeding; storage-cap purge of oldest non-hits only. The seat re-ran the JUnit suite itself: OK (12 tests), plus 10 probes it wrote and ran. Encrypted-store execution, host OCR numbers, and the on-device flow are **UNVERIFIABLE-HERE** (no Android runtime / no `/dev/kvm` on the build VM — the same limit BUILD-REPORT.md discloses).

Defects found → fixed by the code-fix seat (qa-council-1/code-fix/FIXES.md), each proven by test/probe, APK rebuilt, suite now **OK (16 tests)**, new APK SHA-256 `8a86e50c983dedb0cc18f4142c5758a69c8cbd8c1c00dc5cc5a15f665cb762e0`:

- **D3 (Moderate)** — `ReadStore.loadAll()` swallowed all exceptions: a corrupt `reads.enc` silently presented as zero reads and the next save overwrote it. Fixed: load failure is recorded, the unreadable file is quarantined (`reads.enc.corrupt-<millis>`) before any new store may be written, save refuses if preservation failed, failure is visible in the UI. Decision logic JVM-tested; the on-device rename path is runtime-only (stated plainly in the fix record).
- **D1 (Low)** — signed-list envelope `version` was never validated (probe executed: a validly signed `version: 99` envelope was accepted). Fixed: only version 1 accepted, refusals logged; audit probe P6 now refuses.
- **D2 (Low)** — `gps_ts` was fabricated when no GPS fix existed (silently equal to device time). Fixed: null when no genuine fix.
- **D4 (Low)** — offload log written only at wipe. Fixed: EXPORT and WIPE are separate logged events.
- **D5 (Low)** — demo location text ("S Pine St @ E Main St · Unit 12") showed in the status header even with demo mode off. Fixed: demo-only.
- **D6 (Low)** — retention/cap purge ran only at startup/Settings save. Fixed: also runs on every read added.
- Informational (recorded, not changed): Gradle/manual-build divergence (D7); the stale body-text APK hash (D8 — resolved by the dated QA addendum appended to BUILD-REPORT.md with the supersession chain); demo signer seed in plaintext prefs (D9 — disclosed demo design).

## Dimension 2 — Security/privacy hostile pass (seat record: qa-council-1/security/HOSTILE.md)

15 findings. The seat's judgment, adopted by the round: the *design* survives hostile reading; the *short documents' absolutes* did not. Launch-blocking items were wording (S-1 replay/rollback of signed lists, S-2 the editable Settings verification key behind the word "pinned", S-4 "verified-wipe" verifying the export but never the wipe, S-5 the theatrical timestamp cross-check — corroborated from the code side as audit D2 plus a hardcoded `skew_s = 0`, now fixed in code, S-6 "nothing over the air" as an absolute, S-10 hits retained on-device with no stated seized-car answer, S-15 smaller absolutes).

Fixes: the decision paper was rewritten to the honest standard (11 edits, security-doc-fix/FIXES.md) — absolutes scoped to the app, replay/rollback stated wherever the safeguard appears, "verify-then-wipe" replaced with verify-then-delete, the timestamp truth stated, the seized-car answer stated, and a new **"Open problems we name ourselves"** passage (7 items). FIXED-VS-MOBILE.md needed 3 sentences. KIT.md's six absolutes were closed in the reconciliation pass without touching its numbers. The storyboard panels' last two unscoped lines were app-scoped in the micro-fix.

**Deployment-blocking (labeled, different bar — must close before any real car carries real plates; they do not block the soft launch):** S-3 unsigned plaintext exports with an unkeyed hash (no device signature / on-device chain — fabricated batches would ingest cleanly); S-9 the dock plain-file load path accepts unsigned lists (adjudication: this is the SPEC-sanctioned custody exception, not a code side door — and it remains a named hardening item: no intake-log entry on that path); S-11 no access tiers pre-offload (Reads screen browses plaintext, unlogged); S-12 the car's onboard computer (MDC) is unspecified — it receives the ACIC file by email and is itself a connected system; S-13/S-14 signer-key custody/revocation and insider copying at offload; release signing and device management (S-6/S-8: the PoC APK is debug-signed).

## Dimension 3 — Numbers hostile-QA (seat records: qa-council-1/numbers/NUMBERS.md, numbers-fix/FIXES.md)

All phone prices, camera prices, route costs, and the OCR figures (as *host* numbers) traced to source; all arithmetic reproduced independently. Found and fixed:

- **KIT.md's "less than 1% of one turnkey car" was FALSE** (actual 2.2–3.9% on the then-figures). Corrected.
- **KIT.md's $470 department high end did not reproduce**; the $75/$95 per-car endpoints were asserted, not derived.
- **The load-bearing weakness:** KIT's mount/power allowance ($25) and dock share ($10) were unsourced and contradicted variant-b-hardware.md's allowances by 6–10×. The numbers-fix seat sourced real listings (Nov 28, 2026) and re-derived everything: mount & car power $43.92–$52.33 (planning $47.92); dock $66.84–$82.34 per department (share $16.71–$20.59, planning $19.46).
- **SETTLED FIGURES (the headline moved under QA — from an asserted $75–$95 to a sourced band): per car Year 1 ≈ $91–$123 (planning ≈ $117); 4-car department ≈ $392–$541 (planning ≈ $520); kit ≈ 2.2%–4.5% of one turnkey car, ≈1% of a four-car turnkey fleet; ≈100–150× cheaper than turnkey.** The comparison survives hostile arithmetic; it is now cited line-by-line.
- KIT.md's sentence implying BUILD-REPORT contains on-device performance measurements was **mislabeled** — corrected to host-measured, on-device rung NOT reached. (No launch document ever carried the 869 ms figure as a phone claim.)
- Minor corrections: Hanwha $3,377 → $3,375 (its own cited listing); Vaxtor ≈ $2,630–$2,780; KIT vendor-cloud row relabeled to the scope §7.1 high route with anchors named (Axon contributes no anchor); citation slips (§5 → §7.1 / research §4.4) fixed; the decision paper's superseded $400–$600 kit figure corrected (numbers seat), then re-based on the settled allowances (reconciliation seat).

## Dimension 4 — Launch-materials accuracy (seat records: qa-council-1/materials/MATERIALS.md, materials-fix/FIXES.md)

62 claims checked against the builds: **52 MATCHES / 6 discrepancies / 4 unverified** (the unverified are live-site states not fetched under the ground-truth rule, the "22 answers" count for Ben Hooper, and a presenter-brief checklist line — none load-bearing). Both verification runners re-ran cold during the round: console draft 12 **146/146**, device demo draft −3 **72/72**. All 6 discrepancies fixed and re-verified:

- **D1 (launch-blocking)** — settings-inventory.md claimed the device demo contains "settings" zero times; draft −3 has the full proposed settings panel (27 occurrences). Inventory rewritten; the console half (draft 12 = 0) stands verified.
- **D3 (launch-blocking for the copy)** — the draft Tools-page site note in SOFT-LAUNCH-SCOPE claimed both demos appear on the Tools page; only the console is linked there. Draft note corrected; still DRAFT, nothing posted.
- **D2/D6** — shots 06/06b/03b re-captured clean (root cause: captures taken ~450 ms in, before the refusal toast auto-hides; 03b's artefact was the hidden toast node in CDP full-page rendering). Captions corrected (shot 10 is a viewport crop; 10b is the full form).
- **D4** — app status updated from "in flight" to built + verified (subsequently refreshed again for the code-fix rebuild: 16/16, hash `8a86e50c…`); shots 13/14/15 indexed and captioned as the app-viewer interactive recreation — not the APK running.
- **D5** — settings-inventory nav order corrected to source order.

## Final consistency state

Corpus grep (reconciliation seat, re-verified): the stale strings — "$400"/"$199.99" as live claims, "$3,377", "$75–$95", "less than 1%", "cannot suppress", "verified-wipe(d)", "verify-then-wipe" — are **gone** from every launch document. Intentional retentions are audit trail only: variant-b-hardware.md's dated change note preserving the superseded basis, KIT.md's honesty note naming the superseded $25 allowance, FIXED-VS-MOBILE.md's negated contrast. Settled figures are mutually consistent across KIT.md, VARIANT-DECISION.md, variant-b-hardware.md, walkthrough.html, WALKTHROUGH.md. walkthrough.html loads headless with zero page errors. SOFT-LAUNCH-SCOPE.md, including its announcement drafts, contains no stale strings — the copy Corey approves tomorrow needed no corrections from this round.

## Still open (named, not hidden)

- **Corey's decisions:** Variant A vs B (the decision paper presents both, none pre-selected); the freshness-axis transport (dock-only vs push — PAYG plan or his proposed Bluetooth relay; the paper now states the axis cleanly).
- **Deployment blockers** (listed in Dimension 2) — they gate any pilot, not the soft launch. The independent pen test remains owed and non-waivable before any pilot; Ben Hooper's answers remain outstanding; production QA (private staging, real authenticator) remains ahead.
- **Unverifiable here:** anything requiring an Android runtime (on-device demo run, on-device OCR numbers, D3/D4/D5/D6 device wiring) — proven at JVM/logic level and source-reviewed, compiled into the verified APK. First pilot task stands: install the APK on any Android 8.0+ phone and run the demo end to end.
- **PoC vs production:** the app is a proof of concept (debug-signed, simulated Bluetooth delivery, demo keypair) — labeled as such in every launch document, per BUILD-REPORT.md.
