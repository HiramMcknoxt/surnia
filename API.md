# SURNIA — Public Interface Documentation

Document version 1 — December 11, 2026.
Applies to the formats and protocols as implemented in the public source
tree on this date. SURNIA is free software under the GNU Affero General
Public License v3 (AGPLv3); the code is the authority, and this document
describes it.

## 1. Purpose, scope, and maturity

This document exists so that the people who have to judge this system —
agency IT staff, city attorneys, auditors, accreditation reviewers, and
the council members and citizens who answer for it — can see exactly how
its parts identify themselves, exchange data, and prove what they did,
without taking anyone's word for it.

SURNIA is a working prototype built in the open, not a finished product.
Every interface below carries a status label, and the labels mean
specific things:

- **BUILT** — implemented in the source tree.
- **BUILT — PROVEN LOCALLY** — implemented, and exercised end-to-end by an
  automated proof on a scratch deployment with test keys. "Locally"
  means exactly that: the proof ran on one machine, not in the field.
- **BUILT — TEST BUILD** — implemented and covered by the automated test
  suite, shipped so far in a test build of the app rather than the
  production build.
- **SPECIFIED** — written in the project's interface specification and
  part of the design the components are built to. This document does not
  certify line-by-line conformance of a running build.
- **DESIGNED — NOT BUILT** — the design is recorded; no code does this
  yet.
- **NOT BUILT** — does not exist, in some cases deliberately.

"Documented" claims only this: the formats and rules below are the ones
the code implements or the specification states, and where the two
differ, this document says so. Nothing here is a claim of certification,
compliance, or fitness for any particular deployment. Any agency
considering use should vet the code and these interfaces itself — that
is what they are published for.

One deployment fact colors everything below: the hub deployment that
exists today carries demonstration data only. Until a real agency
deployment exists, every plate list in every part of this system is a
**demo hotlist**, and is labeled that way in the software.

## 2. Glossary

Plain-language definitions for readers who do not work in police IT.

- **ALPR** — automated license plate recognition: a camera and software
  that read plate text from vehicles and check it against a list.
- **Hotlist** — the list of plates an agency is looking for (stolen
  vehicles, warrants, agency-defined alerts). In SURNIA today, always a
  demo hotlist (see §1).
- **CAD (computer-aided dispatch)** — the dispatch center's system: it
  logs calls for service, which units are sent, and what they did.
- **RMS (records management system)** — the agency's system of record
  for reports, cases, and evidence paperwork.
- **CJIS** — the FBI's Criminal Justice Information Services security
  policy framework. Systems that handle certain criminal-justice data
  must meet its requirements; whether SURNIA deployments fall under it
  depends on the data path an agency chooses (see §7.4).
- **Ed25519** — the digital-signature algorithm used throughout SURNIA.
  Whoever holds a private key can sign; anyone with the matching public
  key can verify the signature and detect any alteration.
- **Rete** — one agency's private SURNIA network: its phones, hubs, and
  console, and the data they exchange. Each agency has its own.
- **Hub** — the authoritative store of a rete: a folder of signed files
  on a machine the agency controls. Exactly one per deployment.
- **Station** — the hub in its role as the sync and issuance authority:
  it enrolls field hubs, serves the current hotlist, and is the only
  issuer of new hotlist versions.
- **Field hub** — a relay and collection point nearer the work (for
  example at a substation or in a vehicle) that syncs with the station.
- **Scanner** — a phone or fixed node running the SURNIA app in the
  scanning role.
- **Grant** — a signed, expiring permission file. A device with no valid
  grant does not operate.
- **Batch** — a signed bundle of plate reads a device sends to the hub.

## 3. System overview

### 3.1 Components

- **Scanner app (Android)** — reads plates on-device and checks them
  against the agency's own hotlist. Exact matches alert; look-alikes do
  not. One app carries the roles inside it: a device declares a role at
  setup — scanner, field hub, or console — and a scanner declares
  stationary or mobile. The app's screens are Patrol (scanning), Janus
  (console), Koinon (the forge utility that creates and connects retes),
  and Acta (reporting). *Status: BUILT; field-proven in the pilot
  deployment, including live plate reads on patrol footage.*
- **Hub folder** — the rete's authoritative store, and deliberately not
  a database: a folder of immutable signed batch files, a device
  registry, a versioned hotlist, signed ingestion receipts, and
  consolidated read/hit views produced from the folder's contents by a
  deterministic consolidator program. Any copy of the folder can produce
  the views; only the marked hub copy can mint hotlist versions or hold
  the receipt-signing key. *Status: BUILT — PROVEN LOCALLY.*
- **Station sync service** — a small program that lets enrolled field
  hubs authenticate to the station and exchange batches and the hotlist
  over a direct connection (§5). *Status: BUILT — PROVEN LOCALLY.*
- **Janus console** — the operator console: hits, units, maps, review,
  running on the agency's own machines. Its HTTP interface is specified
  in §7.3. *Status: BUILT and demonstrated; the API surface in §7.3 is
  SPECIFIED.*
- **Acta** — the reporting system, in the same app and on the hub:
  officers dictate reports (transcribed on-device), witnesses submit
  statements through a token link served by the agency's own hub, and
  cases move Draft → Supervisor Review → Records Review → Final. Only
  Final cases export. *Status: BUILT, with a full test suite; hardware
  playtest is the next gate.*

### 3.2 Data flow

```
                 agency (deployment) key — signs grants, held by issuer
                              |
        provisioning          v
  [forge / issuer] ---- bundle or grant file ----> [scanner phones]
                                                        |  reads
                                                        v
                              signed read batches (files, §6.1)
                                                        |
              +--------------------+--------------------+
              v                                         v
     [field hub] --- sync protocol (§5) ---> [station: the hub folder]
                                                        |
                                              consolidator (deterministic)
                                                        |
                              reads view / hits view / summary / receipts
                                                        |
                                                 [Janus console]

  hotlist:  station mints a new version (only issuer)
            -> field hubs obtain it in a sync session
            -> phones load signed list files (§6.3)
```

Reads flow up as signed batches. The hotlist flows down from its single
issuer. Nothing flows to any vendor: there is no vendor in the diagram.

### 3.3 Trust model

- **The agency owns its data end to end** — the devices, the hub, the
  keys, and the decision to share. There is no vendor cloud and no third
  party performing any part of the function.
- **Keys gate everything.** A scanner operates only while it holds a
  valid, unexpired grant signed by the deployment's agency key (§4). A
  field hub syncs only while it is enrolled, holds a hub grant, and
  proves possession of its enrolled key (§5).
- **Sharing is per-link and revocable.** One rete's connection to
  another agency's rete is a separate, explicit choice, severable by
  either side at any time. No mechanism in this system can compel an
  agency to share or to reconnect (see §8.2).
- **Designed not to store.** The default posture is hotlist-only
  operation. Storage of reads is an option an agency chooses with its
  eyes open; what the built pieces actually retain is stated where it
  happens (§6.1 for the phone queue, §6.2 for the hub).

## 4. Provisioning and identity

*Status: BUILT (two-step grant load, fielded). Provisioning bundle:
BUILT — TEST BUILD. Forge key vault: BUILT — TEST BUILD.*

### 4.1 The three keys

Three distinct Ed25519 keypairs appear in a deployment. They are not
interchangeable, and no private key of any of them is ever carried by a
device it does not belong to.

| Key | Held by | Signs | Public half |
|---|---|---|---|
| Agency (deployment) key | The issuing authority only | Access grants (§4.2) | Pinned on every device at provisioning |
| Device return key | Each scanner, generated on-device | That device's read batches (§6.1) | Registered in the hub's device registry (§6.4) |
| Hub ingestion key | The hub operator's tooling only | Ingestion receipts (§6.5) | Published in the hub's identity file (§6.4) |

A fourth keypair, a field hub's own, appears in §5.

The agency private seed never ships on a scanner. On the device that
forges a rete, the seed is sealed by the forge key vault: encrypted with
AES-GCM under a key held in the Android Keystore, stored only as
ciphertext, with no plaintext export path. A vault that cannot be
decrypted produces a visible error; it is never silently replaced,
because replacing the agency key orphans every grant it ever signed.

### 4.2 The access grant

A grant is a JSON document:

| Field | Value |
|---|---|
| `format` | `"surnia-access-grant"` |
| `version` | `1` |
| `unit` | The unit id the grant was issued to |
| `expires` | ISO-8601 instant; the grant is valid only while this is still ahead |
| `role` | Present on hub grants only: `"hub"` (see the note below) |
| `sig_b64` | Base64 Ed25519 signature by the agency key |

The signed payload is exactly the UTF-8 string
`surnia-access-grant\n<unit>\n<expires>` — the format constant, the unit,
and the expiry, newline-joined. Nothing else is covered by the
signature.

**Note on `role`, stated plainly:** the `role` field is *not* covered by
the signature. It is a label the station checks in addition to — never
instead of — the registry entry's role and the challenge signature in
§5.2. A grant with a forged role label gains nothing: authorization
rests on the combination, not on the label.

Verification, performed by the device at every launch (the stored grant
is a cached pass, not a permanent unlock):

1. The document parses and its `format` is `surnia-access-grant`.
2. `unit` and `expires` are present and the expiry parses as an instant.
3. The signature verifies against the agency public key pinned on the
   device.
4. The expiry is strictly in the future. A grant whose expiry equals the
   current instant is expired.

Any failure refuses operation and changes nothing on the device. No
device can mint a grant: the private key is not on it.

**Revocation reality, stated plainly:** there is no remote kill switch
for a scanner's grant. A grant ends at its expiry, and issuers should
set lifetimes accordingly. (Field hubs are different: their registry
entry can be disabled with immediate effect everywhere — §5.4.)

### 4.3 Pinning

At provisioning, the agency public key is pinned into a dedicated slot
on the device. That slot is written only by the provisioning path; the
app's demo-mode key occupies a separate slot and cannot overwrite it,
and verification consults the demo slot only while demo mode is on.
A device with no pinned key refuses every grant and every delivered
list.

### 4.4 The provisioning bundle

Provisioning a phone takes two artifacts — the agency public key and
the unit's grant. A bundle carries both in one file:

| Field | Value |
|---|---|
| `format` | `"surnia-provisioning-bundle"` |
| `version` | `1` |
| `agency_key_b64` | Base64 agency public key; must decode to exactly 32 bytes |
| `grant` | The exact grant JSON text, as issued |

The bundle adds no second cryptographic path: on load, the grant is
verified by the ordinary grant verification (§4.2) against the key in
the same file. A bundle is refused — and yields no grant — if the
version is not 1, if the key is malformed, or if the grant fails
verification against the bundled key (wrong key, tampered, expired).
If the device is already pinned to a *different* agency key, a bundle
naming another key is refused: re-pinning is a deliberate provisioning
ceremony, not a side effect of loading a grant. On success the key is
pinned and the grant stored in the same load. The two-step path (pin
the key, then load a grant file) is unchanged and keeps working.

### 4.5 Device return keys and registration

Each scanner generates its own return keypair on-device on first use.
The private seed never leaves the device. The public key is displayed
in the app's settings for registration in the hub's device registry
(§6.4); a batch signed by an unregistered key is rejected at the hub.

Stated plainly: registration of phone return keys is a **manual step**
in the current build — an operator copies the displayed public key into
the registry. There is no automated enrollment ceremony for scanner
return keys yet. (Field hubs, which are fewer and fixed, have one: §5.1.)

## 5. Hub sync protocol

*Status: BUILT — PROVEN LOCALLY. The automated proof ran the full
exchange — enrollment, authentication, exactly-once sync, hotlist
service, wrong-key refusal, revocation, tamper rejection — against a
scratch station with a test agency key, over a loopback connection. It
has not yet run over a live cellular link or a private network tunnel;
the protocol is plain TCP and rides any TCP path, but that run is still
owed.*

### 5.1 Field-hub enrollment

Enrollment happens once, at the station, using the station-side
enrollment tool:

1. The tool refuses to run against any folder that is not the marked
   hub (the station). Enrollment never happens on a mirror.
2. It refuses a unit id that is already registered. Enrollment never
   overwrites an existing identity.
3. It generates the hub's Ed25519 keypair, adds a registry entry with
   `role: "hub"` and `disabled: false`, and issues a hub-role grant
   (§4.2) signed by the agency key. Default grant lifetime is 365 days
   unless the operator specifies an expiry.
4. The hub's private seed is written **only** to the hub's own
   credential file (file mode 0600 in this build), together with the
   grant file, in a directory the operator carries to the hub device.
   The station keeps only the public key.

The hub credential file is a JSON document:
`format: "surnia-hub-credential"`, `version: 1`, `unit_id`, `name`,
`seed_b64`, `public_key_b64`. Its limits are stated in §6.6/§9: in this
build the seed is a file, not an OS keystore entry.

### 5.2 Authentication handshake

Transport as built: TCP, one JSON object per line, UTF-8. There is no
password. The exchange:

| Step | Sender | Message |
|---|---|---|
| 1 | Hub | `{"op": "hello", "unit_id": "<unit>"}` |
| 2 | Station | `{"op": "challenge", "nonce_b64": "<32 random bytes, Base64>", "station": "<hub name>", "station_time": "<ISO instant>"}` |
| 3 | Hub | `{"op": "auth", "unit_id": "<unit>", "grant": {…}, "sig_b64": "<signature>"}` |
| 4 | Station | `{"op": "auth_ok", "unit_id": "…", "hotlist_version": <n>}` — or `{"op": "auth_failed", "reason": "…"}` and the connection closes |

The hub's step-3 signature is Ed25519, by the hub's private key, over
the UTF-8 string `surnia-hub-sync-auth\n<unit_id>\n<nonce_b64>`, using
the nonce from step 2 of *this* connection.

The station opens a session only when **all** of the following hold,
checked in an order that fails closed:

1. The unit is in the station's device registry.
2. Its registry entry is not disabled.
3. Its registry entry's role is `hub`.
4. The presented grant's `unit` matches the authenticating unit.
5. The presented grant's `role` is `hub`.
6. The grant verifies against the agency public key, including expiry
   (§4.2, plus a version check: the station rejects any grant version
   other than 1).
7. The challenge signature verifies against the registry public key
   for that unit.

A grant alone, or a key alone, is never enough.

### 5.3 The sync session

One session is one sync round; the connection then closes. Within a
session:

| Op | Direction | Result |
|---|---|---|
| `push_batch` | Hub → station, `{"op": "push_batch", "batch": "<batch JSON text>"}` | `{"op": "batch_result", "status": "accepted" \| "duplicate" \| "rejected", "reason": "…"}` |
| `pull_hotlist` | Hub → station | `{"op": "hotlist", "version": <n>, "hotlist": {…}}` |
| `bye` | Hub → station | Connection closes (disconnecting without it is equivalent) |

Batch handling at the station:

- A batch whose `unit_id` does not match the authenticated session unit
  is rejected outright.
- The batch is verified in full (§6.1) against the registry key.
- A verified batch is written to the hub's inbox under
  `<unit_id>-<batch_id>.json`. If that file already holds byte-identical
  content, the answer is `duplicate` — this is the exactly-once
  mechanism at the session level. If a *different* batch already
  carries the same batch id, the new one is rejected.
- The station then runs consolidation (§6.2), so an accepted batch is
  reflected in the station's views before the session's result is
  final.

Hotlist service: the design rule is that the station pushes the
hotlist down the chain — the station is the single issuer, and hubs and
phones carry the newest version they have seen and never mint one. As
built, the station announces its current hotlist version in `auth_ok`
and serves the full current document on `pull_hotlist` within the
session. A persistent, station-initiated push connection is DESIGNED —
NOT BUILT (see also §9).

**Current-build limitation, stated plainly:** in a sync session the
station accepts only batches signed by the authenticated hub's own key
under the hub's own unit id — in this build a field hub submits batches
under its own identity. End-to-end relay, in which a hub forwards a
scanner's original signed batch untouched and the station verifies the
scanner's signature, is the design (RETE concept) and is NOT BUILT.

### 5.4 Revocation

Setting `disabled: true` on a registry entry — one edit at the station
— revokes that unit at every checkpoint:

- the sync handshake refuses it (§5.2, check 2);
- the sync session refuses its batches;
- the consolidator rejects any batch from it that reaches the inbox by
  any other path (for example a folder mirror), unread, with the
  rejection and its reason recorded in the consolidation summary.

Re-enabling is the same edit in reverse. Revocation does not delete
history: batches the unit submitted while enabled remain in the record,
exactly as consolidated.

## 6. Data formats

### 6.1 The read batch — `surnia-reads-batch` v1

*Status: BUILT — PROVEN LOCALLY (hub side); the app is the reference
implementation and the hub-side verifier is its byte-compatible mirror.*

A batch is a JSON document:

| Field | Value |
|---|---|
| `format` | `"surnia-reads-batch"` |
| `version` | `1` |
| `unit_id` | Signing unit's id |
| `batch_id` | UUID assigned by the sender |
| `sent_at` | ISO-8601 instant the batch was built |
| `reads` | Array of read records (below), in canonical order |
| `stills` | Object mapping `event_id` → Base64 JPEG plate-crop still, for reads that produced one; may be empty |
| `sha256` | Hex SHA-256 of the canonical reads array (below) |
| `sig_b64` | Base64 Ed25519 signature by the unit's return key |

The signed payload is the UTF-8 string
`surnia-reads-batch\n<unit_id>\n<batch_id>\n<sent_at>\n<sha256>`.

**Canonical form.** The digest is computed over the reads array
serialized as: records sorted by `event_id`; each record's keys in the
canonical order of the table below; JSON serialization matching the
app's (org.json) output. Verification recomputes the digest from the
received records and compares it to the `sha256` field before checking
the signature — a batch whose reads were altered after signing fails
the digest comparison and is rejected; a batch from an unregistered
unit, a disabled unit, or with a signature that does not verify is
rejected likewise, with the reason recorded.

**Read record fields** (canonical order):

| Field | Type | Meaning |
|---|---|---|
| `plate` | string | Canonical plate text as read |
| `plate_raw` | string | Plate text before canonicalization |
| `state` | string \| null | Issuing state as read, when read |
| `conf` | number | OCR confidence |
| `cam` | string | Camera/sensor label on the unit |
| `sensor_class` | string | Sensor class (the app writes `"mobile"`; the format carries the value through) |
| `unit_id` | string | Unit that made the read |
| `ts` | string | Read instant (device clock), ISO-8601 |
| `cam_ts` | string | Camera instant, ISO-8601 |
| `gps_ts` | string \| null | GPS instant when a genuine fix exists, else null |
| `skew_s` | integer \| null | Device-clock minus GPS time, whole seconds, when a fix exists; null when there is none — never a fabricated zero |
| `event_id` | string | UUID; the read's identity for deduplication and correction |
| `phase` | string | Pipeline phase (the app writes `"capture"`) |
| `hit` | boolean | Whether the read matched the list in force |
| `hit_reason` | string \| null | Why it matched, when it did |
| `list_ref` | string \| null | The list (name and version) matched against, when it hit |
| `corrects` | string (optional) | The `event_id` this record corrects (§6.2) |

**On-device queue.** Before delivery, batches wait in an on-device
outbox governed by drains-or-deletes: an entry leaves the queue only on
acknowledgment, or when the retention cap deletes it unsent. The cap in
the current build is 14 days. Delivery from phones to a hub today is by
batch file (folder sync or operator carry) and by field-hub session
(§5.3); see §7.2 for the HTTPS sender and its status.

### 6.2 Consolidation semantics

*Status: BUILT — PROVEN LOCALLY.*

The consolidator runs on any copy of the hub folder and folds every
batch in the inbox into the views. Its rules are the rete's data rules,
implemented as written:

1. **Records are immutable.** Inbox batch files are never edited. The
   consolidator only reads them.
2. **Merge is union.** A read whose `event_id` has not been seen is
   kept; duplicates by `event_id` are dropped. Simultaneous arrivals
   cannot conflict, because nothing is ever overwritten.
3. **Corrections are new records.** A record carrying `corrects`
   supersedes the referenced record *in the hits view only*; the view
   entry is annotated with the chain it supersedes (`_view.supersedes`).
   All raw records are kept.
4. **Exactly once.** A batch that arrives twice — by re-push, by relay
   filename, by mirror — contributes its reads once.
5. **Deterministic output.** The views are a pure function of the
   folder's contents: re-running the consolidator on unchanged inputs
   produces byte-identical output (proven). Anyone with a copy of the
   folder can re-run it and check the views they were given.

Outputs, in the hub folder:

| File | Contents |
|---|---|
| `hits/reads.jsonl` | Every unique verified read, ordered by timestamp then `event_id` |
| `hits/hits.jsonl` | Hit records only, corrections applied and annotated |
| `hits/summary.json` | The consolidation summary (§6.5) |
| `receipts/<batch_id>.json` | One signed receipt per verified batch (§6.5) |
| `devices/devices.json` | Registry, with `last_seen` advanced from batch timestamps |

The registry's `last_seen` for a unit advances to the newest `sent_at`
among its verified batches — a fact taken from the inputs, not from a
wall clock, so determinism holds.

Retention on the hub is the operating agency's policy, executed by the
operator: the consolidator itself deletes nothing. The retention
enforcement that exists in code today is the phone outbox cap (§6.1)
and the console posture specified in §7.3.

### 6.3 The hotlist

*Status: BUILT — PROVEN LOCALLY (hub document and minting rule);
signed-envelope delivery to phones BUILT.*

**At the hub**, the canonical hotlist is a JSON document:

| Field | Value |
|---|---|
| `format` | `"surnia-hotlist"` |
| `version` | Integer version of the list itself — 1 at first issue, incremented by exactly 1 at each minting. (This is the list's version, distinct from a format version.) |
| `issued_by` | `"Hub"` |
| `entries` | Array of entry objects |

Entry objects are carried opaquely by the hub tooling; the fields the
current tooling uses are `plate`, `state`, `reason`, `reference`, and
`expires`, and demo seed data additionally carries `vehicle` and
`name`.

**Single-issuer rule.** Only the marked hub copy may mint a new hotlist
version. The minting operation checks for the hub marker file and
refuses — in writing, changing nothing — on any other copy. Field
consoles and mirrors carry and relay the highest version they have
seen; they never mint.

**On the phone**, a list is a delimited text file (CSV or TSV, optional
header) with columns, by header name or position: `plate`, `state`,
`reason`, `reference`, `expires`. Malformed rows are counted and
skipped, never fatal to the load. Expired entries load but never match.

**Delivery to phones is signed.** A radio- or file-delivered list
arrives in an envelope:

| Field | Value |
|---|---|
| `format` | `"surnia-list-envelope"` |
| `version` | `1` (any other version is refused) |
| `source` | Claimed source label |
| `list_b64` | Base64 of the exact list-file bytes |
| `sig_b64` | Base64 Ed25519 signature over the exact list bytes, by the agency key |

The phone verifies the signature against its pinned agency key before
accepting anything. Unsigned, tampered, wrong-key, malformed, or
wrong-version deliveries are refused, logged, and the previously loaded
list stays in force — nothing partially loads.

### 6.4 The device registry and the hub identity file

*Status: BUILT — PROVEN LOCALLY.*

`devices/devices.json`:

| Field | Value |
|---|---|
| `format` | `"surnia-device-registry"` |
| `version` | `1` |
| `devices` | Array of device entries |

Device entry fields:

| Field | Present on | Meaning |
|---|---|---|
| `name` | all | Human-readable device name |
| `unit_id` | all | The unit's identity string |
| `key_id` | all | Hex SHA-256 of the unit's Base64 public key string |
| `pubkey_b64` | all | Base64 Ed25519 public key (32 raw bytes) |
| `last_seen` | all | Newest verified batch `sent_at` for the unit, or null |
| `role` | hub enrollments | `"hub"` |
| `disabled` | hub enrollments | Revocation flag (§5.4); the consolidator treats a missing flag as not disabled |
| `enrolled_at` | hub enrollments | ISO instant of enrollment |

`hub.json` — the hub's identity file:

| Field | Value |
|---|---|
| `format` | `"surnia-rete-hub"` |
| `version` | `1` |
| `name` | Hub name (also the `station` name in the §5.2 challenge) |
| `role` | `"Hub"` |
| `ingestion_pubkey_b64` | Base64 public half of the hub ingestion key — the key receipt signatures (§6.5) verify against |

### 6.5 Receipts and the consolidation summary

*Status: BUILT — PROVEN LOCALLY.*

For each verified batch, the hub may mint an ingestion receipt:

| Field | Value |
|---|---|
| `format` | `"surnia-ingestion-receipt"` |
| `version` | `1` |
| `batch_id` | The batch received |
| `bundle_sha256` | The batch's reads digest (its `sha256` field) |
| `acked` | The batch's `event_id`s, sorted |
| `server_timestamp` | Hub clock instant of minting |
| `hub` | Hub name |
| `sig_b64` | Base64 Ed25519 signature by the hub ingestion key, over `surnia-ingestion-receipt\n<batch_id>\n<bundle_sha256>\n<server_timestamp>` |

A receipt is minted **once** per batch and never rewritten; a repeat
arrival of the same batch is answered by the receipt that already
exists. Receipts are signed only on a copy whose operator supplies the
hub ingestion key — a field console or mirror consolidates the same
views without minting receipts, and the summary records receipt state
as present or absent accordingly. The receipt is the hub's signed
acknowledgment; on the phone side, it is the only artifact whose
presentation authorizes wiping the corresponding queued reads (the
drains-or-deletes rule, §6.1).

`hits/summary.json`:

| Field | Value |
|---|---|
| `format` | `"surnia-hub-summary"` |
| `version` | `1` |
| `inputs_fingerprint` | Hex SHA-256 over the per-file fingerprint lines (`<filename>:<sha256 of file bytes>`) of every inbox batch file — binds the views to an exact set of inputs |
| `batch_files`, `batches_verified`, `batches_rejected` | Counts |
| `reads_in_batches`, `reads_unique`, `reads_duplicates_dropped` | Counts |
| `hits_in_view` | Count |
| `hotlist_version` | The hub's current hotlist version |
| `batches` | One row per batch file: file name, status (`verified` / `rejected`), the reason for any rejection, batch and unit ids, digest, read counts, duplicate flag, receipt state |

### 6.6 Security properties — and their limits

What the signatures in this system do:

- **Authenticate origin.** A batch, grant, or receipt verifies only
  against the registered/pinned public key of its claimed signer.
- **Detect alteration.** Any change to a batch's reads after signing
  breaks its digest and its signature; altered batches are rejected,
  and the rejection is recorded.
- **Bind identity to enrollment.** Hub sessions require registry entry,
  grant, and live proof of key possession together (§5.2).

What they do not do — the limits, stated plainly:

- **Signatures are not encryption.** Batch contents — plate reads and
  stills — are readable by anyone who holds the file. The sync protocol
  (§5) runs over plain TCP and adds no transport encryption of its own:
  on a real deployment it must run behind an encrypted path (a private
  network tunnel or a TLS wrapper). The signatures authenticate the
  hub; they do not make the channel private. *The proof deployment ran
  on loopback only.*
- **The hub credential is a file.** In the current build a field hub's
  private seed sits in a file (mode 0600), standing in for on-device
  secure storage. On a production hub device the seed belongs in the OS
  keystore; that build is not this one. (The forge vault on the issuing
  phone, §4.1, does seal its seed in the Android Keystore.)
- **Sessions are one round.** A sync session is a single connect,
  authenticate, exchange, close. There is no persistent always-on link
  and no automatic reconnect in this build.
- **Grant revocation for scanners is expiry only.** See §4.2.
- **The grant `role` field is unsigned.** See §4.2; the station's
  registry check is what makes this safe in the sync protocol, and any
  future consumer of grants must do the same.
- **Timestamps are device claims.** Reads carry the reading device's
  clock; `skew_s` records the device-versus-GPS delta when a fix
  exists, and is null — never zero-filled — when it does not. The hub
  orders by the timestamps as recorded; it does not independently
  establish when a read occurred.
- **The hub-side Ed25519 implementation is reference code.** The hub
  folder's cryptography is a standard-library-only Python
  implementation of RFC 8032, cross-checked byte-for-byte against
  OpenSSL and the RFC test vectors. It is correct; it is not fast, and
  it is not a certified cryptographic module. The app uses Bouncy
  Castle's Ed25519.

## 7. Interchange and replaceability

SURNIA's purpose is to **replace** the vendor stack, not to integrate
into it. The interfaces in this section exist for three reasons, and
only those:

1. **Transition.** An agency adopting SURNIA still runs other systems
   while it migrates. The export points below let the agency hand data
   *it owns* into whatever it still runs, for exactly as long as it
   still runs it.
2. **Replacement modules.** Anyone — the agency, another agency, an
   outside builder — can build a module that speaks these documented
   formats and take over a job SURNIA does today, including a future
   open bridge to a dispatch-side system. The spec is public so the
   module does not need SURNIA's permission.
3. **No lock-in, in either direction.** The same formats that let data
   out of a vendor's system at adoption let data out of SURNIA at any
   time. An agency can swap out SURNIA's own components — the
   consolidator, the console, the hub service — for anything that reads
   and writes the same signed files. If an agency can only leave by
   asking, it has not left vendor lock-in; it has only changed vendors.

### 7.1 What can be built against today

| Surface | Status | What it gives a builder |
|---|---|---|
| Read batch format (§6.1) | BUILT — PROVEN LOCALLY | Any sensor or bridge can produce signed batches the hub accepts, from any language that can do Ed25519 and SHA-256 |
| Hub folder contract (§6.2, §6.4, §6.5) | BUILT — PROVEN LOCALLY | The hub is files: any tool that reads the views, or writes well-formed batches to the inbox, interoperates without a server API |
| Hub sync protocol (§5) | BUILT — PROVEN LOCALLY | A replacement hub or station service can be implemented from §5 alone |
| Hotlist document + phone list format (§6.3) | BUILT | An agency's existing list process can emit the phone format and sign it with the agency key |
| Grant and bundle formats (§4) | BUILT | Issuance tooling can be replaced or audited independently of the app |
| Acta hub module | BUILT | The reporting hub serves witness and officer forms and a case dashboard on the rete, imports signed report batches from phones (signature verified against the registry, attachments verified against their capture hashes), and exports a case bundle only for Final cases |
| Dispatch bridge canonical event + adapter pack | BUILT — PROTOTYPE | A verified hotlist hit becomes one canonical dispatch event (`surnia-dispatch-event` v1, with a SHA-256 integrity block adapters check before forwarding), a human incident packet, and a board incident; adapters emit it as a NIEM exchange and in the four vendor CAD families' packet shapes (§7.4) |

### 7.2 The phone return path over HTTPS

*Status: app-side sender BUILT; production ingest server NOT BUILT.*

The app contains an HTTPS sender for read batches with a defined
acknowledgment contract: the batch (§6.1) is POSTed to an endpoint the
agency configures; a 2xx response with an empty or non-JSON body
acknowledges the whole batch, and a JSON body with an `acked` array of
event ids acknowledges exactly those (the rest stay queued and back
off — 30 seconds, quadrupling, capped at 6 hours). HTTPS is required;
plain HTTP is accepted only for loopback test receivers. The endpoint
is blank by default, which is the queue-only posture: nothing is
transmitted until an agency configures one.

No production server implementing that contract is built. A bench
receiver for testing the sender exists; the fielded delivery paths
today are the batch-file and hub-session paths of §5–§6.

### 7.3 The Janus console API

*Status: SPECIFIED. The console is built and demonstrated; the
endpoint surface below is the project's interface specification, and
this document does not certify per-endpoint conformance of a running
build.*

The console's HTTP API, as specified: `/health`, `/reads`, `/search`,
`/hotlist`, `/verify`, `/hits`, `/audit`, `/audit/verify`,
`/audit/root`, `/stats`, `/holds`, `/holds/release`, `/suppressions`,
`/suppressions/release`, `/outcomes`, `/report`. `POST /reads` is the
only ingest path; the camera bridge authenticates in a system role.
Human users authenticate with per-user API keys, stored only as SHA-256
hashes.

Access to reads is tiered, and the tiers are the accountability core of
the design:

- **Tier 1** — hotlist alerts; **Tier 2** — contemporaneous queries. No
  prior authorization.
- **Tier 3** — historical searches. These require a judicial
  authorization gate: a request (`POST /tier3/request`) executes
  nothing; approval (`POST /tier3/approve`) must come from a *different*
  user holding a supervisor role, and only then does the search run.
  Denial is its own endpoint. An emergency path
  (`POST /tier3/emergency`) executes immediately, flags the use
  EMERGENCY, and queues a mandatory post-hoc review; unreviewed
  emergency uses are listed until a reviewer closes each one with a
  finding. Every step is written to the audit chain.
- **Evidence export** (`POST /evidence/export`) writes a bundle —
  manifest, hit record, related reads — with a SHA-256 per file and the
  manifest hash chained. Releasing a held hit for deletion additionally
  requires a prosecutor sign-off recorded through
  `POST /evidence/release`.

The specified retention posture: non-hit reads are hard-deleted at 14
days; the statutory ceiling the design is built against is 150 days;
plate-free outcome records are preserved 18 months so the statutory
six-month report survives retention deletes. Provisioning of console
users is by a command-line tool that prints a raw key once and stores
only its hash; there is no hand-editing of the user file.

The audit chain behind the console (Sentinel, in the specification)
never contains plate text: entries carry a keyed HMAC plate reference
only. The chain streams to an outside sink, and daily signed
checkpoints record entry counts.

### 7.4 What does not exist

| Item | Status | Note |
|---|---|---|
| Vendor CAD adapter pack (dispatch bridge) | BUILT — PROTOTYPE | Adapters exist for the NIEM exchange standard (complete, on the public standard) and — in partial or labeled-skeleton form — for the Motorola Spillman Flex, Tyler New World, CentralSquare Pro Suite, and Hexagon OnCall families, each built as far as public standards and publicly documented interchange patterns allow, with the last hop marked where the agency's own interface documentation takes over. No live integration with any vendor system exists or is claimed; final wiring requires the agency's licensed interface specs. RMS and evidence-system connectors remain NOT BUILT |
| A public developer API beyond the protocols in this document | NOT BUILT | The protocols above are the public surface |
| Two-factor authentication for console users | DESIGNED — NOT BUILT | Scoped in full: TOTP (RFC 6238) from the standard library, enrollment at provisioning, ten hashed one-time recovery codes, ±1 step drift, no SMS or email codes, machine identities stay key-only. If an agency's data path puts the system under CJIS advanced-authentication requirements, this stops being hardening and becomes a compliance line item; the scope says so |
| Phone-to-phone gossip relay | DESIGNED — NOT BUILT | Scanners relaying sealed batches phone-to-phone until one reaches a hub, and the hotlist flowing back down the same chain, is the recorded design. The built sync paths are §5 and the folder path |
| Persistent hub-to-station link | DESIGNED — NOT BUILT | §5 sessions are one round per connection |
| Automated enrollment of scanner return keys | NOT BUILT | Registration is manual (§4.5) |
| CJIS Path B build | NOT BUILT — out of scope | The design's planning assumption is the dispatch-side matching path (Path A). Nothing in the current build claims CJIS compliance |

## 8. Audit hooks

### 8.1 What an auditor can verify today

*Status: BUILT — PROVEN LOCALLY (rete artifacts).*

From the signed artifacts alone, without trusting any live system:

- **Provenance of every read.** Each batch in the inbox verifies (or
  already failed verification, with the reason in the summary) against
  the registry key of the unit that signed it. The registry is the
  identity record: unit, key, role, disabled state, last seen.
- **That the views match the inputs.** The summary's
  `inputs_fingerprint` binds the consolidated views to an exact set of
  inbox files, and consolidation is deterministic: an auditor can take
  a copy of the folder, re-run the consolidator, and compare outputs
  byte-for-byte.
- **That the hub received what it claims.** Each receipt is the hub's
  signature — verifiable against the ingestion public key published in
  `hub.json` — over the batch id, the batch's reads digest, and the
  hub's timestamp, listing the exact event ids acknowledged.
- **That history was not rewritten.** Batch files are immutable;
  corrections are additional signed records, and the hits view shows
  the supersession chain (`_view.supersedes`) instead of hiding it.
  Rejected batches — unregistered, disabled, tampered — are listed in
  the summary with reasons, not silently dropped.
- **Who could operate, and when.** Grants are signed, unit-bound, and
  expiring (§4.2); hub enrollments and revocations are registry facts
  (§5.1, §5.4).

For the console side, the specified chain (§7.3) adds: every mediated
action chained, plate text never in the chain, daily signed
checkpoints, and Tier 3's two-person rule with its post-hoc review
queue. That surface is SPECIFIED; the rete artifacts above are the
as-built audit surface today.

### 8.2 What the Koinon Charter expects

The technical hooks exist to serve a governance regime, set out in the
Koinon Charter (the compact of agencies that implement SURNIA):

- **Keys are gated.** An agency receives keys only if it is accredited
  and agrees to **reciprocal audit** (Charter, Article III, §3-A).
  Reciprocal audit is a *continuing condition* of holding keys, not a
  one-time check.
- **How reciprocal audit works.** Each member's cases are subject to
  random sampling, and each member audits the sampled cases of the
  members assigned to it. The assignments — who audits whom — are not
  drawn at random: they are planned at the Koinon's quarterly meeting
  under published rules (no repeat pairings; balance by population,
  region, and political makeup). An audit reaches only the sampled
  cases.
- **Local control outranks audit.** No audit compels a member to share
  data or to reconnect a severed link (Article IV, Absolute Local
  Control). A member may suspend any sharing link immediately, on its
  own authority; sanctions, where the process finds fault, fall on the
  rule-breaker — up to de-accreditation and revocation of keys
  (Article V) — never on the agency that protected its data.
- **Records are signed and kept by their owner.** Activity within a
  rete is recorded in signed, auditable logs, kept by the member that
  owns the rete and produced through the Charter's audit process. The
  artifacts in §8.1 are what a member produces.

## 9. Versioning and compatibility

Every format in this document carries a `format` string and an integer
`version`. All are at version 1 today:

`surnia-access-grant`, `surnia-provisioning-bundle`,
`surnia-reads-batch`, `surnia-list-envelope`, `surnia-hotlist`,
`surnia-device-registry`, `surnia-rete-hub`, `surnia-ingestion-receipt`,
`surnia-hub-summary`, `surnia-hub-credential`.

Verifiers fail closed on versions they do not implement: the batch
verifier, the bundle verifier, the list intake, and the station-side
grant verifier each reject any version other than 1 rather than
guessing. One exception, stated for accuracy: the phone's grant
verifier keys on the format string and the signature rather than the
version field, and the grant's signed payload does not include the
version — a future grant-format change must therefore be carried by a
format or payload change, not by the version field alone, or old
verifiers would accept what they should refuse.

The hotlist's `version` is a different kind of version: the list's own
issuance counter (§6.3), not a format version.

**The compatibility promise this project can honestly make:** this is a
pre-1.0 system and it makes no stability guarantee. What it does
guarantee is procedural: formats are versioned, verifiers fail closed
instead of misreading, and any incompatible change must arrive as a new
version that old verifiers refuse — never as a silent reinterpretation
of version 1. When a format reaches a version this document does not
describe, this document is out of date and the code is the authority.

---

*SURNIA is governed by the Koinon — the compact of agencies that
implement it and accredit one another. The system's surfaces carry the
SURNIA mark; the coin seal is the Koinon's. Questions about these
interfaces are questions about public code: the repository is the
place to ask them.*
