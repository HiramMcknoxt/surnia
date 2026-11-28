# SURNIA — External Agency Access via MOU (Spec v0.4, Nov 28, 2026)

Status: BUILT as Janus 1.4.0-mou-external (see BUILD-NOTES-MOU.md in
janus14-mou-external/). v0.4 amendments are the council Round 1 fixes
(convergence + hostile seats, Nov 28, 2026), marked [v0.4].
Origin: Corey, Nov 28, 2026 — an agency NOT on SURNIA (example: Jacksonville)
with an MOU asking to look at Cabot's data. Corey flagged absence of this
as a deal-killer. This closes that gap on paper first.

## 1. Principle
SURNIA is insular by default. No MOU = no access, no exceptions, no browsing.
An external agency never gets a Janus login and never touches the host directly.
All external access runs through a separate External Access Portal that can
only ask Janus questions the MOU allows — nothing else exists for it to ask.

The data owner (the City) never loses control: access is granted by three
independent keys aligning, and revoked by any one of them alone.
**Consensus to start, unilateral to stop.**

## 2. The three keys
1. **Foundation key — accredits the AGENCY.**
   The SURNIA Foundation (trademark licensor / standards body) verifies the
   agency's identity, CJIS compliance posture, and required licenses/
   certifications, and countersigns that the MOU is in valid form.
   The Foundation sees NO plate data, ever. It accredits agencies; it cannot
   grant access to any city's data by itself.
2. **City key — authorizes the DISCLOSURE.**
   The data-owning city (e.g. Cabot, via its designated supervisor/admin)
   approves the MOU's scope for ITS data: which tiers, which camera sets,
   which purposes, what time windows. No city key = the MOU is inert, even
   if the Foundation accredited the agency.
3. **Requesting-agency key — ONE named Agency Authorizer.**
   Each MOU agency names ONE person — its Agency Authorizer — who holds
   the agency key and must sign off on EVERYTHING for that agency: who
   gets enrolled, and every search (see §4). That person is personally
   accountable for all access under the MOU and receives the agency's
   complete search log.
   The agency MAY enroll its own personnel as **External Agency Users
   (EAUs)** — the sub-agency user class under an MOU. Rank/role is NOT
   limited to detectives: detectives are the likely majority, but a
   lieutenant, captain, field training officer, or any other person the
   agency designates may be an EAU, provided they meet the licensing /
   certification requirements for the tiers they will use.
   Enrollment is only through the Authorizer: each EAU is individually
   named and credentialed (no shared accounts, no agency-wide logins),
   cannot enroll or authorize anyone else, and cannot run a search on
   their own authority alone. The Authorizer approves EVERY single query
   by every EAU, regardless of rank — no standing approvals, no bulk
   pre-approval, no rank exception (a captain's query needs the same
   Authorizer countersign as a detective's). The Authorizer may not
   approve their OWN query; an Authorizer's own search routes to the
   City key holder for that countersignature instead (no self-approval).
   Changing the Authorizer is a re-key ceremony requiring Foundation +
   City countersign — the agency cannot swap the person unilaterally.

A user credential is issued / a query runs ONLY when all three are live:
Foundation accreditation active + City scope active + Agency Authorizer
sign-off for that user and that search.

**The three keys are NOT simultaneous logins.** The Foundation and City
keys are STANDING authorizations: signed once, expiring with the MOU,
and checked for live / unexpired / unrevoked status at query time —
nobody from the Foundation or the City sits in a login session waiting
to co-approve routine queries. The Authorizer sign-off is a PER-QUERY
signature on a QUEUED request: the EAU submits (case, purpose, basis),
the request queues, the Authorizer signs it, and only then does the
query execute — no co-presence, no shared session. The Tier 3 city
second key is likewise a queued approval, signed before execution.
Corollaries, all testable: a queued request cannot execute before its
countersign; a standing grant that expires mid-queue blocks execution;
a revocation mid-queue blocks execution.

**Not simultaneous logins (Corey, Nov 28, 2026 clarification):** the three
keys are NOT three people logged in at the same time. The Foundation and
City keys are STANDING, signed authorizations made ahead of time, each
with an expiry and each revocable — the system checks at query time that
both are still live / unexpired / unrevoked. The Authorizer's sign-off is
a per-query signature on a queued request: the EAU submits the search
(case number, purpose, legal basis), it sits queued, the Authorizer signs
it, and only then does it execute — the two never need to be online
together. Tier 3's City second key works the same way: a queued approval
the city supervisor signs before execution, not a co-login.

## 3. The MOU as a machine-readable object
An MOU is not just a PDF in a drawer. On execution it is registered as a
scoped, expiring object:
- Parties, named points of contact, effective date and hard expiry
- Scope: tiers allowed (see §4), camera sets / geography, purpose types
- Per-user licensing requirements (CJIS training/certification on file,
  hardware second factor — FIDO2/WebAuthn preferred, programmable hardware
  TOTP alternate, per Prytaneum credentialing)
- Requester-side retention limit and purge attestation duty
- Audit reciprocity: requester must produce its side of the log on demand
- Suspension/termination triggers

Expired MOU = access off automatically. No grace period queries.

## 4. Per-search rule — external users follow ALL of SURNIA's rules
No lighter external track. Every search, by any External Agency User,
requires BEFORE it runs:
- The searching EAU's own signed sign-off / attestation for that
  search, AND the Agency Authorizer's countersignature (the agency key);
- A case number, a stated purpose, and the legal basis for that tier —
  the same documentation rules internal SURNIA users follow, with no
  external exception or shortcut. [v0.4] One named adaptation, applied
  identically to every external agency: an external case number is the
  REQUESTER's own case reference — it is checked against the catch-all
  ban patterns and stored as a keyed hash (the Compact precedent), and
  is NEVER validated against the owning city's case list (the requester
  is not a party to the city's cases) and never confirmed or denied
  to exist anywhere;
- An active MOU scope check for that tier / camera set / purpose.

Tier rules (stricter than internal where they differ):
- **Tier 1 (hot-list alerts):** External agency receives only an alert STUB
  if its own authorized hot-list interest is hit — no history attached.
- **Tier 2 (contemporaneous queries):** Requires Authorizer countersign
  + active MOU scope check. Case number and purpose required before query.
- **Tier 3 (historical searches):** Requires ALL of: judicial instrument
  (warrant / court order on probable cause, per the Nov 19 tiered draft),
  Authorizer countersign, AND the owning city's supervisor as second
  key. Logged on BOTH audit chains (owner's chain + a verifiable receipt
  issued to the requester/Foundation registry). [v0.4] Externals get NO
  emergency self-execute path (mirroring Janus 1.3.0's refusal of
  cross-agency emergency searches): an urgent external Tier 3 uses the
  ordinary request flow with an expedited owning-city decision, and the
  Authorizer countersign is never deferred for any tier.

## 4A. The countersign protocol [v0.4 — council hostile-seat controls]
Signatures are cryptographic, hash-bound, and single-use, or they are
fiction. The query is a canonical object (requester, tier, fragment,
window, case hash, purpose, legal basis, MOU id, nonce, expiry),
canonically serialized. The EAU signs it; the Authorizer's
countersignature signs its hash; for Tier 3 the city supervisor's
signature signs the same hash. The executor recomputes the hash from
the parameters it is about to run and refuses on any mismatch.
Approvals carry a fresh nonce and a short TTL and are recorded at
execution — a seen nonce never runs again. There is no list/batch
signing. At execution, all three keys are revalidated LIVE against
the registry; suspension or expiry at that moment means nothing runs
and pending work freezes. The receipt issued for an executed query
contains ONLY: a random receipt id, the MOU id, the tier, a timestamp,
an HMAC commitment of the query hash keyed by a city-held secret, and
the city's signature over those fields — no plate, no case number, no
camera set, no result count. The city's audit chain is authoritative
in any dispute. Denials to external callers are uniform: not-found,
out-of-scope, denied, and suspended are indistinguishable, and every
externally visible id is a random UUID. The three key holders are
three distinct natural persons, machine-checked when the MOU is
registered; the city countersigner for an Authorizer's own Tier 1/2
query is the named city key holder, and an Authorizer's own Tier 3
additionally requires the named Tier 3 supervisor (two city
officials). The City may suspend a single EAU, not only a whole MOU.
An agency holding an active MOU to a city may not also query that
city as a Compact partner — the MOU supersedes /share/query for that
pair.

## 5. Minimization, always
Named users only; case-bound queries only; plate + time-window scoped;
no bulk export, no fishing, no pattern-of-life queries; rate-limited.
Tier 3 results are view-only and watermarked by default; export only as
the judicial instrument specifies.

## 6. Audit and revocation
- Every external query, approval, denial, and view is written to the owning
  city's tamper-evident audit chain, tagged with MOU id + user + case.
- **Kill switches (any one, immediate, no consensus needed):**
  Foundation suspends the agency's accreditation; City suspends the MOU or
  any scope slice; the Agency Authorizer suspends any of its External
  Agency Users
  (and the City/Foundation can suspend the Authorizer, which freezes the
  whole agency until a re-key).
- Suspension freezes in-flight access; it does not delete the audit record.

## 7. What this is NOT
- Not federation and not a shared login with multi-agency Janus 1.3.0:
  tenants on one host are internal; MOU agencies are external and portal-only.
- Not vendor access: a support provider gets no rights in the data under
  this spec (consistent with the voter-referral vendor ban / safe harbor).
- Not self-service: no agency can onboard itself.

## 8. Open questions (for attorney / ACIC, do not guess)
- Does ACIC require per-MOU notice or approval for CJI-adjacent lookups?
- Requester-side retention/purge: contractual attestation vs. technical proof?
- Does a Tier 3 judicial instrument from the requester's jurisdiction bind
  the owning city, or is an owning-jurisdiction order also required?
