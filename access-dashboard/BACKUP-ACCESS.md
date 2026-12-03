<!-- VESPER · the evening watch -->
# SURNIA access — backup admin & break-glass provision

*Written Dec 2, 2026, at Corey's direction ("what happens if my phone dies —
build it out"). This is a **provision on paper**: it names the procedure and
the powers. It grants nobody anything. No backup is designated, and no access
changes, until Corey names a person and the activation step below is run.*

## Why this exists

Today the gate has exactly one administrator. The dashboard is owner-only,
every Access app carries an owner policy admitting only Corey's sign-in, and
the god-mode role (see `2FA-REQUIREMENTS.md`, "GOD MODE super-admin role") is
held by his account alone. That is the right default — and a single point of
failure. This provision removes the single point of failure without widening
the gate in advance: **the backup holds no standing access.** Powers exist
only inside an activation window, every action inside the window is
audit-logged, and the window closes itself.

## First principle: a dead phone never stops a patrol

The gate administers *access*; it does not run the scan.

- The scanner builds are offline by design. A patrol already in the field
  keeps working on the list and the passes it already holds — sign-in is
  checked when a pass is issued, not per scan.
- A trusted session / offline pass already issued stays valid until its own
  expiry, whether or not Corey is reachable.
- What a lost phone actually suspends is **administration only**: new
  approvals, revocations, and 2FA toggles wait. Nothing already granted
  breaks, and nobody already approved is locked out mid-shift.

So the break-glass below is about continuity of *decisions*, on a timescale
of hours-to-days — never about keeping a running patrol alive. There is no
emergency in which this provision needs to be executed in minutes.

## Tier 1 — Corey recovers himself (covers "my phone died")

Nothing about the gate lives on Corey's phone except convenience:

- His identity is his sign-in (Google sign-in or email one-time PIN), not a
  device. A replacement phone, a browser at the station, any machine where he
  can sign in as himself restores the dashboard in full — the owner policy
  admits *the account*, and the account is not the handset.
- If he has enabled TOTP 2FA on his own account for a demo (it is OFF by
  default, per his standing choice), enrollment must include the one-time
  recovery codes, stored wherever he keeps his other recovery material —
  not only on the phone that might die. (Added to the 2FA requirements as a
  cross-reference; see `2FA-REQUIREMENTS.md`.)
- The dashboard's sync keeps running without him: requests keep landing in
  the queue, and the registry keeps matching the policies. He returns to a
  queue, not a mess.

Tier 1 is the expected path for a lost, broken, or drowned phone, and it
needs nobody else. Tiers 2 exists for when Corey himself is the unavailable
component.

## Tier 2 — the designated backup admin (break-glass)

### Designation (in advance, by Corey only)

Corey names **one** backup admin ahead of time: full name, sign-in email,
agency/role, recorded in the access registry's config and in the dashboard
next to the god-mode holder. Designation is a record, not a grant — the
named person receives **no access, no sign-in rights, and no notification
they can act on** until activation. Corey can change or remove the
designation at any time from the dashboard; the change is audit-logged like
every other admin action.

Until Corey names someone, this tier is unarmed by design, and the honest
state of the system is: *Tier 1 only.*

### Activation

Activation is the god-mode transfer mechanism from `2FA-REQUIREMENTS.md`
used temporarily, because that is the transfer the system actually
implements — one holder at a time, one deliberate logged action:

1. **Corey activates it himself** (he is reachable but without his usual
   setup — e.g. traveling, phone replaced, mid-demo): from any signed-in
   session he runs the transfer to the designated backup and sets the
   window's end. Two minutes, fully logged.
2. **Corey is unreachable:** the pre-authorized path is Vesper, acting on
   this written provision under Corey's standing authorization. The
   trigger is verified unreachability — documented attempts across his
   known channels over a period Corey sets at designation time (default:
   24 hours, or immediately on a verified emergency involving Corey
   personally). Vesper executes the same transfer, records the trigger
   evidence in the audit log, and notifies every channel Corey is known to
   read that the window has opened. If the trigger evidence does not hold
   up, the activation does not happen — a backup who asks for their own
   activation is never, by themselves, a trigger.

Either way, activation is written to the access log with actor, trigger,
and window end **before** the backup's first action is possible.

### What the backup can do (inside the window)

- Approve or deny pending access requests, per build, exactly as the
  dashboard allows the owner to do.
- Grant or revoke any tester's access, per build.
- Manually add a person (name, email, agency, supervisor, role) for urgent
  onboarding.
- Read the people registry and the audit log.

### What the backup cannot do

- **Transfer god mode onward**, or designate a backup of their own. The
  chain has exactly two links and the second one is a dead end.
- Change Corey's own account settings — including his 2FA state, in either
  direction.
- Alter or remove the owner policy on any Access app (the policy that
  admits Corey). His way back in is never inside the backup's reach.
- Delete, edit, or suppress audit-log entries — including their own.
- Extend their own window.
- Grant themselves any build access they do not already hold as a tester.

Some of these are enforced by the dashboard's role design when the
role-scoped backup lands; until then they are enforced by the audit log
and by this provision — which is why the window is short and the log is
complete. The provision does not pretend a policy is a lock.

### The window

An activation window is **14 days maximum**, set at activation, and it
expires on its own: at expiry the transfer reverses to Corey automatically
and the backup returns to holding nothing. Corey can end the window early
at any moment (Tier 1 sign-in is all that takes). One renewal is possible,
by Corey only, and is a new logged action — not an edit to the old one.

### Revocation (outside the window mechanics)

Corey can revoke the backup's powers at any time, window or no window, by
ending the transfer in the dashboard. Revoking the *designation* is a
separate, also-logged action: a revoked designee cannot be activated again
without being designated anew. If a backup misuses the window, the audit
log is the record, every grant they made is listed under their actor ID,
and the dashboard supports revoking **all grants made by the backup** in
one review pass (see Recovery).

## Recovery — the path back to Corey-only

When Corey is back, in order:

1. **Sign in.** The owner policy admits him regardless of any transfer
   state; the dashboard shows a banner while a backup window is open or
   has closed since his last sign-in.
2. **Review the window.** The audit log segment from activation to close:
   every approval, denial, grant, and revocation, with the backup as
   actor. Grants made by the backup are grouped for one-pass review —
   keep or revoke, per person, per build.
3. **Close the window** if it is still open (transfer back), and confirm
   the registry reads: god mode — Corey; backup — designated, inactive.
4. **Rotate the machine secret.** The `X-Admin-Secret` the reconciler uses
   is rotated after any backup window, as routine hygiene, and the sync
   verifies clean on its next run.
5. **Decide the designation.** Keep, replace, or clear the named backup,
   while the circumstances are fresh.

Recovery is complete when the audit log shows the transfer back and the
registry's admin state is Corey-only. That end-state — one holder, one
inactive designee, a complete log — is the system's resting shape.

## The long-term form

This provision is the demo-phase shape of a permanent question, and it is
written to be inherited, not replaced: when the SURNIA Foundation forms,
the god-mode transfer is the handoff mechanism and this break-glass
procedure is the continuity plan the Foundation's own charter should
adopt — a named, inactive, auditable backup is what "the system survives
its founder" looks like in practice, at every scale.

## State of this provision

- [x] Written and in the repo (this file).
- [ ] Backup admin **designated** — Corey's action; nobody is named yet.
- [ ] Dashboard support for the designation record + window banner —
      build work, specced here and in `2FA-REQUIREMENTS.md`.
- [x] No live grant made by this document. None.
