# SURNIA Access — Gate, Dashboard, and Approval Workflow

*Set up Dec 2, 2026, on Corey's direction (19:05 CT): every working SURNIA scanner
build sits behind a per-person login; access comes only through a request Corey
approves. "If he abuses it, it's on him not me" — the record below is the
accountability trail.*

## What is gated

All working scanner builds hosted on **surnia-field-kit.pages.dev** are behind
Cloudflare Access (account `4acdd1876646650e0e0a832c61611bc0`, Access org
`tight-dust-29f7.cloudflareaccess.com`). An unauthenticated visit to any of
these returns a 302 redirect to the Access login — verified by clean fetch.

| Build | Path | Access app ID | Dashboard-managed policy ID |
|---|---|---|---|
| SURNIA Mobile (live) | `/mobile/` | `d67ce931-dee2-493e-9e0f-a030a73bf6b5` | `773e921b-3651-4135-8f75-d1823e1ae88d` |
| Kincade Demo | `/kincade/` | `bce74aab-bf0d-4159-99dc-32ea59a1c098` | `c90e0fa2-1596-428e-a966-10f2f66271c8` |
| OCR Tester | `/ocr-tester/` | `ef1d2729-a821-4cbc-9fbd-a44fd8101e10` | `3db277ae-2398-4bb7-8bf9-281d231e8499` |
| Tester builds | `/tester/` | `e2c48400-935a-4bca-9cb5-feb4af9a6472` | `95915386-32de-47ab-b050-5071cb245c6a` |
| Tester builds (Variant B) | `/app/` | `8f142e54-db67-4ad7-8aba-c18b2efef547` | `dc877969-1c31-4e21-acee-12d7973510d4` |
| Preview deployments | `*.surnia-field-kit.pages.dev` | `2ca85f2a-0e7a-4dd5-8804-34daef68e2ca` | `9b302bfa-f84e-4b38-ba15-bb7b8ad4bcf4` |

Each app also carries an owner policy (precedence 1) admitting only
coreyspangler@gmail.com, so Corey can never be locked out by a registry edit.
The field-kit root page (`/`, a links page — no scanner) stays public by design.
**Dec 2, ~9:25 p.m. CT fix:** the root page previously carried direct Muse
file-storage download links for APK builds and for the one-plate test hotlist
CSV — an ungated distribution path around the gate. Those links were removed
the same night the gate was ordered; the root page now links only the gated
builds, the access-request form, and the public repo. APKs move by
hand-delivery only.

**Sign-in methods:** Google sign-in and email one-time PIN are both enabled in
the Access org (the same pair the fifth-lady projects use). Identity is
per-person either way: the email address is the identity.

**Initial allowlist (Dec 2, 2026):** coreyspangler@gmail.com only, on every
gated path. Nobody else gets in until Corey approves them below.

## Access is per build, not global

Approval is delineated by build — a person can hold one build and not the
others (Corey, Dec 2, ~19:31 CT: "if I can give access to the live one but not
the test one versus the OCR scanner one"). The build list, used identically in
the request form, the dashboard, and the registry:

**Web builds (sign-in enforced by the Access policies above):**
- **SURNIA Mobile — live** (`/mobile/`)
- **Kincade Demo** (`/kincade/`)
- **OCR Tester** (`/ocr-tester/`)
- **Test builds** (`/tester/` and `/app/`)

**Android apps (offline, hand-delivered — no sign-in exists inside them):**
- **SURNIA Mobile — Android app**
- **Kincade Demo — Android app**
- **OCR Tester — Android app**

For the Android apps, the dashboard's grant *is* the access record: checking
one records who was given that APK build, when, and by whom (per-build
`granted_at` / `granted_by` / `revoked_at` are kept on every build, web and
APK alike). One registry shows who has what, across every build. APK grants
never touch an Access policy, and an APK-only holder does not get preview
access either — previews follow web grants only.

Each person's record is a build-by-build matrix: for every build — none /
requested / approved / revoked, with timestamps. The request form asks
"Which build(s) do you need access to?" (required, checkboxes over the same
seven builds); the answer lands on the pending record as `requested_builds`,
the dashboard pre-checks those builds in the approval card, and Corey adjusts
before approving. The audit log records build + action for every grant,
ungrant, and revocation.

## The dashboard (primary path)

**https://surnia-access.autviam.net** — behind its own owner-only Access app
(`eed9a415-4c02-4e0a-a119-3ffc4f66e1f9`); only Corey can open it. It is a real
working surface, not a mockup:

- **Pending queue** — new form requests appear here with Approve / Deny.
- **People registry** — full name, sign-in email, agency/organization,
  supervisor (the agency's authorizer chain, per the MOU model), role, the
  "why" from the request, status (pending / approved / denied / revoked),
  granted-by and granted-at, revoked-at.
- **Per-build switches** — each approved person can be granted or un-granted
  the live build, the Kincade demo, the OCR scanner, and the test builds
  independently.
- **Manual add** — Corey can add a person directly (name, email, agency,
  supervisor, role) without a form submission, for onboarding testers fast.
- **Audit log** — every approval, denial, grant change, and revocation, with
  timestamp and actor. The log is the accountability artifact; it is capped at
  the most recent 1,000 entries in the registry.

The registry lives in Cloudflare KV namespace `SURNIA_ACCESS_REGISTRY`
(`52c884205e5c4ff58b00bd0550e2c62f`), records under `person:<email>`, plus
`audit`, `sync`, and `config` keys. Worker source:
`~/workspace/noctua-1.0/access-dashboard/worker.js`.

## The flow

1. **Request.** The person fills in the **SURNIA Access Request** form
   (Google Form `1GWKtsp35lzEIrhA4zvsVF8WTHpSK5Op-udzOV8Hk34A`):
   https://docs.google.com/forms/d/e/1FAIpQLScafIIx4byNz4j24pW5S-oKkHVBxldy2cJzNhrRZ6HqSyiFIA/viewform
   Fields: full name; organization/agency and role; the email they will sign
   in with; why they need access; **which build(s) they need** (required —
   the seven builds listed above); and a required acknowledgment — access is
   personal, activity is tied to their identity, misuse is their
   responsibility. Responses land in the form's responses in Corey's Google
   account.
2. **Intake.** The sync (below) pulls new responses into the registry as
   pending requests within ~15 minutes. They appear in the dashboard queue.
3. **Decision — Corey only.** In the dashboard, Corey approves (choosing which
   builds the person gets) or denies. Denial is recorded; nothing else happens.
4. **Live.** The next sync rewrites the Access policies from the registry, and
   the person's sign-in starts working (worst case ~15 minutes after the
   decision). Revoking in the dashboard removes them the same way.

## The sync — and the one honest limitation

The dashboard Worker cannot call the Cloudflare API itself: minting a scoped
API token for it is blocked (the connector's grant lacks
`account-api-tokens.write` — HTTP 403 insufficient_scope). So:

- Dashboard actions update the KV registry immediately and mark sync pending.
- **Vesper's reconciler** — `~/workspace/noctua-1.0/access-dashboard/sync-access.mjs`,
  run by cron job `surnia-access-sync` every 15 minutes — pulls form responses
  into the registry and rewrites all six dashboard-managed Access policies to
  match it, then clears the pending flag.
- Failures are appended to `access-dashboard/sync-log.md` and reported in the
  main chat; the cron stays silent when nothing changes.

**To make dashboard changes instant:** mint a Cloudflare API token scoped to
Access apps/policies edit on this account, and set it as the Worker secret
`CF_API_TOKEN`. The Worker code already checks for it and will apply changes
live the moment it exists; the reconciler then becomes a backup. Until then,
the ≤15-minute sync cadence is the one manual-ish step, and the dashboard
banner says so plainly.

Machine access for Vesper: the Worker accepts an `X-Admin-Secret` header for
API calls (used by the reconciler and for verification). The secret value
lives only in the registry's `config` key — never print it, never put it in a
document.

## Fallback: manual policy edit (no dashboard)

If the dashboard and sync are both down, a future session can change access
directly through the Cloudflare connector (`execute`):

1. `GET /accounts/4acdd1876646650e0e0a832c61611bc0/access/apps/<app-id>/policies/<policy-id>`
   for the build in question (IDs in the table above).
2. `PUT` the same path with the policy body, its `include` array set to one
   `{"email": {"email": "<address>"}}` entry per approved address for that
   build (keep `name: "SURNIA approved users"`, `decision: "allow"`).
3. Read the policy back and confirm the address list. Also update the KV
   registry record (`person:<email>`) so the next sync doesn't undo the edit.

## The Android APKs — out of the gate's reach, on purpose

The APKs are offline by design: no INTERNET permission, no upload path. A
login cannot be enforced inside them — there is nothing to sign in *to*.
Their gate is hand-delivery, which is already Corey's practice: he installs
them on a device himself or hands them to a named person. Since Dec 2 those
hand-outs are recorded as grants in the dashboard (see "Access is per build"
above), so the distribution record lives in the same registry as the web
grants instead of in anyone's memory.

**Flagged tension, not silently resolved:** Corey's standing note (Dec 3,
~01:05 CT) says ALL working versions including the APKs "must require a Google
login." The Dec 2 task brief scoped the APKs out for the technical reason
above. If Corey wants the APKs covered anyway, the honest options are
(a) keep hand-delivery as the APK gate (current state), or (b) a different
distribution model for the APKs (e.g. Play Store closed tracks, which do
enforce per-account access) — his call, not made here.

## Verification (Dec 2, 2026)

- Clean unauthenticated fetches of `/mobile/`, `/kincade/`, `/ocr-tester/`,
  `/tester/`, `/app/` all return 302 → Access login.
- End-to-end loop proven with Corey's own alternate address
  (hirammcknoxt@gmail.com): added via the dashboard API with a live-only
  grant → sync → API read-back showed it in the live policy only → revoked →
  sync → all six policies read back Corey-only. Test records were then
  removed from the registry; their audit entries remain.
- The form loads publicly (HTTP 200) with the specified fields and the
  required acknowledgment.
- Final state: every gated path admits coreyspangler@gmail.com and no one
  else.
- **Per-build delineation (Dec 2, later the same evening):** the test
  identity was re-added with an OCR-only web grant plus a SURNIA Mobile
  Android hand-out record. After sync, policy read-back showed the address
  in the OCR policy only — live, demo, and both test policies stayed
  Corey-only (previews admitted it on the strength of the web grant; the APK
  record alone would not have). Revocation cleared all seven build grants
  with per-build timestamps, and a final read-back showed every policy
  Corey-only again. The test record was deleted; its audit entries remain.
