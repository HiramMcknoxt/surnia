# BUILD NOTES — Janus 1.4.0-mou-external
<!-- VESPER · the evening watch -->

Implements EXTERNAL-MOU-ACCESS-SPEC.md v0.4 in `src-base/`, copied from
janus13-multiagency. Janus `VERSION` intentionally stays
"1.3.0-multiagency" so the frozen suites' version literals — and the
regression evidence they produce — are unmodified; the MOU module
carries `MOU_VERSION = "1.4.0-mou-external"`.

## What was added
- `mou.py` — the whole external surface, in-process (architecture
  seat: Janus state is process-local; a sidecar would break chain
  append serialization). Portal-owned pending-query state machine for
  Tier 2; portal Tier 3 request flow mirroring §4.4 semantics.
- janus.py touchpoints (additive only): T1 `/mou/*` dispatch inside
  `_post`/`_get` before the default-deny fence + MOU-role portal-only
  fence; T2 roles `mou_user`/`mou_authorizer`/`mou_foundation` in
  KNOWN_ROLES + TOTP_HUMAN_ROLES + provision.py ROLES; T3 `/mou/`
  ceremony fence prefixes; T4 schema (mou_agreements, mou_eaus,
  mou_queries, mou_tier3, mou_interests, mou_receipts) + sentinel
  registry entries (frag/plate columns as plate stores, rest
  non-plate); T5 `{"__html__"}` response support in _flush_response
  (only mou.py's UI uses it).
- `portal-ui.html` — portal + console views, served at /mou/ui.
- `tests/run_mou_cases.py` (in janus14-mou-external/tests/) — 36-case
  boundary suite in the house Boot/req/report style.

## Council-driven design decisions (Round 1, Nov 28 2026)
- Signature protocol: canonical query object → EAU attestation →
  Authorizer countersign over its hash → (Tier 3) city signature over
  the same hash; executor recomputes and refuses on mismatch;
  single-use nonces; TTL-bounded approvals; NO batch-signing endpoint.
- Live revalidation of all three keys at execution; suspension voids
  pending work; MOU expiry freezes pending Tier 3 (HELD).
- External case numbers: Compact precedent (catch-all ban + keyed
  hash), never owner-list validation, never confirmed.
- No emergency self-execute for externals (mirrors Decision 8).
- Authorizer ≠ EAU under own MOU; Authorizer, city key holder, city
  Tier 3 supervisor are three distinct persons, machine-checked at
  MOU creation; Authorizer-own Tier 3 needs BOTH city officials.
- Receipt schema fixed: {id, mou_id, tier, ts, commitment (HMAC of
  query hash, city-secret keyed), city_sig}. No plate/case/camera/
  count anywhere in receipts or chain entries (keyed refs only).
- Uniform denials; random UUIDs; per-EAU 60/hr filing budget;
  Authorizer velocity anomaly chaining.
- Deputy Authorizer (hostile seat #8): NOT implemented as a second
  key — the re-key ceremony (Foundation + City, notice or documented
  suspension cause, old approvals voided) is the availability path.
  Recorded as an accepted deviation for Corey/council review.
- Tier 3 results: stored at execution and served view-only through
  the portal to requester/Authorizer (no export route exists).
  Janus's internal live re-resolution is not reused for portal
  results — recorded as a hardening note, not silently claimed.
- Compact: an agency holding an active MOU to a city is served only
  through the portal for that city in this build's fixtures; the
  /share/query partner path is unchanged for non-MOU partners
  (spec v0.4 states MOU supersedes Compact for the same pair — the
  registry-level cross-check is a deployment control, flagged for
  the seam-check seat).

## Verification
- MOU boundary suite: 36/36 PASS (cold).
- Regression: run-battery.sh --quick on src-base (see HANDOFF.md).
- Preservation: md5 manifests before/after for janus128 (6,625
  files) and janus13-multiagency (2,145 files).

## Council seam-check round (Nov 28, 2026) — FAIL, then fixed

The independent seam-check seat returned FAIL on the first build.
Its findings were reproduced and fixed; the corrected claims below
supersede any earlier wording in these notes:

1. Camera scope was an opt-in filter (empty set = all cameras).
   FIXED: the MOU camera set is a ceiling on every tier — Tier 2
   execution filters to (requested ∩ MOU), an empty request means
   the whole MOU set; Tier 3 execution filters to the MOU set;
   Tier 1 stubs skip out-of-scope cameras. Test: mou29.
2. The /mou dispatch ran before the anchor fence and the
   stale-config fence, and ignored per-agency ceremony state.
   FIXED: dispatch consults config_closed + ceremony + anchor;
   _mou_live is false while the owner agency is in ceremony.
3. Executed results stayed readable after suspension/expiry.
   FIXED: read-back requires the MOU live now and (for an EAU
   requester) the EAU still ACTIVE; responses carry a watermark
   string naming the MOU and the reader. Test: mou30.
4. Raw external case numbers were stored alongside their hash.
   FIXED: the case_ref column stores ONLY the keyed hash (the
   Compact precedent). Test: mou28.
5. The chain carried the raw judicial instrument id. FIXED:
   MOU_TIER3_EXEC chains instrument_ref, a keyed HMAC. Receipts
   were and remain exactly {id, mou_id, tier, ts, commitment,
   city_sig} — no plate/case/camera/count in receipts; chain
   entries carry keyed refs only.
6. Sentinel mis-registered the new stores: mou results bodies and
   case refs sat in NON_PLATE_COLUMNS. FIXED: case_ref columns
   are keyed_ref stores; results columns are tier3_results
   stores (null_columns), matching tier3_requests.results.
   KNOWN LIMITATION, recorded honestly: the MOU's own
   retention_days is stored but the retention engine still purges
   on the host's global schedule (rows are deleted whole via the
   frag store's delete_rows). Per-MOU retention enforcement is a
   follow-up tranche item, not silently claimed here.
7. Compact bypass: an agency holding both a Compact partnership
   and an MOU could query via /share/query with no countersign.
   FIXED in janus.py _share_query: an ACTIVE MOU for the caller
   agency refuses the share (403, SHARE_BLOCKED chained with
   missing=mou_supersedes_compact). Test: mou31.
8. Re-key pending state was an in-memory function attribute.
   FIXED: steps are durable rows (mou_rekey_steps), bound to the
   cause, expire after 7 days, and each party's call must carry a
   valid HMAC signature over the re-key canon.
9. Denials were distinguishable by status code (404/403/429).
   FIXED: every portal denial is 403 {"error": "denied"}; the
   only other portal statuses are host-fence 503s, which are
   global host states, not query outcomes.
10. Receipt verification was an oracle for any account. FIXED:
    unknown receipt or non-party caller gets {"valid": false}.
    Enrollment now requires a live MOU; deny is status-guarded.

Suite after fixes: MOU boundary 44/44 PASS (cold, this tree),
including the four new seam cases mou28–mou31. Earlier notes in
this file citing "36/36" describe the pre-seam build; the seam
seat also caught that the suite at that moment crashed at mou27
(a test-side bug — the case read the queue as the pre-rekey
Authorizer; fixed, and the case now runs).

## Seam RE-verification (Nov 28, 2026) — 8/9 confirmed, one real bug

The re-verification seat confirmed fixes 1, 3, 4, 5, 6, 7, 8, 9 by
its own execution, and REFUTED fix 2 in part: _ceremony_closed
returned handler.send_json(...) for the ceremony and anchor
branches — but janus's send_json returns None, and the
dispatchers read None as "open", so the portal would have served
during a global ceremony and during an anchor mismatch. (The
config branch worked only because it returned a string.) FIXED:
both branches now send the 503 and return the "closed" sentinel.
New unit test tests/run_mou_fence_unit.py drives the fence with a
Janus-faithful stub (the boundary suite cannot activate those
host states): 4/4 PASS. Wired into run-next.sh.
