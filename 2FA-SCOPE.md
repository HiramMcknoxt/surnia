# SURNIA — Two-Factor Authentication Scope (for the 1.2.4 commission)

Status: SCOPED, NOT BUILT. Decision (Vesper, on Corey's delegation,
Nov 24, 2026): 2FA does NOT go into 1.2.3 — the builder is in its
final acceptance battery, the battery's value is a fixed target, and
auth is the subsystem whose last two rushed recompositions produced
regressions (Q18's warm path, P11's flush race). It headlines the
next round instead. Nothing is deployed, so waiting costs no
exposure. Corey approved this sequencing ("safer to wait... your
call").

## The gap
A Janus human user is currently a single secret (per-user API key,
hashed at rest in users.json). The two-KEY rule adds a second PERSON
on sensitive actions; it does not stop a stolen key from
impersonating its owner everywhere else. No council round has
scoped a second factor.

## Design (free, stdlib-only, offline — fits the project's rules)
- **Factor: TOTP (RFC 6238).** HMAC-SHA1 over a 30-second time
  counter — a few dozen lines of stdlib Python (hmac, hashlib,
  struct, time). No dependency, no service, no per-user cost, works
  air-gapped. Users enroll with any authenticator app (Google
  Authenticator, Authy, 1Password — all free).
- **Enrollment ceremony:** provision.py generates a per-user TOTP
  secret at account creation, prints the otpauth:// URI once (the
  operator renders a QR out-of-band), and requires a first valid
  code before the account activates. The secret is stored in the
  users config — it must be recoverable to verify codes, so it is
  protected the way the audit key is: a separate file beside the DB,
  0600, never exported, never in the chain, never in a backup set's
  readable surface (backups carry it encrypted under the host key or
  exclude it and force re-enrollment after restore — ROUND TO
  DECIDE, with a preference for exclude + re-enroll).
- **Verification:** login = API key + current code; accept ±1 step
  of clock drift; a code once accepted cannot be replayed inside its
  window. Failed codes feed the EXISTING AUTH_FAIL throttle (and its
  R5-era fixes — no new unauthenticated chain growth).
- **Recovery:** 10 one-time recovery codes at enrollment, stored
  hashed (SHA-256) like keys; use of one chains a RECOVERY_USED
  entry and flags the account in /health until a supervisor
  acknowledges. Losing both phone and codes = supervisor re-enroll,
  two-key, chained.
- **Scope of enforcement:** all HUMAN roles (officer, supervisor,
  auditor, chain_auditor). Machine identities stay key-only by
  design and are already fenced (ingest: bridge secret + camera
  registry; partner: Ed25519 signatures; jobs: local) — the round
  must re-verify those fences rather than assume them.
- **Demo:** demo-flagged configs (the same flag that gates
  `imperator`) MAY waive TOTP so a presenter isn't fumbling a phone;
  demo users' TOTP secrets, if any, are published demo-only values.
  A non-demo config cannot waive it. The round should attack the
  flag itself: a production install must not be able to pass itself
  off as demo (the imperator boot-refusal is the model).
- **No SMS, no email codes** (cost + the no-cloud-vendor rule), no
  WebAuthn yet (it arrives naturally with the browser UI; hardware
  keys cost money per unit — TOTP is the zero-dollar path).

## Regulatory note
If ACIC's answer puts the system on Path B (a CJIS system), CJIS
Security Policy REQUIRES multi-factor / advanced authentication —
2FA then stops being hardening and becomes a compliance line item.
On Path A it remains the obvious control for a police-data system
and the council should treat it as required anyway.

## Acceptance shape (for the round that builds it)
Discriminating cases: stolen-key-only login refused; valid code
accepted once, replay refused; drift beyond ±1 refused; recovery
code single-use + chained + health-flagged; AUTH_FAIL throttle
covers code failures with no chain-flood shape; enrollment cannot
activate without a first valid code; restore from backup forces
re-enrollment (if the exclude design is chosen); demo-flag waiver
impossible on a non-demo config.
