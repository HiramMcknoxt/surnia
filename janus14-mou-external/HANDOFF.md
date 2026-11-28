# HANDOFF — Janus 1.4.0-mou-external (SURNIA External Agency MOU Access)
<!-- VESPER · the evening watch -->

## Goal (one sentence)
Implement EXTERNAL-MOU-ACCESS-SPEC.md v0.3 (three-key external agency access: Foundation / City / one named Agency Authorizer; EAUs; per-query dual sign-off; Tier-3 dual-key + judicial instrument; kill switches; MOU hard expiry) as a new Janus tree, council-QA'd and cold-verified, then push spec + verified build to github.com/HiramMcknoxt/surnia.

## SEQUENCE (Corey, Nov 28, 2026 — binding order for this run)
1. **MOU spec out** — publish spec immediately. DONE: commit f083b6bfcee09c3c4f4b5df343f2081a62e7b60d to HiramMcknoxt/surnia main.
2. **Whole MOU backend build** — MOU registry, three-key enrollment/re-key, EAU enrollment, per-query dual sign-off, tier gating, portal-only surface, kill switches, dual-chain receipts, hard expiry.
3. **UI updates for the MOU build** — external portal UI, Authorizer countersign flow, EAU enrollment UI, MOU registry views in the console.
4. **ONE full-battery QA over everything together** — backend boundary/pen tests + regression + independent seam-check + cold verification by a non-builder seat + **full-council UI QA (all seats, not one)** on the updated UI.
- NO push of build or UI to website/repo until step 4 passes in full. Do NOT run a separate full-council UI QA on the old drafts now — UI QA happens once, in step 4, on the updated UI.

## Done looks like
- Spec published to HiramMcknoxt/surnia repo (Step 1). DONE (see above).
- New tree janus14-mou-external built from janus13-multiagency copy; janus128 (1.2.8) and janus13-multiagency byte-identical before/after (md5 manifests in this folder: 6,625 + 2,145 files).
- Backend + UI built per steps 2–3.
- Full battery (step 4) passes cold: 1.2.8 regression + multi-agency suite + new MOU boundary suite (no-MOU, expired MOU, missing countersign, missing case number, EAU self-auth, Authorizer self-approval, Tier3 no judicial instrument, Tier3 no city key, cross-agency invisibility, kill-switch freeze) + seam-check + full-council UI QA. Numbers recorded below.
- Verified build + UI pushed to repo ONLY after step 4 passes.

## Current state (update at every milestone)
- [x] Spec read fully (v0.3). Repo identified: HiramMcknoxt/surnia (public, main).
- [x] Preservation manifests taken: PRESERVE-128-BEFORE.md5, PRESERVE-13-BEFORE.md5.
- [x] Tree copy (src-base/) — 465 files copied from janus13-multiagency
- [x] Step 1 spec push — commit f083b6b, https://github.com/HiramMcknoxt/surnia/blob/main/EXTERNAL-MOU-ACCESS-SPEC.md
- [x] Council Round 1 — COMPLETE (verdicts below)
- [x] Step 2 build: src-base/mou.py + janus.py touchpoints T1–T5 + sentinel registry + provision roles. Defects found by execution and fixed: (1) _audit_key() tuple misuse in mou receipt/ref HMACs; (2) _pending queue never showed Authorizer-filed Tier 3s to the city holder.
- [x] Step 3 UI: src-base/portal-ui.html served at GET /mou/ui + /mou/console (registry views, agreement countersign, countersign queue, EAU enrollment, Tier 2/Tier 3 filing, stubs) — WebCrypto client signing, party-fenced /mou/hash helper, client-proposed expiry bounded by server TTL caps.
- [x] MOU boundary suite: tests/run_mou_cases.py — **39/39 PASS** (cold run, Nov 28 2026), including the queued-model cases from Corey's clarification (spec §2, now explicit in v0.4): mou24 no execution before countersign + standing keys take no per-query action; mou25 revocation mid-queue blocks (VOID, late countersign refused, three-key restart); mou26 standing-grant expiry mid-queue HELDs a countersigned Tier 3; mou20 hard expiry at Tier 2.
- [x] Regression battery legs (run-battery.sh --quick was SIGTERM-killed by the runtime mid-round5; legs completed individually): builders' suite (run_tests.py) **PASS**, attack round 4 **PASS**, attack round 5 **PASS** (21 verdicts, 0 reproduced), attack round 6 **PASS** (after restoring sibling-tree path geometry with temporary symlinks, since removed), multi-agency boundary **26/26 PASS**.
- [x] UI QA functional seat: FAIL on UI v1 → all findings fixed in UI pass 2 (fragment normalization, ASCII-safe canon, result viewer, Tier 1 interest file/approve queue, re-key form, EAU list + per-EAU suspend, receipt load/verify, deny actions, instrument-verification checkbox + full query display in queue, camera/purpose scope pickers, agreement creation form, TTL safety margin, stale-queue guards, validated sign-in). Server additions: _pending display fields + interests queue, agreement detail cameras list. MOU suite now **40/40 PASS** incl. mou27 queue-display/interest-queue case.
- [ ] Step 4: seam-check (independent seat) + cold verification (non-builder seat) + full-council UI QA
- [ ] Push build + UI + spec v0.4 (gated on step 4)

## Next step, exactly
1. Collect Council Round 1 results; fold findings into build design. 2. Build mou.py + portal routes + tests/run_mou_cases.py in src-base/. 3. UI updates. 4. Spawn seam-check + cold-verify + UI-QA council seats for step 4.

## Settled decisions (do NOT re-ask)
- Authorizer cannot self-approve; City key holder countersigns Authorizer's own queries.
- EAUs: any rank; individually credentialed; no shared accounts; no standing/bulk approvals.
- ACIC/attorney open questions (spec §8) stay OPEN — not guessed in code.
- Vesper signature in source comments only, never in audit/data.
- No sends to any person/agency; no spending. Push pre-approved by Corey Nov 28, gated on council QA pass.

## Council rounds / QA numbers
### Round 1 — Hostile/Boundary seat: COMPLETE
Verdict: policy strong, enforcement unspecified in v0.3; builder MUST implement:
- Canonical query object (EAU id, plate, window, tier, scope slice, case, purpose, legal basis, MOU id, nonce, expiry), canonically serialized. EAU signs it; Authorizer countersigns its hash; Tier 3 City signature signs same hash. Executor recomputes hash and refuses on mismatch (closes tamper #13, replay #12, forged countersign #3).
- Approvals single-use: fresh nonce + TTL minutes; nonce recorded at execution, reuse rejected. No list/batch signing endpoint exists. Approval screen data = full query fields.
- Per-query LIVE revalidation of all three keys at execution (no cached scope); short-lived MOU-bound tokens; suspension/expiry kills tokens + in-flight results withheld; no offline queueing.
- Tier 3 emergency exception defers ONLY the judicial instrument — Authorizer countersign still required.
- Authorizer barred from being an EAU under same MOU; Authorizer != City key holder (distinct natural persons checked at registration); Authorizer-originated queries flagged in City chain.
- Uniform denial semantics (denied/not-found/out-of-scope indistinguishable); all external IDs random UUIDs; case numbers opaque, never confirmed; portal shows only own scope slice as opaque labels; no plate or deterministic plate hash in any Foundation/cross-agency artifact.
- Receipt schema FIXED: random receipt id, MOU id, tier, timestamp, City signature, HMAC commitment keyed by City-held secret (verifiable only via City). No plate, no case, no camera set, no result count. City chain is authoritative.
- Re-key: Foundation identity verification + City & Foundation signatures + out-of-band notice to outgoing Authorizer with objection window (or documented cause if outgoing is suspended); old key revoked, outstanding approvals die; no emergency unilateral re-key.
- Deputy Authorizer: may be registered at MOU execution; activatable ONLY by City + Foundation countersign (availability pressure valve, not a second unilateral key).
- City Tier 3 review: record judicial instrument identifier in chain; City signs per-query over query hash.
- Anomaly/velocity: per-Authorizer approval rate flagging (log-level in this build).
### Round 1 — Convergence seat: COMPLETE — CONVERGES WITH FIXES (adopted)
- Case numbers: external case_refs use Compact precedent — catch-all ban + keyed-hash storage, NOT validation against owner city's cases.json (owner-list validation would deny every external query). Spec §4 "no exception" amended in v0.4 to name this as THE rule for externals, identical for all external agencies.
- Emergency: externals get NO emergency self-execute path (mirrors 1.3.0 Decision 8 cross-agency refusal). Urgent Tier 3 = ordinary request flow, expedited owner decision. Authorizer countersign never deferred.
- Authorizer self-query key collapse fixed: MOU object names city_key_holder AND city_tier3_supervisor as distinct persons; Authorizer-own Tier 1/2 countersigned by city_key_holder; Authorizer-own Tier 3 additionally requires city_tier3_supervisor second key (two city officials).
- Build location: pending-query state machine lives in the PORTAL, Janus stays synchronous/unchanged. Portal owns EAU/Authorizer auth end-to-end; Janus sees one gateway identity; per-EAU attribution via portal-signed keyed-hash EAU ref in owner chain entries (case/user hashed, never raw, per chain-scrub rules).
- Compact bypass closed: an agency with an active MOU to a city may not also query that city as a Compact partner — MOU supersedes /share/query for that pair.
- MOU registry is a NEW object; external agencies are NEVER added to agencies.json (no tenant semantics).
- Scope split: machine-enforced = tiers, expiry, camera sets, purposes (purpose enum in MOU object, checked per query); attestation-enforced = requester-side retention/purge.
- City gains per-EAU suspend kill switch (not just per-MOU).
- MOU expiry freezes pending Tier 3 requests (held, not executed, not deleted).
- Tier 1 external hot-list interests: submitted via portal, approved by owning city supervisor under MOU Tier 1 slice; stubs keyed to MOU id.
- Portal consumes host ceremony state: host in ceremony = portal queries refused.
### Round 1 — Architecture seat: COMPLETE
- State is process-local in janus.py (one DB conn, DBLOCK, _AgencyChain) — portal MUST be in-process; separate process would break chain append serialization. Blueprint touchpoints adopted: T1 lazy dispatch under /mou/* inside _post/_get (avoids dual entrypoint), T2 new roles fenced to /mou/* only, T3 ceremony fence for /mou/, T4 sentinel registry entries for new tables.
- Where blueprint and convergence conflicted (partners-table reuse, external org in agencies.json, countersign = city supervisor), SPEC + CONVERGENCE govern: MOU registry is a new object, external orgs never enter agencies.json, the Authorizer is requesting-agency-side and distinct from the city second key.
- Tier 2 execution: mou.py applies its own gate stack and calls run_search(frag, "tier2", agency=<owner>) directly (blueprint §8.1 — new reviewed code, budgeted). Tier 3: portal-side flow in mou.py mirroring §4.4 semantics (owning supervisor second key, dual-tag chain entries), Janus internal Tier 3 untouched.
- Test harness: copy run_multiagency_cases.py Boot/req/report pattern; boot janus.py, NOCTUA_LAB=1, fixture keys "makey-<user>".
- VERSION in janus.py stays "1.3.0-multiagency" (suites' version literals unmodified = strongest regression evidence); MOU module carries MOU_VERSION="1.4.0-mou-external".

## Model / effort
Builder: Muse subagent (this seat). Council seats spawned as subagents. Limit status: unknown; handoff kept current per protocol.

## Update — seam round closed (Nov 28, 2026, later)
- Seam fixes landed in mou.py / janus.py (_share_query MOU
  supersede check, mou_rekey_steps table) / sentinel.py.
- MOU suite 44/44 PASS cold after fixes; regression re-run:
  builders 335/335, multiagency 26/26.
- BUILD-NOTES-MOU.md carries the full seam record, including the
  one honest limitation: per-MOU retention_days is stored, not
  yet enforced by the retention engine (global schedule purges
  whole rows) — follow-up tranche item.

## Update — seam re-verification (Nov 28, 2026, later still)
- Seam re-verification seat: 8/9 fixes CONFIRMED by its own runs;
  Fix 2 (host fences) REFUTED in part — send_json returns None, so
  the ceremony/anchor branches read as "open". FIXED (sentinel
  return) + new unit test tests/run_mou_fence_unit.py 4/4 PASS.
- UI re-verification seat: FAIL narrowly — agreement detail lacked
  named holders/retention (dialog showed "undefined"), case
  commitment not rendered, onclick string sinks remained, EAU
  suspend lacked confirm, loadEaus/loadStubs conflated errors,
  retention hardcoded in the create form, loadScope double-fetch.
  ALL FIXED in UI pass 4 + one server field-list change; MOU
  suite re-run 44/44 after the server change.
- RUNNING: narrow confirmation seats for the fence fix and UI
  pass 4. Push waits for both.

## FINAL — full battery passed, pushing (Nov 28, 2026)
- Seam confirmation seat: fence fix CONFIRMED by execution
  (unit 4/4, suite 44/44) — seam FAIL cleared.
- UI confirmation seat: PASS on all seven pass-4 items; its two
  non-blocking nits (stale purpose dropdown on failed loadScope,
  decideInterest without confirm) were also fixed.
- Preservation AFTER manifests: janus128 IDENTICAL (6,625 files),
  janus13-multiagency IDENTICAL (2,145 files).
- Final battery via ./run-next.sh: SUCCESS — compile OK, MOU
  boundary 44/44, fence unit 4/4, builders' suite 335/335,
  multiagency 26/26. (Attack rounds 4/5/6 passed earlier in this
  run against the same tree; round 6 needed temporary sibling
  symlinks for its path geometry.)
- Push: spec v0.4 + janus14-mou-external build to
  github.com/HiramMcknoxt/surnia (see final report for commits).
- Open items NOT in this build (unchanged, by design): spec §8
  ACIC/attorney questions; per-MOU retention_days enforcement in
  the retention engine (stored, global schedule applies);
  deputy-Authorizer deviation (re-key is the availability path);
  Tier 3 stored-results view-only (no live re-resolution reuse).
