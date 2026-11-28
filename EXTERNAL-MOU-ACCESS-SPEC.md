# SURNIA — External Agency Access via MOU (Spec v0.3, Nov 28, 2026)

Status: SPEC ONLY — not built, not in Janus 1.2.8 or 1.3.0-multiagency.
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
  the same case-number and documentation rules internal SURNIA users
  follow, with no external exception or shortcut;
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
  issued to the requester/Foundation registry). 48-hour emergency exception
  follows the existing tiered draft, with after-the-fact judicial review.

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
