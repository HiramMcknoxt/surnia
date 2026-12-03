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
| Front Door (portal) | `/portal/` | `1aeb5a03-7e2f-4cc1-b308-d5853fd3c4f9` | `2335800d-3bec-423f-b44f-294ffc623a95` |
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
- **Front Door — portal page** (`/portal/`) — the single link that is shared;
  see "The front door" below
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
eight builds); the answer lands on the pending record as `requested_builds`,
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
  the front door, the live build, the Kincade demo, the OCR scanner, and the
  test builds independently.
- **Manual add** — Corey can add a person directly (name, email, agency,
  supervisor, role) without a form submission, for onboarding testers fast.
- **Audit log** — every approval, denial, grant change, and revocation, with
  timestamp and actor. The log is the accountability artifact; it is capped at
  the most recent 1,000 entries in the registry.

The registry lives in Cloudflare KV namespace `SURNIA_ACCESS_REGISTRY`
(`52c884205e5c4ff58b00bd0550e2c62f`), records under `person:<email>`, plus
`audit`, `sync`, and `config` keys. Worker source:
`~/workspace/noctua-1.0/access-dashboard/worker.js`.

## The front door (added Dec 2, 2026, late evening)

**https://surnia-field-kit.pages.dev/portal/** is the one link that gets
shared — with Ben, with friends, with officials. It is its own gated build
(grant key **`portal`** in the registry, the dashboard, and the request
form) with its own Access app and dashboard-managed policy (table above),
so Corey grants and revokes the door itself like any other build, and the
owner protection is the same: the sync keeps Corey in every policy, so he
cannot lock himself out.

Behind the sign-in, the page carries:

- **The repo** — a card linking github.com/HiramMcknoxt/surnia, described
  as what it is: the live, current project record. The page links out to
  the repo rather than embedding a snapshot, so the section cannot go
  stale.
- **The HTML tester** — the `/ocr-tester/` build (type in a target plate,
  watch the reads), first and labeled "tester," plus cards for the other
  gated builds. Those builds keep their own gates; the door is a front
  door, not a replacement gate.
- **The APK tester** — the OCR Tester Android app, downloadable from
  behind the gate. The APK is 43.4 MB, over the 25 MB Pages file limit,
  so it is stored on the host as five chunks under `/portal/chunks/`
  (all behind the same Access app) and the page assembles it in the
  browser, verifies its SHA-256
  (`36ea1a0155f7620df77d2d0753753100b427c148476619494bbdf5b7896939e9`),
  and only then saves it as `surnia-ocr-tester.apk`. The disclaimer sits
  in plain sight directly above the download button, in the terms Corey
  set: the APKs run offline by design and cannot enforce a sign-in once
  downloaded, so access is personal, non-transferable, and misuse is the
  holder's responsibility — the canonical consent text from
  `TESTER-CONSENT.md`, quoted on the page with the four-point
  acknowledgment in full.
- **The feedback route** — the feedback form and feedback@autviam.net.

Pointers updated the same night: the Stoic tester page's calls to action
now open the front door and name it the single link to share; the
friends-testing Space leads with it; the field-kit root page carries a
front-door card. (The Stoic page's old "Android apps are published as
releases on the repository" button was removed in the same pass — no
releases exist on the repo, and the sentence advertised an ungated
download path that was never real.)

**Verified at build time:** clean unauthenticated fetches of `/portal/`
and of an APK chunk URL both return 302 to the Access login (the portal
app's audience), `/mobile/` still 302s, the root page still returns 200,
and the sync reconciles the portal policy with the other six (seven
dashboard-managed policies in total).

## The flow

1. **Request.** The person fills in the **SURNIA Access Request** form
   (Google Form `1GWKtsp35lzEIrhA4zvsVF8WTHpSK5Op-udzOV8Hk34A`):
   https://docs.google.com/forms/d/e/1FAIpQLScafIIx4byNz4j24pW5S-oKkHVBxldy2cJzNhrRZ6HqSyiFIA/viewform
   Fields: full name; organization/agency and role; the email they will sign
   in with; why they need access; **which build(s) they need** (required —
   the eight builds listed above, Front Door included); and a required
   acknowledgment carrying the canonical tester consent (all four points:
   personal and non-transferable; activity tied to identity, misuse the
   tester's responsibility; test plates only — own or authorized, never
   hotlist data; shared data used only to improve SURNIA and never
   published). The canonical text lives in `TESTER-CONSENT.md` at the repo
   root and is quoted verbatim in `FEEDBACK.md`, on the friends-testing
   Space, and beside the front door's APK download. Responses land in the
   form's responses in Corey's Google account.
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
  into the registry and rewrites all seven dashboard-managed Access policies to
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

## Backup access / break-glass

The gate's one structural risk is that it has exactly one administrator.
The provision for it — what happens if Corey's phone dies mid-patrol, how a
designated backup admin would be activated, what they can and cannot do,
how the window closes, and the recovery path back to Corey-only — is
written in full in
[`access-dashboard/BACKUP-ACCESS.md`](access-dashboard/BACKUP-ACCESS.md).
The short form: patrols in the field never depend on the dashboard (passes
already issued stay valid); a lost phone suspends only administration;
Corey's identity is his sign-in, not his handset, so a replacement device
restores him in full; and a backup, if Corey ever names one, holds **no
standing access** — activation is the god-mode transfer from
`access-dashboard/2FA-REQUIREMENTS.md` used temporarily (14-day maximum,
auto-reversing, fully audit-logged). **As of this writing nobody is
designated and no backup grant exists.** The provision is paper until
Corey names a person.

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

## Sync runner — systemd migration attempted and REJECTED (Dec 2, 2026, ~21:45–21:55 CT)

Corey approved moving the sync off the agent cron (`surnia-access-sync`, every
15 min) onto a systemd timer so the per-run approval cards would stop (the
Cloudflare `execute` method is not preapprovable). It does not work, and the
cron was left exactly as it was — do not re-attempt without a new fact:

- The sync script's two CLIs (`/opt/hatch/bin/hatch_gws_cli`,
  `/opt/hatch/bin/cloudflare`) only complete inside an agent session context.
- Evidence: the identical `hatch_gws_cli forms forms get` call returns in
  ~1.7 s from an agent shell, and also succeeds from a detached (setsid)
  process that inherits the full agent environment. Under systemd (PID 1,
  clean environment + the /run/hatch daemon socket paths), the same call
  blocks indefinitely reading a unix socket — probe 1 (no proxy env) was
  stopped manually after ~3.3 min; probe 2 (full proxy + cert env added,
  TimeoutStartSec=90) was killed by the timeout, Result=timeout. The missing
  ingredient is the live agent-session identity, which a static unit file
  cannot legitimately supply.
- The test units (`surnia-access-sync.service`/`.timer`, `surnia-probe2`)
  were removed and the daemon reloaded; the agent cron remains the runner,
  enabled and healthy. The approval cards are the cost of the agent layer;
  the alternative would need a platform change, not a unit file.
