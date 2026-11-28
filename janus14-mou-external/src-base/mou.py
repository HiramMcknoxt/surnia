#  ___
# (o o)   VESPER · the evening watch
# (   )   Vesper, for Corey Spangler — Cabot, Arkansas
#  ^^^
"""mou.py — SURNIA External Agency MOU Access (Janus 1.4.0-mou-external).

Implements EXTERNAL-MOU-ACCESS-SPEC.md v0.4. An agency that is NOT a
tenant of this host reaches the owning city's data only through this
portal surface (/mou/*), only under a registered MOU, and only when
three independent keys align:

  1. Foundation key  — a mou_foundation officer accredits the agency
                       and countersigns the MOU (sees NO plate data).
  2. City key        — the owning city's named key holder authorizes
                       the disclosure scope for ITS data.
  3. Agency key      — the requesting agency's ONE named Agency
                       Authorizer countersigns EVERY query.

Consensus to start, unilateral to stop: any key holder can suspend,
alone, instantly; starting (or re-starting) needs all three again.

Enforcement protocol (council hostile-seat round, Nov 28 2026):
  * Every query is a CANONICAL object (requester, tier, fragment,
    window, case hash, purpose, legal basis, MOU id, nonce, expiry),
    canonically serialized. The EAU signs it (attestation); the
    Authorizer's countersignature signs its hash; for Tier 3 the city
    supervisor's signature signs the same hash. The executor
    recomputes the hash from the stored fields and refuses on any
    mismatch — what runs is provably what was approved.
  * Approvals are single-use: a fresh nonce per query, recorded at
    filing, rejected if ever seen before; approvals carry a short
    TTL. There is NO list/batch signing endpoint.
  * At execution, all three keys are REVALIDATED LIVE against the
    registry (MOU status + expiry, EAU status, Authorizer status) —
    nothing is cached from filing time. A suspended or expired MOU
    executes nothing, and pending work freezes with it.
  * The Authorizer can never be an EAU under their own MOU, can
    never approve their own query (the city key holder countersigns
    those; for Tier 3 a SECOND, distinct city official adds the
    Tier 3 key), and cannot be swapped unilaterally (re-key needs
    Foundation + City, voids outstanding approvals, and retires the
    old key).
  * Denials are uniform: an external caller cannot distinguish
    not-found, out-of-scope, denied, or suspended. All externally
    visible ids are random UUIDs. Case numbers are the requester's
    own (Compact precedent: catch-all ban + keyed-hash storage,
    never validated against the owner's case list, never confirmed).
  * Receipts carry NO plate, NO case, NO camera, NO result count:
    {id, mou_id, tier, ts, commitment, city_sig}, where commitment
    is an HMAC of the query hash keyed by the city's audit secret —
    verifiable only through the city. The city's chain is the
    authoritative record; every portal event is chained on BOTH the
    external agency's tag and the owning agency's tag, with case and
    user carried only as keyed hashes.

Signatures here are HMAC-SHA256 over the canonical object, keyed by
the signer's credential hash — the same trust primitive this
codebase already uses for its audit chain. Production custody of
the Authorizer's key is a hardware factor (FIDO2/WebAuthn per the
spec's Prytaneum credentialing); the protocol binding implemented
here is the part that must not be weakened.

External case numbers, emergency access: externals get NO emergency
self-execute path (mirrors 1.3.0 Decision 8 for cross-agency
emergencies). The Authorizer countersign is never deferred.
"""

import hashlib
import hmac as hmac_mod
import json
import os
import sys
import uuid
from datetime import datetime, timedelta, timezone

# janus.py runs as __main__; importing it again would build a second
# copy with its own DB connection and chain — the exact split this
# module must not create. Bind to the running module instead.
_main = sys.modules.get("__main__")
if _main is not None and hasattr(_main, "run_search") \
        and hasattr(_main, "chain"):
    J = _main
else:  # imported standalone (tests of the module in isolation)
    import janus as J

MOU_VERSION = "1.4.0-mou-external"
QUERY_TTL_S = 600            # an approval lives ten minutes
TIER3_TTL_S = 7 * 24 * 3600  # a filed Tier 3 request lives a week
RATE_PER_HOUR = 60           # per-EAU filing budget (enumeration brake)
VELOCITY_N = 20              # Authorizer countersigns per 10 min
VELOCITY_WINDOW_S = 600      # ...before the pattern is chained as anomaly

DENIED = (403, {"error": "denied"})
DENIED403 = (403, {"error": "denied"})


def _now():
    return datetime.now(timezone.utc)


def _iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse(s):
    return J.parse_ts(s)


def _sign(rec, msg):
    """HMAC-SHA256 over msg, keyed by the signer's credential hash."""
    key = str(rec.get("key_sha256", "")).encode()
    return hmac_mod.new(key, msg.encode(), hashlib.sha256).hexdigest()


def _verify(rec, msg, sig):
    if not rec or not sig:
        return False
    return hmac_mod.compare_digest(_sign(rec, msg), str(sig))


def _canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def _qhash(canon):
    return hashlib.sha256(canon.encode()).hexdigest()


def _audit_secret():
    k = getattr(J, "AUDIT_KEY", None)
    if k is None:
        return b""
    return k.encode() if isinstance(k, str) else bytes(k)


def _eau_ref(username):
    """Keyed pseudonymous reference for chain entries: the chain is
    partner-readable by design, so raw external usernames and case
    numbers never appear in it."""
    return hmac_mod.new(_audit_secret(), ("eau:" + username).encode(),
                        hashlib.sha256).hexdigest()[:32]


def _iref(instrument_id):
    return "iref:" + hmac_mod.new(
        _audit_secret(), ("instrument:" + instrument_id).encode(),
        hashlib.sha256).hexdigest()[:24]


def _commitment(query_hash):
    return hmac_mod.new(_audit_secret(),
                        ("receipt:" + query_hash).encode(),
                        hashlib.sha256).hexdigest()


# ---------------- registry access (always fresh reads) ----------------

def _mou(mou_id):
    r = J.db.execute("SELECT * FROM mou_agreements WHERE id=?",
                     (mou_id,)).fetchone()
    if r is None:
        return None
    cols = [c[0] for c in J.db.execute(
        "SELECT * FROM mou_agreements LIMIT 0").description]
    return dict(zip(cols, r))


def _row(table, row_id):
    r = J.db.execute("SELECT * FROM %s WHERE id=?" % table,
                     (row_id,)).fetchone()
    if r is None:
        return None
    cols = [c[0] for c in J.db.execute(
        "SELECT * FROM %s LIMIT 0" % table).description]
    return dict(zip(cols, r))


def _mou_live(mou):
    """Live = ACTIVE, all three key signatures present, and inside
    its effective/expiry window RIGHT NOW. Called at filing AND at
    execution; nothing about liveness is ever cached."""
    if not mou or mou["status"] != "ACTIVE":
        return False
    try:
        if J.agency_ceremony(mou["owner_agency"]):
            return False
    except Exception:
        pass
    if not (mou["foundation_sig"] and mou["city_sig"]
            and mou["authorizer_sig"]):
        return False
    now = _now()
    try:
        if _parse(mou["effective_ts"]) > now:
            return False
        if _parse(mou["expiry_ts"]) <= now:
            return False
    except Exception:
        return False
    return True


def _eau(mou_id, username):
    r = J.db.execute(
        "SELECT * FROM mou_eaus WHERE mou_id=? AND username=?",
        (mou_id, username)).fetchone()
    if r is None:
        return None
    cols = [c[0] for c in J.db.execute(
        "SELECT * FROM mou_eaus LIMIT 0").description]
    return dict(zip(cols, r))


def _chain(kind, fields, mou):
    """Chain on BOTH subchains: the external agency's tag and the
    owning agency's tag. Case/user material enters only as keyed
    hashes (the caller builds fields accordingly)."""
    base = dict(fields)
    base["mou"] = mou["id"]
    for tag in (mou["ext_agency"], mou["owner_agency"]):
        f = dict(base)
        f["agency_tag"] = tag
        J.chain.append(kind, f)


def _block(handler, rec, mou, action, reason):
    fields = {"user_ref": _eau_ref(rec["user"]), "action": action,
              "reason": reason}
    if mou:
        _chain("MOU_BLOCKED", fields, mou)
    else:
        f = dict(fields)
        f["agency_tag"] = "system"
        J.chain.append("MOU_BLOCKED", f)
    return handler.send_json(*DENIED403)


def _user(username):
    return J.USERS.get(username)


def _is_city_holder(rec, mou):
    return rec["user"] == mou["city_key_holder"] \
        and J.role_is(rec, "supervisor") \
        and J.user_agency(rec) == mou["owner_agency"]


def _is_city_tier3(rec, mou):
    return rec["user"] == mou["city_tier3_supervisor"] \
        and J.role_is(rec, "supervisor") \
        and J.user_agency(rec) == mou["owner_agency"]


def _is_authorizer(rec, mou):
    return rec["user"] == mou["authorizer_user"] \
        and J.role_is(rec, "mou_authorizer")


def _is_foundation(rec):
    return J.role_is(rec, "mou_foundation")


def _party(rec, mou):
    """Can this caller even SEE this MOU's objects? Parties only."""
    if _is_foundation(rec) or _is_authorizer(rec, mou):
        return True
    if J.role_is(rec, "supervisor") \
            and J.user_agency(rec) == mou["owner_agency"]:
        return True
    if J.role_is(rec, "mou_user") \
            and _eau(mou["id"], rec["user"]) is not None:
        return True
    return False


def _ceremony_closed(handler):
    """The portal consumes EVERY host fence the other data surfaces
    obey (seam-check fix): the stale-config fail-closed rule, the
    global ceremony state, and the anchor fence — while the chain
    disagrees with a published checkpoint, the portal executes
    nothing and chains nothing."""
    # NOTE: janus's send_json returns None — every closed branch
    # here must return a non-None sentinel, or the dispatchers
    # read None as "open" and serve anyway (seam re-verification
    # catch, Nov 28 2026; covered by tests/run_mou_fence_unit.py).
    try:
        if handler.config_closed():
            return "closed"
    except Exception:
        pass
    try:
        st = J._ceremony_state()
    except Exception:
        st = None
    if st:
        handler.send_json(503, {"error": "denied"})
        return "closed"
    try:
        if J.anchor_fenced():
            handler.send_json(503, {"error": "denied"})
            return "closed"
    except Exception:
        pass
    return None


def _scope_list(mou, field):
    try:
        v = json.loads(mou[field] or "[]")
        return v if isinstance(v, list) else []
    except ValueError:
        return []


def _client_exp(d, ttl_s):
    """The attestation covers the approval's expiry, so the filer
    proposes it and the server bounds it: in the future, and no
    further out than the TTL cap. Absent = the cap itself."""
    raw = (d.get("expires_ts") or "").strip()
    if not raw:
        return _iso(_now() + timedelta(seconds=ttl_s)), True
    try:
        exp = _parse(raw)
    except Exception:
        return None, False
    now = _now()
    if exp <= now or exp > now + timedelta(seconds=ttl_s):
        return None, False
    return _iso(exp), True


def _case_ok(case_ref):
    """Compact precedent for external case references: present, and
    clear of the catch-all ban patterns. Never validated against the
    owning city's case list; never confirmed or denied to exist."""
    if not case_ref or not str(case_ref).strip():
        return False
    up = str(case_ref).upper()
    return not any(p in up for p in J.BANNED_CASE_PATTERNS)


def _nonce_seen(nonce):
    if not nonce:
        return True
    for t in ("mou_queries", "mou_tier3"):
        r = J.db.execute("SELECT 1 FROM %s WHERE nonce=?" % t,
                         (nonce,)).fetchone()
        if r:
            return True
    return False


def _rate_ok(username):
    since = _iso(_now() - timedelta(hours=1))
    n = 0
    for t in ("mou_queries", "mou_tier3"):
        n += J.db.execute(
            "SELECT COUNT(*) FROM %s WHERE requester=? AND created_ts>=?"
            % t, (username, since)).fetchone()[0]
    return n < RATE_PER_HOUR


def _velocity_flag(mou, authorizer):
    since = _iso(_now() - timedelta(seconds=VELOCITY_WINDOW_S))
    n = J.db.execute(
        "SELECT COUNT(*) FROM mou_queries WHERE mou_id=? AND "
        "countersigned_by=? AND executed_ts>=?",
        (mou["id"], authorizer, since)).fetchone()[0]
    if n >= VELOCITY_N:
        _chain("MOU_ANOMALY", {
            "user_ref": _eau_ref(authorizer),
            "reason": "authorizer_velocity", "count": n}, mou)


def _issue_receipt(mou, tier, query_ref, query_hash):
    rid = uuid.uuid4().hex
    commitment = _commitment(query_hash)
    ts = _iso(_now())
    canon = _canon({"id": rid, "mou": mou["id"], "tier": tier,
                    "ts": ts, "commitment": commitment})
    city_sig = hmac_mod.new(_audit_secret(), canon.encode(),
                            hashlib.sha256).hexdigest()
    J.db.execute(
        "INSERT INTO mou_receipts(id, mou_id, tier, query_ref, "
        "commitment, city_sig, ts) VALUES (?,?,?,?,?,?,?)",
        (rid, mou["id"], tier, query_ref, commitment, city_sig, ts))
    return {"id": rid, "mou_id": mou["id"], "tier": tier, "ts": ts,
            "commitment": commitment, "city_sig": city_sig}


def _filter_results(res, mou, cam_set, w_start, w_end):
    effective = cam_set if cam_set else _scope_list(mou, "cameras")
    def keep(row):
        if effective and row.get("cam") not in effective:
            return False
        ts = row.get("ts", "")
        if w_start and ts < w_start:
            return False
        if w_end and ts > w_end:
            return False
        return True
    return {"reads": [r for r in res["reads"] if keep(r)],
            "hits": [r for r in res["hits"] if keep(r)]}


# ---------------- agreements: create / countersign / lifecycle --------

def _agreement_canon(m):
    return _canon({
        "id": m["id"], "ext_agency": m["ext_agency"],
        "owner_agency": m["owner_agency"], "tiers": m["tiers"],
        "cameras": m["cameras"], "purposes": m["purposes"],
        "effective_ts": m["effective_ts"], "expiry_ts": m["expiry_ts"],
        "authorizer_user": m["authorizer_user"],
        "city_key_holder": m["city_key_holder"],
        "city_tier3_supervisor": m["city_tier3_supervisor"],
        "retention_days": m["retention_days"]})


def _create_agreement(handler, rec):
    if not _is_foundation(rec):
        return _block(handler, rec, None, "mou create", "role")
    d = handler.body_json()
    ext = (d.get("ext_agency") or "").strip()
    owner = (d.get("owner_agency") or "").strip()
    auth_user = (d.get("authorizer_user") or "").strip()
    holder = (d.get("city_key_holder") or "").strip()
    tier3sup = (d.get("city_tier3_supervisor") or "").strip()
    ok = bool(ext and owner in J.known_agencies())
    arec = _user(auth_user)
    if not arec or not J.role_is(arec, "mou_authorizer") \
            or arec.get("agency") != ext:
        ok = False
    for uname in (holder, tier3sup):
        urec = _user(uname)
        if not urec or not J.role_is(urec, "supervisor") \
                or J.user_agency(urec) != owner:
            ok = False
    # Distinct natural persons: Authorizer, city key holder, and the
    # Tier 3 supervisor are three different people (convergence fix
    # for the Authorizer self-query key collapse).
    if len({auth_user, holder, tier3sup}) != 3:
        ok = False
    try:
        eff = _parse(d.get("effective_ts", ""))
        exp = _parse(d.get("expiry_ts", ""))
        if exp <= eff:
            ok = False
    except Exception:
        ok = False
    if not ok:
        return _block(handler, rec, None, "mou create", "invalid")
    mid = uuid.uuid4().hex
    J.db.execute(
        "INSERT INTO mou_agreements(id, ext_agency, owner_agency, "
        "status, tiers, cameras, purposes, effective_ts, expiry_ts, "
        "authorizer_user, authorizer_name, city_key_holder, "
        "city_tier3_supervisor, retention_days, created_ts, "
        "created_by) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (mid, ext, owner, "DRAFT",
         json.dumps(d.get("tiers") or []),
         json.dumps(d.get("cameras") or []),
         json.dumps(d.get("purposes") or []),
         d.get("effective_ts"), d.get("expiry_ts"), auth_user,
         (d.get("authorizer_name") or "").strip(), holder, tier3sup,
         int(d.get("retention_days") or 30), _iso(_now()),
         rec["user"]))
    mou = _mou(mid)
    _chain("MOU_CREATE", {"user_ref": _eau_ref(rec["user"])}, mou)
    return handler.send_json(200, {"id": mid, "status": "DRAFT"})


def _countersign_agreement(handler, rec, mou):
    if not mou or mou["status"] not in ("DRAFT", "SUSPENDED"):
        return handler.send_json(*DENIED)
    d = handler.body_json()
    sig = d.get("sig", "")
    canon = _agreement_canon(mou)
    col = None
    if _is_foundation(rec) and _verify(rec, canon, sig):
        col = "foundation_sig"
    elif _is_city_holder(rec, mou) and _verify(rec, canon, sig):
        col = "city_sig"
    elif _is_authorizer(rec, mou) and _verify(rec, canon, sig):
        col = "authorizer_sig"
    if col is None:
        return _block(handler, rec, mou, "mou countersign", "sig")
    J.db.execute("UPDATE mou_agreements SET %s=? WHERE id=?" % col,
                 (sig, mou["id"]))
    mou = _mou(mou["id"])
    _chain("MOU_KEY_SIGN", {"user_ref": _eau_ref(rec["user"]),
                            "key": col}, mou)
    if mou["foundation_sig"] and mou["city_sig"] \
            and mou["authorizer_sig"]:
        J.db.execute(
            "UPDATE mou_agreements SET status='ACTIVE' WHERE id=?",
            (mou["id"],))
        mou = _mou(mou["id"])
        _chain("MOU_ACTIVE", {"user_ref": _eau_ref(rec["user"])}, mou)
        return handler.send_json(200, {"id": mou["id"],
                                       "status": "ACTIVE"})
    return handler.send_json(200, {"id": mou["id"],
                                   "status": mou["status"]})


def _suspend_agreement(handler, rec, mou):
    if not mou:
        return handler.send_json(*DENIED)
    if not (_is_foundation(rec) or _is_city_holder(rec, mou)
            or _is_authorizer(rec, mou)):
        return _block(handler, rec, mou, "mou suspend", "role")
    J.db.execute(
        "UPDATE mou_agreements SET status='SUSPENDED', "
        "foundation_sig=NULL, city_sig=NULL, authorizer_sig=NULL "
        "WHERE id=?", (mou["id"],))
    # Consensus to stop is nobody's: one key froze everything,
    # including work already approved but not yet executed.
    J.db.execute(
        "UPDATE mou_queries SET status='VOID' WHERE mou_id=? AND "
        "status IN ('PENDING','PENDING_CITY')", (mou["id"],))
    J.db.execute(
        "UPDATE mou_tier3 SET status='VOID' WHERE mou_id=? AND "
        "status IN ('PENDING','AUTHORIZED')", (mou["id"],))
    mou = _mou(mou["id"])
    _chain("MOU_SUSPEND", {"user_ref": _eau_ref(rec["user"])}, mou)
    return handler.send_json(200, {"id": mou["id"],
                                   "status": "SUSPENDED"})


def _rekey_canon(mou_id, new_user, cause):
    return _canon({"mou": mou_id, "new_authorizer_user": new_user,
                   "cause": cause})


def _rekey(handler, rec, mou):
    """Changing the Authorizer: Foundation + City must BOTH call,
    each with a signature over the re-key object. Steps are DURABLE
    (mou_rekey_steps), bound to the cause, and expire after 7 days —
    a stale half-ceremony completes nothing (seam-check fix for the
    in-memory pending dict). Completion retires the old key (the
    old Authorizer's user record simply no longer matches the
    registry), voids every outstanding approval, and returns the
    MOU to DRAFT for a fresh three-key countersign round."""
    if not mou:
        return handler.send_json(*DENIED)
    d = handler.body_json()
    new_user = (d.get("new_authorizer_user") or "").strip()
    nrec = _user(new_user)
    if not nrec or not J.role_is(nrec, "mou_authorizer") \
            or nrec.get("agency") != mou["ext_agency"] \
            or new_user in (mou["city_key_holder"],
                            mou["city_tier3_supervisor"]):
        return _block(handler, rec, mou, "mou rekey", "invalid")
    cause = (d.get("cause") or "routine").strip()
    if cause != "suspension" and not d.get("notice_sent"):
        # Out-of-band notice to the outgoing Authorizer, with an
        # objection window, is part of the ceremony — unless the
        # outgoing Authorizer is themselves the suspended problem,
        # in which case the cause is documented instead.
        return _block(handler, rec, mou, "mou rekey", "no_notice")
    party = None
    if _is_foundation(rec):
        party = "foundation"
    elif _is_city_holder(rec, mou):
        party = "city"
    if party is None:
        return _block(handler, rec, mou, "mou rekey", "role")
    if not _verify(rec, _rekey_canon(mou["id"], new_user, cause),
                   d.get("sig", "")):
        return _block(handler, rec, mou, "mou rekey", "sig")
    J.db.execute(
        "INSERT OR REPLACE INTO mou_rekey_steps(mou_id, new_user, "
        "party, cause, notice, ts) VALUES (?,?,?,?,?,?)",
        (mou["id"], new_user, party, cause,
         1 if d.get("notice_sent") else 0, _iso(_now())))
    _chain("MOU_REKEY_STEP", {"user_ref": _eau_ref(rec["user"]),
                              "party": party, "cause": cause}, mou)
    fresh = _iso(_now() - timedelta(days=7))
    parties = {r[0] for r in J.db.execute(
        "SELECT party FROM mou_rekey_steps WHERE mou_id=? AND "
        "new_user=? AND cause=? AND ts>=?",
        (mou["id"], new_user, cause, fresh)).fetchall()}
    if parties != {"foundation", "city"}:
        return handler.send_json(200, {"id": mou["id"],
                                       "status": "REKEY_PENDING"})
    J.db.execute("DELETE FROM mou_rekey_steps WHERE mou_id=?",
                 (mou["id"],))
    J.db.execute(
        "UPDATE mou_agreements SET authorizer_user=?, "
        "authorizer_name=?, status='DRAFT', foundation_sig=NULL, "
        "city_sig=NULL, authorizer_sig=NULL WHERE id=?",
        (new_user, (d.get("new_authorizer_name") or "").strip(),
         mou["id"]))
    J.db.execute(
        "UPDATE mou_queries SET status='VOID' WHERE mou_id=? AND "
        "status IN ('PENDING','PENDING_CITY')", (mou["id"],))
    J.db.execute(
        "UPDATE mou_tier3 SET status='VOID' WHERE mou_id=? AND "
        "status IN ('PENDING','AUTHORIZED')", (mou["id"],))
    mou = _mou(mou["id"])
    _chain("MOU_REKEY", {"user_ref": _eau_ref(rec["user"]),
                         "cause": cause}, mou)
    return handler.send_json(200, {"id": mou["id"], "status": "DRAFT"})


# ---------------- EAU enrollment ----------------

def _enroll_eau(handler, rec, mou):
    if not mou or not _is_authorizer(rec, mou):
        return _block(handler, rec, mou, "eau enroll", "role")
    if not _mou_live(mou):
        return _block(handler, rec, mou, "eau enroll", "mou")
    d = handler.body_json()
    uname = (d.get("username") or "").strip()
    urec = _user(uname)
    if not urec or not J.role_is(urec, "mou_user") \
            or urec.get("agency") != mou["ext_agency"]:
        return _block(handler, rec, mou, "eau enroll", "invalid")
    if uname == mou["authorizer_user"]:
        # The Authorizer is barred from being an EAU under their
        # own MOU (hostile-seat control for self-approval by proxy).
        return _block(handler, rec, mou, "eau enroll", "authorizer")
    eid = uuid.uuid4().hex
    J.db.execute(
        "INSERT INTO mou_eaus(id, mou_id, username, display_name, "
        "rank_role, status, enrolled_by, enrolled_ts, certs) "
        "VALUES (?,?,?,?,?,'ACTIVE',?,?,?)",
        (eid, mou["id"], uname, (d.get("display_name") or "").strip(),
         (d.get("rank_role") or "").strip(), rec["user"], _iso(_now()),
         json.dumps(d.get("certs") or [])))
    _chain("MOU_EAU_ENROLL", {"user_ref": _eau_ref(uname),
                              "by_ref": _eau_ref(rec["user"])}, mou)
    return handler.send_json(200, {"id": eid, "status": "ACTIVE"})


def _suspend_eau(handler, rec, eau_id):
    eau = _row("mou_eaus", eau_id)
    if not eau:
        return handler.send_json(*DENIED)
    mou = _mou(eau["mou_id"])
    if not (_is_authorizer(rec, mou) or _is_city_holder(rec, mou)):
        return _block(handler, rec, mou, "eau suspend", "role")
    J.db.execute("UPDATE mou_eaus SET status='SUSPENDED' WHERE id=?",
                 (eau_id,))
    _chain("MOU_EAU_SUSPEND", {"user_ref": _eau_ref(eau["username"]),
                               "by_ref": _eau_ref(rec["user"])}, mou)
    return handler.send_json(200, {"id": eau_id,
                                   "status": "SUSPENDED"})


# ---------------- Tier 2 queries (portal pending queue) ----------------

def _query_canon(mou_id, requester, tier, frag, w_start, w_end,
                 case_hash_v, purpose, legal_basis, cam_set, nonce,
                 exp_ts):
    return _canon({
        "mou": mou_id, "requester": requester, "tier": tier,
        "frag": frag, "window_start": w_start, "window_end": w_end,
        "case_hash": case_hash_v, "purpose": purpose,
        "legal_basis": legal_basis, "cameras": cam_set,
        "nonce": nonce, "exp": exp_ts})


def _file_query(handler, rec):
    d = handler.body_json()
    mou = _mou(d.get("mou_id", ""))
    if not mou:
        return handler.send_json(*DENIED)
    is_auth = _is_authorizer(rec, mou)
    eau = None
    if not is_auth:
        if not J.role_is(rec, "mou_user"):
            return _block(handler, rec, mou, "query file", "role")
        eau = _eau(mou["id"], rec["user"])
        if not eau or eau["status"] != "ACTIVE":
            return _block(handler, rec, mou, "query file", "eau")
    if not _mou_live(mou):
        return _block(handler, rec, mou, "query file", "mou")
    if not _rate_ok(rec["user"]):
        return handler.send_json(*DENIED403)
    tier = d.get("tier")
    frag, ferr = J.validate_fragment(d.get("plate_fragment"))
    case_ref = (d.get("case_ref") or "").strip()
    purpose = (d.get("purpose") or "").strip()
    legal = (d.get("legal_basis") or "").strip()
    cam_set = d.get("cameras") or []
    nonce = (d.get("nonce") or "").strip()
    ok = tier == 2 and not ferr and _case_ok(case_ref) and legal \
        and purpose in _scope_list(mou, "purposes") \
        and 2 in _scope_list(mou, "tiers") \
        and isinstance(cam_set, list) \
        and all(c in _scope_list(mou, "cameras") for c in cam_set) \
        and nonce and not _nonce_seen(nonce)
    w_start = (d.get("window_start") or "").strip()
    w_end = (d.get("window_end") or "").strip()
    if ok and (w_start or w_end):
        try:
            if w_start and w_end and _parse(w_start) > _parse(w_end):
                ok = False
        except Exception:
            ok = False
    if not ok:
        return _block(handler, rec, mou, "query file", "invalid")
    exp_ts, ok_exp = _client_exp(d, QUERY_TTL_S)
    if not ok_exp:
        return _block(handler, rec, mou, "query file", "expiry")
    canon = _query_canon(mou["id"], rec["user"], 2, frag, w_start,
                         w_end, J.case_hash(case_ref), purpose, legal,
                         cam_set, nonce, exp_ts)
    if not _verify(rec, canon, d.get("attestation", "")):
        return _block(handler, rec, mou, "query file", "attestation")
    qid = uuid.uuid4().hex
    status = "PENDING_CITY" if is_auth else "PENDING"
    # legal_basis column carries the legal basis AND the camera set
    # as one JSON object: both are inside the signed canonical
    # object, and _execute_query reads them back from here before
    # recomputing the hash — any tampering with either breaks the
    # hash and the query refuses.
    J.db.execute(
        "INSERT INTO mou_queries(id, mou_id, requester, tier, frag, "
        "window_start, window_end, case_ref, case_hash, purpose, "
        "legal_basis, query_hash, nonce, attestation, status, "
        "created_ts, expires_ts) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,"
        "?,?,?,?)",
        (qid, mou["id"], rec["user"], 2, frag, w_start, w_end,
         J.case_hash(case_ref), J.case_hash(case_ref), purpose,
         json.dumps({"legal_basis": legal, "cameras": cam_set}),
         _qhash(canon), nonce, d.get("attestation", ""), status,
         _iso(_now()), exp_ts))
    _chain("MOU_QUERY_FILED", {
        "user_ref": _eau_ref(rec["user"]),
        "case_hash": J.case_hash(case_ref), "tier": 2,
        "query_hash": _qhash(canon)}, mou)
    return handler.send_json(200, {"id": qid, "status": status,
                                   "query_hash": _qhash(canon),
                                   "expires_ts": exp_ts})


def _execute_query(handler, q, mou):
    """Runs ONLY after a verified countersign. Recomputes the hash
    from stored fields, revalidates all three keys live, and only
    then touches the search machinery."""
    stored = json.loads(q["legal_basis"] or "{}")
    legal = stored.get("legal_basis", "")
    cam_set = stored.get("cameras", [])
    canon = _query_canon(q["mou_id"], q["requester"], 2, q["frag"],
                         q["window_start"], q["window_end"],
                         q["case_hash"], q["purpose"], legal,
                         cam_set, q["nonce"], q["expires_ts"])
    if _qhash(canon) != q["query_hash"]:
        return None, "tamper"
    if not _mou_live(mou):
        return None, "mou"
    if q["requester"] != mou["authorizer_user"]:
        eau = _eau(mou["id"], q["requester"])
        if not eau or eau["status"] != "ACTIVE":
            return None, "eau"
    if _parse(q["expires_ts"]) <= _now():
        return None, "expired"
    res = J.run_search(q["frag"], "tier2", agency=mou["owner_agency"])
    res = _filter_results(res, mou, cam_set, q["window_start"],
                          q["window_end"])
    receipt = _issue_receipt(mou, 2, q["id"], q["query_hash"])
    J.db.execute(
        "UPDATE mou_queries SET status='EXECUTED', executed_ts=?, "
        "results=?, receipt_id=? WHERE id=?",
        (_iso(_now()), json.dumps(res), receipt["id"], q["id"]))
    _chain("MOU_QUERY_EXEC", {
        "user_ref": _eau_ref(q["requester"]),
        "case_hash": q["case_hash"], "tier": 2,
        "query_hash": q["query_hash"], "receipt": receipt["id"]}, mou)
    return receipt, None


def _countersign_query(handler, rec, qid, city_route):
    q = _row("mou_queries", qid)
    if not q:
        return handler.send_json(*DENIED)
    mou = _mou(q["mou_id"])
    d = handler.body_json()
    if city_route:
        if q["status"] != "PENDING_CITY" \
                or not _is_city_holder(rec, mou):
            return _block(handler, rec, mou, "query countersign",
                          "role")
    else:
        if q["status"] != "PENDING" or not _is_authorizer(rec, mou):
            return _block(handler, rec, mou, "query countersign",
                          "role")
        if rec["user"] == q["requester"]:
            return _block(handler, rec, mou, "query countersign",
                          "self")
    if not _verify(rec, q["query_hash"], d.get("countersig", "")):
        return _block(handler, rec, mou, "query countersign", "sig")
    J.db.execute(
        "UPDATE mou_queries SET countersigned_by=?, countersig=? "
        "WHERE id=?", (rec["user"], d.get("countersig", ""), qid))
    q = _row("mou_queries", qid)
    receipt, err = _execute_query(handler, q, mou)
    if err:
        J.db.execute(
            "UPDATE mou_queries SET status='REFUSED' WHERE id=?",
            (qid,))
        _chain("MOU_QUERY_REFUSED", {
            "user_ref": _eau_ref(q["requester"]), "reason": err,
            "query_hash": q["query_hash"]}, mou)
        return handler.send_json(*DENIED403)
    _velocity_flag(mou, rec["user"])
    return handler.send_json(200, {"id": qid, "status": "EXECUTED",
                                   "receipt": receipt})


def _deny_query(handler, rec, qid, tier3=False):
    tbl = "mou_tier3" if tier3 else "mou_queries"
    q = _row(tbl, qid)
    if not q:
        return handler.send_json(*DENIED)
    mou = _mou(q["mou_id"])
    if q["status"] not in ("PENDING", "PENDING_CITY", "AUTHORIZED"):
        return handler.send_json(*DENIED)
    if not (_is_authorizer(rec, mou) or _is_city_holder(rec, mou)
            or _is_city_tier3(rec, mou)):
        return _block(handler, rec, mou, "query deny", "role")
    J.db.execute("UPDATE %s SET status='DENIED' WHERE id=?" % tbl,
                 (qid,))
    _chain("MOU_QUERY_DENIED", {"user_ref": _eau_ref(rec["user"]),
                                "query_hash": q["query_hash"]}, mou)
    return handler.send_json(200, {"id": qid, "status": "DENIED"})


def _get_query(handler, rec, qid, tier3=False):
    tbl = "mou_tier3" if tier3 else "mou_queries"
    q = _row(tbl, qid)
    if not q:
        return handler.send_json(*DENIED)
    mou = _mou(q["mou_id"])
    if not _party(rec, mou):
        return handler.send_json(*DENIED)
    if rec["user"] not in (q["requester"], mou["authorizer_user"]) \
            and not (_is_city_holder(rec, mou)
                     or _is_city_tier3(rec, mou)
                     or _is_foundation(rec)):
        # Foundation sees status + receipt only, never results.
        if _is_foundation(rec):
            return handler.send_json(200, {
                "id": qid, "status": q["status"], "tier": q["tier"]
                if not tier3 else 3,
                "receipt_id": q.get("receipt_id")})
        return handler.send_json(*DENIED)
    out = {"id": qid, "status": q["status"],
           "receipt_id": q.get("receipt_id")}
    if q["status"] == "EXECUTED" and not _is_foundation(rec):
        if not _mou_live(mou):
            return handler.send_json(*DENIED)
        if rec["user"] == q["requester"] \
                and q["requester"] != mou["authorizer_user"]:
            eau = _eau(mou["id"], q["requester"])
            if not eau or eau["status"] != "ACTIVE":
                return handler.send_json(*DENIED)
        out["results"] = json.loads(q["results"] or "{}")
        out["view_only"] = True
        out["watermark"] = "SURNIA-MOU %s %s" % (mou["id"][:8],
                                                 rec["user"])
    return handler.send_json(200, out)


# ---------------- Tier 3 (portal request flow) ----------------

def _tier3_canon(mou_id, requester, frag, case_hash_v, why_hash_v,
                 basis_type, instrument_id, nonce, exp_ts):
    return _canon({
        "mou": mou_id, "requester": requester, "tier": 3,
        "frag": frag, "case_hash": case_hash_v,
        "why_hash": why_hash_v, "basis_type": basis_type,
        "instrument_id": instrument_id, "nonce": nonce,
        "exp": exp_ts})


def _file_tier3(handler, rec):
    d = handler.body_json()
    mou = _mou(d.get("mou_id", ""))
    if not mou:
        return handler.send_json(*DENIED)
    is_auth = _is_authorizer(rec, mou)
    if not is_auth:
        if not J.role_is(rec, "mou_user"):
            return _block(handler, rec, mou, "tier3 file", "role")
        eau = _eau(mou["id"], rec["user"])
        if not eau or eau["status"] != "ACTIVE":
            return _block(handler, rec, mou, "tier3 file", "eau")
    if not _mou_live(mou):
        return _block(handler, rec, mou, "tier3 file", "mou")
    if not _rate_ok(rec["user"]):
        return handler.send_json(*DENIED403)
    frag, ferr = J.validate_fragment(d.get("plate_fragment"))
    case_ref = (d.get("case_ref") or "").strip()
    why = (d.get("why") or "").strip()
    basis_type = (d.get("basis_type") or "").strip().lower()
    instrument = (d.get("instrument_id") or "").strip()
    nonce = (d.get("nonce") or "").strip()
    ok = not ferr and _case_ok(case_ref) and why and instrument \
        and basis_type in J.TIER3_BASIS_TYPES \
        and 3 in _scope_list(mou, "tiers") \
        and nonce and not _nonce_seen(nonce)
    if not ok:
        return _block(handler, rec, mou, "tier3 file", "invalid")
    exp_ts, ok_exp = _client_exp(d, TIER3_TTL_S)
    if not ok_exp:
        return _block(handler, rec, mou, "tier3 file", "expiry")
    canon = _tier3_canon(mou["id"], rec["user"], frag,
                         J.case_hash(case_ref), J.why_hash(why),
                         basis_type, instrument, nonce, exp_ts)
    if not _verify(rec, canon, d.get("attestation", "")):
        return _block(handler, rec, mou, "tier3 file", "attestation")
    qid = uuid.uuid4().hex
    J.db.execute(
        "INSERT INTO mou_tier3(id, mou_id, requester, frag, case_ref,"
        " case_hash, why_hash, basis_type, instrument_id, query_hash,"
        " nonce, attestation, status, created_ts, expires_ts) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (qid, mou["id"], rec["user"], frag, J.case_hash(case_ref),
         J.case_hash(case_ref), J.why_hash(why), basis_type,
         instrument, _qhash(canon), nonce,
         d.get("attestation", ""), "PENDING", _iso(_now()), exp_ts))
    _chain("MOU_TIER3_FILED", {
        "user_ref": _eau_ref(rec["user"]),
        "case_hash": J.case_hash(case_ref), "tier": 3,
        "query_hash": _qhash(canon)}, mou)
    return handler.send_json(200, {"id": qid, "status": "PENDING",
                                   "query_hash": _qhash(canon),
                                   "expires_ts": exp_ts})


def _countersign_tier3(handler, rec, qid):
    q = _row("mou_tier3", qid)
    if not q:
        return handler.send_json(*DENIED)
    mou = _mou(q["mou_id"])
    d = handler.body_json()
    by_authorizer = _is_authorizer(rec, mou) \
        and q["requester"] != rec["user"]
    by_city_holder = q["requester"] == mou["authorizer_user"] \
        and _is_city_holder(rec, mou)
    if q["status"] != "PENDING" or not (by_authorizer or by_city_holder):
        return _block(handler, rec, mou, "tier3 countersign", "role")
    if not _verify(rec, q["query_hash"], d.get("countersig", "")):
        return _block(handler, rec, mou, "tier3 countersign", "sig")
    J.db.execute(
        "UPDATE mou_tier3 SET countersigned_by=?, countersig=?, "
        "status='AUTHORIZED' WHERE id=?",
        (rec["user"], d.get("countersig", ""), qid))
    _chain("MOU_TIER3_COUNTERSIGN", {
        "user_ref": _eau_ref(rec["user"]),
        "query_hash": q["query_hash"]}, mou)
    return handler.send_json(200, {"id": qid, "status": "AUTHORIZED"})


def _approve_tier3(handler, rec, qid):
    q = _row("mou_tier3", qid)
    if not q:
        return handler.send_json(*DENIED)
    mou = _mou(q["mou_id"])
    d = handler.body_json()
    if q["status"] != "AUTHORIZED" or not _is_city_tier3(rec, mou):
        return _block(handler, rec, mou, "tier3 approve", "role")
    if rec["user"] == q["requester"]:
        return _block(handler, rec, mou, "tier3 approve", "self")
    if not d.get("instrument_verified"):
        return _block(handler, rec, mou, "tier3 approve",
                      "instrument")
    if not _verify(rec, q["query_hash"], d.get("city_sig", "")):
        return _block(handler, rec, mou, "tier3 approve", "sig")
    # Live revalidation at execution — including MOU expiry, which
    # FREEZES a pending Tier 3 (held, not executed, not deleted).
    if not _mou_live(mou):
        J.db.execute("UPDATE mou_tier3 SET status='HELD' WHERE id=?",
                     (qid,))
        _chain("MOU_TIER3_HELD", {"user_ref": _eau_ref(rec["user"]),
                                  "query_hash": q["query_hash"]}, mou)
        return handler.send_json(*DENIED403)
    if _parse(q["expires_ts"]) <= _now():
        J.db.execute(
            "UPDATE mou_tier3 SET status='EXPIRED' WHERE id=?",
            (qid,))
        return handler.send_json(*DENIED403)
    if q["requester"] != mou["authorizer_user"]:
        eau = _eau(mou["id"], q["requester"])
        if not eau or eau["status"] != "ACTIVE":
            return _block(handler, rec, mou, "tier3 approve", "eau")
    res = J.run_search(q["frag"], "full", agency=mou["owner_agency"])
    # Tier 3 carries no per-query camera selection: the MOU's camera
    # set is the scope, applied here at execution (seam-check fix).
    res = _filter_results(res, mou, [], "", "")
    receipt = _issue_receipt(mou, 3, qid, q["query_hash"])
    ids = {"read_ids": [r["id"] for r in res["reads"]],
           "hit_ids": [r["id"] for r in res["hits"]],
           "reads": res["reads"], "hits": res["hits"]}
    J.db.execute(
        "UPDATE mou_tier3 SET city_signed_by=?, city_sig=?, "
        "status='EXECUTED', executed_ts=?, results=?, receipt_id=? "
        "WHERE id=?",
        (rec["user"], d.get("city_sig", ""), _iso(_now()),
         json.dumps(ids), receipt["id"], qid))
    _chain("MOU_TIER3_EXEC", {
        "user_ref": _eau_ref(q["requester"]),
        "case_hash": q["case_hash"], "tier": 3,
        "query_hash": q["query_hash"], "receipt": receipt["id"],
        "instrument_ref": _iref(q["instrument_id"])}, mou)
    return handler.send_json(200, {"id": qid, "status": "EXECUTED",
                                   "receipt": receipt})


# ---------------- Tier 1 interests / stubs ----------------

def _file_interest(handler, rec):
    d = handler.body_json()
    mou = _mou(d.get("mou_id", ""))
    if not mou:
        return handler.send_json(*DENIED)
    if not (_is_authorizer(rec, mou) or (
            J.role_is(rec, "mou_user")
            and (_eau(mou["id"], rec["user"]) or {})
            .get("status") == "ACTIVE")):
        return _block(handler, rec, mou, "interest file", "role")
    if not _mou_live(mou) or 1 not in _scope_list(mou, "tiers"):
        return _block(handler, rec, mou, "interest file", "mou")
    plate = J.normalize_plate(d.get("plate") or "")
    if not plate:
        return _block(handler, rec, mou, "interest file", "invalid")
    iid = uuid.uuid4().hex
    J.db.execute(
        "INSERT INTO mou_interests(id, mou_id, plate, submitted_by, "
        "status, created_ts) VALUES (?,?,?,?,'PENDING',?)",
        (iid, mou["id"], plate, rec["user"], _iso(_now())))
    _chain("MOU_INTEREST_FILED", {"user_ref": _eau_ref(rec["user"]),
                                  "plate_ref": J.plate_ref(plate)},
           mou)
    return handler.send_json(200, {"id": iid, "status": "PENDING"})


def _decide_interest(handler, rec, iid, approve):
    it = _row("mou_interests", iid)
    if not it:
        return handler.send_json(*DENIED)
    mou = _mou(it["mou_id"])
    if not _is_city_holder(rec, mou):
        return _block(handler, rec, mou, "interest decide", "role")
    J.db.execute(
        "UPDATE mou_interests SET status=?, decided_by=?, "
        "decided_ts=? WHERE id=?",
        ("ACTIVE" if approve else "DENIED", rec["user"], _iso(_now()),
         iid))
    _chain("MOU_INTEREST_DECIDED", {
        "user_ref": _eau_ref(rec["user"]),
        "plate_ref": J.plate_ref(it["plate"]),
        "approved": bool(approve)}, mou)
    return handler.send_json(200, {"id": iid,
                                   "status": "ACTIVE" if approve
                                   else "DENIED"})


def _stubs(handler, rec):
    """Tier 1 delivery: alert STUBS only — timestamp + camera of a
    hit against an approved interest. No history, no reads."""
    out = []
    rows = J.db.execute(
        "SELECT i.id, i.plate, i.mou_id FROM mou_interests i "
        "WHERE i.status='ACTIVE'").fetchall()
    for iid, plate, mou_id in rows:
        mou = _mou(mou_id)
        if not mou or not _mou_live(mou):
            continue
        if rec["user"] not in (mou["authorizer_user"],) and not (
                J.role_is(rec, "mou_user")
                and (_eau(mou_id, rec["user"]) or {})
                .get("status") == "ACTIVE"):
            continue
        hits = J.db.execute(
            "SELECT ts, cam FROM hits WHERE read_plate=? AND "
            "agency=? ORDER BY ts DESC LIMIT 20",
            (plate, mou["owner_agency"])).fetchall()
        cam_scope = _scope_list(mou, "cameras")
        for ts, cam in hits:
            if cam_scope and cam not in cam_scope:
                continue
            out.append({"interest": iid, "ts": ts, "cam": cam})
    return handler.send_json(200, {"stubs": out})


# ---------------- receipts ----------------

def _get_receipt(handler, rec, rid):
    r = _row("mou_receipts", rid)
    if not r:
        return handler.send_json(*DENIED)
    mou = _mou(r["mou_id"])
    if not mou or not _party(rec, mou):
        return handler.send_json(*DENIED)
    return handler.send_json(200, {
        "id": r["id"], "mou_id": r["mou_id"], "tier": r["tier"],
        "ts": r["ts"], "commitment": r["commitment"],
        "city_sig": r["city_sig"]})


def _verify_receipt(handler, rec):
    d = handler.body_json()
    stored = _row("mou_receipts", d.get("id") or "")
    if not stored:
        return handler.send_json(200, {"valid": False})
    mou = _mou(stored["mou_id"])
    if not mou or not _party(rec, mou):
        return handler.send_json(200, {"valid": False})
    canon = _canon({"id": d.get("id"), "mou": d.get("mou_id"),
                    "tier": d.get("tier"), "ts": d.get("ts"),
                    "commitment": d.get("commitment")})
    expect = hmac_mod.new(_audit_secret(), canon.encode(),
                          hashlib.sha256).hexdigest()
    valid = hmac_mod.compare_digest(expect, str(d.get("city_sig", "")))
    return handler.send_json(200, {"valid": bool(valid)})


# ---------------- registry views (console) ----------------

def _list_agreements(handler, rec):
    out = []
    for r in J.db.execute("SELECT * FROM mou_agreements").fetchall():
        cols = [c[0] for c in J.db.execute(
            "SELECT * FROM mou_agreements LIMIT 0").description]
        m = dict(zip(cols, r))
        if not _party(rec, m):
            continue
        out.append({
            "id": m["id"], "ext_agency": m["ext_agency"],
            "owner_agency": m["owner_agency"], "status": m["status"],
            "tiers": _scope_list(m, "tiers"),
            "purposes": _scope_list(m, "purposes"),
            "effective_ts": m["effective_ts"],
            "expiry_ts": m["expiry_ts"],
            "authorizer_user": m["authorizer_user"],
            "keys_present": {
                "foundation": bool(m["foundation_sig"]),
                "city": bool(m["city_sig"]),
                "authorizer": bool(m["authorizer_sig"])}})
    return handler.send_json(200, {"agreements": out})


def _list_eaus(handler, rec, mou_id):
    mou = _mou(mou_id)
    if not mou or not _party(rec, mou):
        return handler.send_json(*DENIED)
    out = []
    for r in J.db.execute("SELECT * FROM mou_eaus WHERE mou_id=?",
                          (mou_id,)).fetchall():
        cols = [c[0] for c in J.db.execute(
            "SELECT * FROM mou_eaus LIMIT 0").description]
        e = dict(zip(cols, r))
        out.append({"id": e["id"], "username": e["username"],
                    "display_name": e["display_name"],
                    "rank_role": e["rank_role"],
                    "status": e["status"]})
    return handler.send_json(200, {"eaus": out})


def _pending(handler, rec):
    """The Authorizer's countersign queue + the city's queues."""
    out = {"queries": [], "tier3": []}
    for tbl, key in (("mou_queries", "queries"),
                     ("mou_tier3", "tier3")):
        for r in J.db.execute("SELECT * FROM %s WHERE status IN "
                              "('PENDING','PENDING_CITY','AUTHORIZED')"
                              % tbl).fetchall():
            cols = [c[0] for c in J.db.execute(
                "SELECT * FROM %s LIMIT 0" % tbl).description]
            q = dict(zip(cols, r))
            mou = _mou(q["mou_id"])
            if not mou or not _party(rec, mou):
                continue
            mine = (_is_authorizer(rec, mou)
                    and q["status"] == "PENDING"
                    and q["requester"] != mou["authorizer_user"]) or \
                   (_is_city_holder(rec, mou)
                    and (q["status"] == "PENDING_CITY"
                         or (tbl == "mou_tier3"
                             and q["status"] == "PENDING"
                             and q["requester"]
                             == mou["authorizer_user"]))) or \
                   (_is_city_tier3(rec, mou)
                    and q["status"] == "AUTHORIZED")
            if not mine:
                continue
            item = {
                "id": q["id"], "mou_id": q["mou_id"],
                "requester": q["requester"], "status": q["status"],
                "query_hash": q["query_hash"],
                "case_hash": q["case_hash"],
                "expires_ts": q["expires_ts"],
                "authorizer_user": mou["authorizer_user"],
                # Display fields: the countersigner must SEE what
                # they are signing (hostile-seat control #6) — the
                # fragment, purpose, window, instrument. These go
                # only to parties of this MOU, in this queue.
                "frag": q["frag"]}
            if tbl == "mou_queries":
                stored = json.loads(q["legal_basis"] or "{}")
                item.update({
                    "tier": 2, "purpose": q["purpose"],
                    "legal_basis": stored.get("legal_basis", ""),
                    "cameras": stored.get("cameras", []),
                    "window_start": q["window_start"],
                    "window_end": q["window_end"]})
            else:
                item.update({
                    "tier": 3, "basis_type": q["basis_type"],
                    "instrument_id": q["instrument_id"]})
            out[key].append(item)
    # Tier 1 interests awaiting the city holder's decision.
    out["interests"] = []
    for r in J.db.execute(
            "SELECT * FROM mou_interests WHERE status='PENDING'") \
            .fetchall():
        cols = [c[0] for c in J.db.execute(
            "SELECT * FROM mou_interests LIMIT 0").description]
        it = dict(zip(cols, r))
        mou = _mou(it["mou_id"])
        if mou and _is_city_holder(rec, mou):
            out["interests"].append({
                "id": it["id"], "mou_id": it["mou_id"],
                "plate": it["plate"],
                "submitted_by": it["submitted_by"]})
    return handler.send_json(200, out)


# ---------------- UI ----------------

def _ui(handler):
    here = os.path.dirname(os.path.abspath(__file__))
    try:
        with open(os.path.join(here, "portal-ui.html")) as f:
            html = f.read()
    except OSError:
        html = "<h1>SURNIA External Portal</h1><p>UI file missing.</p>"
    return handler.send_json(200, {"__html__": html})


# ---------------- dispatch ----------------

def dispatch_post(handler, path, rec):
    closed = _ceremony_closed(handler)
    if closed is not None:
        return closed
    d = handler.body_json()
    parts = [p for p in path.split("/") if p]
    # /mou/agreements
    if parts == ["mou", "agreements"]:
        return _create_agreement(handler, rec)
    if len(parts) == 4 and parts[:2] == ["mou", "agreements"]:
        mou = _mou(parts[2])
        if parts[3] == "countersign":
            return _countersign_agreement(handler, rec, mou)
        if parts[3] == "suspend":
            return _suspend_agreement(handler, rec, mou)
        if parts[3] == "rekey":
            return _rekey(handler, rec, mou)
        return handler.send_json(*DENIED)
    if parts == ["mou", "users"]:
        mou = _mou(d.get("mou_id", ""))
        return _enroll_eau(handler, rec, mou)
    if len(parts) == 4 and parts[:2] == ["mou", "users"] \
            and parts[3] == "suspend":
        return _suspend_eau(handler, rec, parts[2])
    if parts == ["mou", "query"]:
        return _file_query(handler, rec)
    if len(parts) == 4 and parts[:2] == ["mou", "query"]:
        if parts[3] == "countersign":
            return _countersign_query(handler, rec, parts[2], False)
        if parts[3] == "city-countersign":
            return _countersign_query(handler, rec, parts[2], True)
        if parts[3] == "deny":
            return _deny_query(handler, rec, parts[2])
    if parts == ["mou", "tier3"]:
        return _file_tier3(handler, rec)
    if len(parts) == 4 and parts[:2] == ["mou", "tier3"]:
        if parts[3] == "countersign":
            return _countersign_tier3(handler, rec, parts[2])
        if parts[3] == "approve":
            return _approve_tier3(handler, rec, parts[2])
        if parts[3] == "deny":
            return _deny_query(handler, rec, parts[2], tier3=True)
    if parts == ["mou", "interests"]:
        return _file_interest(handler, rec)
    if len(parts) == 4 and parts[:2] == ["mou", "interests"]:
        if parts[3] == "approve":
            return _decide_interest(handler, rec, parts[2], True)
        if parts[3] == "deny":
            return _decide_interest(handler, rec, parts[2], False)
    if parts == ["mou", "receipts", "verify"]:
        return _verify_receipt(handler, rec)
    if parts == ["mou", "hash"]:
        # Party-fenced keyed-hash helper: case/why hashes are keyed
        # by the server's audit secret, so a filer's own client
        # cannot compute the canonical object without asking. Only
        # MOU-side roles may ask, and only ever for their OWN text.
        if not (J.role_is(rec, "mou_user")
                or J.role_is(rec, "mou_authorizer")):
            return _block(handler, rec, None, "hash", "role")
        out = {}
        if d.get("case_ref"):
            out["case_hash"] = J.case_hash(d["case_ref"])
        if d.get("why"):
            out["why_hash"] = J.why_hash(d["why"])
        return handler.send_json(200, out)
    return handler.send_json(*DENIED)


def dispatch_get(handler, path, rec):
    closed = _ceremony_closed(handler)
    if closed is not None:
        return closed
    parts = [p for p in path.split("/") if p]
    if parts in (["mou", "ui"], ["mou", "console"]):
        return _ui(handler)
    if parts == ["mou", "agreements"]:
        return _list_agreements(handler, rec)
    if len(parts) == 3 and parts[:2] == ["mou", "agreements"]:
        mou = _mou(parts[2])
        if not mou or not _party(rec, mou):
            return handler.send_json(*DENIED)
        return handler.send_json(200, {
            "id": mou["id"], "ext_agency": mou["ext_agency"],
            "owner_agency": mou["owner_agency"],
            "status": mou["status"],
            "tiers": _scope_list(mou, "tiers"),
            "cameras": _scope_list(mou, "cameras"),
            "purposes": _scope_list(mou, "purposes"),
            "effective_ts": mou["effective_ts"],
            "expiry_ts": mou["expiry_ts"],
            "authorizer_user": mou["authorizer_user"],
            "authorizer_name": mou["authorizer_name"],
            "city_key_holder": mou["city_key_holder"],
            "city_tier3_supervisor": mou["city_tier3_supervisor"],
            "retention_days": mou["retention_days"],
            "canon": _agreement_canon(mou)})
    if len(parts) == 4 and parts[:2] == ["mou", "agreements"] \
            and parts[3] == "eaus":
        return _list_eaus(handler, rec, parts[2])
    if len(parts) == 3 and parts[:2] == ["mou", "query"]:
        return _get_query(handler, rec, parts[2])
    if len(parts) == 3 and parts[:2] == ["mou", "tier3"]:
        return _get_query(handler, rec, parts[2], tier3=True)
    if parts == ["mou", "stubs"]:
        return _stubs(handler, rec)
    if parts == ["mou", "pending"]:
        return _pending(handler, rec)
    if len(parts) == 3 and parts[:2] == ["mou", "receipts"]:
        return _get_receipt(handler, rec, parts[2])
    return handler.send_json(*DENIED)
