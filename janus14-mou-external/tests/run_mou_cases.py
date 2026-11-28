#!/usr/bin/env python3
#  ___
# (o o)   VESPER · the evening watch
# (   )   Vesper, for Corey Spangler — Cabot, Arkansas
#  ^^^
"""MOU boundary suite — Janus 1.4.0-mou-external.

Implements EXTERNAL-MOU-ACCESS-SPEC.md v0.4 acceptance: can an
agency that is NOT on SURNIA reach the owning city's data except
through the three-key portal, exactly as scoped, with every query
countersigned? Every negative case asserts the refusal; the happy
paths assert execution, scoping, receipts, and dual-tag chaining.

Fixture: owner agency "cabot", second tenant "ward", external org
"jacksonville" (MOU party), external org "benton" (no MOU).

Usage: python3 tests/run_mou_cases.py [src-tree]
Exit 0 and prints SUCCESS only when every case passes.
"""
import hashlib
import hmac as hmac_mod
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 \
    else os.path.join(os.path.dirname(HERE), "src-base")
WORK = os.path.join(os.path.dirname(HERE), "scratch", "mou-battery")
os.makedirs(WORK, exist_ok=True)
RESULTS = []
AUDIT_KEY = "mou-battery-audit-key-material"


def report(name, ok, detail):
    RESULTS.append((name, ok))
    print("CASE %s %s :: %s" % (name, "PASS" if ok else "FAIL",
                                json.dumps(detail)[:1200]))
    sys.stdout.flush()


def sha(t):
    return hashlib.sha256(t.encode()).hexdigest()


def now_iso(dt=None):
    return (dt or datetime.now(timezone.utc)).strftime(
        "%Y-%m-%dT%H:%M:%SZ")


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"))


def sign(user, msg):
    return hmac_mod.new(sha(KEYS[user]).encode(), msg.encode(),
                        hashlib.sha256).hexdigest()


def case_hash(c):
    return "cref:" + hmac_mod.new(
        AUDIT_KEY.encode(), ("CASE|" + (c or "")).encode(),
        hashlib.sha256).hexdigest()[:24]


def why_hash(t):
    return "tref:" + hmac_mod.new(
        AUDIT_KEY.encode(), ("TEXT|" + (t or "")).encode(),
        hashlib.sha256).hexdigest()[:24]


KEYS = {}
USERS = []


def U(user, role, agency=None, **extra):
    key = "makey-%s" % user
    KEYS[user] = key
    rec = {"user": user, "role": role, "key_sha256": sha(key)}
    if agency:
        rec["agency"] = agency
    rec.update(extra)
    USERS.append(rec)
    return user


SUP_C = U("sup.cabot", "supervisor", "cabot")       # city key holder
SUP2_C = U("sup2.cabot", "supervisor", "cabot")     # city Tier 3 key
DET_C = U("det.cabot", "detective", "cabot")
ING_C = U("ing.cabot", "ingest", "cabot", cameras=["CAM-C1", "CAM-C2"])
SUP_W = U("sup.ward", "supervisor", "ward")
ING_W = U("ing.ward", "ingest", "ward", cameras=["CAM-W1"])
FDN = U("fdn.officer", "mou_foundation")
AUTH_J = U("auth.jax", "mou_authorizer", "jacksonville")
AUTH2_J = U("auth2.jax", "mou_authorizer", "jacksonville")
EAU_J1 = U("eau.jax1", "mou_user", "jacksonville")
EAU_J2 = U("eau.jax2", "mou_user", "jacksonville")  # a captain
EAU_J3 = U("eau.jax3", "mou_user", "jacksonville")  # never enrolled
AUTH_B = U("auth.ben", "mou_authorizer", "benton")
EAU_B = U("eau.ben", "mou_user", "benton")
PART_J = U("jacksonville", "partner")  # dual-holding Compact identity

CASES = ["2027-1001"]
CAMERAS = {"CAM-C1": {"agency": "cabot"}, "CAM-C2": {"agency": "cabot"},
           "CAM-W1": {"agency": "ward"}}
AGENCIES = {"agencies": [
    {"id": "cabot", "name": "Cabot PD", "retention_days": 7},
    {"id": "ward", "name": "Ward PD", "retention_days": 30}]}

_port = [26100 + (os.getpid() % 200)]


def next_port():
    _port[0] += 1
    return _port[0]


def req(port, method, path, user=None, body=None, headers=None,
        timeout=60):
    r = urllib.request.Request("http://127.0.0.1:%d%s" % (port, path),
                               method=method)
    if user:
        r.add_header("X-Noctua-User", user)
        r.add_header("X-Noctua-Key", KEYS[user])
    for k, v in (headers or {}).items():
        r.add_header(k, v)
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        r.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(r, data=data, timeout=timeout) as resp:
            raw = resp.read().decode()
            return resp.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try:
            return e.code, json.loads(raw) if raw else {}
        except ValueError:
            return e.code, {"raw": raw}


class Boot:
    def __init__(self, name):
        self.dir = os.path.join(WORK, name)
        shutil.rmtree(self.dir, ignore_errors=True)
        os.makedirs(self.dir)
        self.port = next_port()
        self.db = os.path.join(self.dir, "janus.db")
        self.env = dict(os.environ)
        self.env.update({
            "NOCTUA_DB": self.db,
            "NOCTUA_USERS": os.path.join(self.dir, "users.json"),
            "NOCTUA_CASES": os.path.join(self.dir, "cases.json"),
            "NOCTUA_CAMERAS": os.path.join(self.dir, "cameras.json"),
            "NOCTUA_AGENCIES": os.path.join(self.dir, "agencies.json"),
            "NOCTUA_AUDIT_KEY": AUDIT_KEY,
            "NOCTUA_PORT": str(self.port),
            "NOCTUA_LAB": "1",
            "NOCTUA_EVIDENCE_DIR": os.path.join(self.dir, "evidence"),
        })
        for key, val in (("NOCTUA_USERS", USERS),
                         ("NOCTUA_CASES", {"open_cases": list(CASES)}),
                         ("NOCTUA_CAMERAS", {"cameras": CAMERAS}),
                         ("NOCTUA_AGENCIES", AGENCIES)):
            with open(self.env[key], "w") as f:
                json.dump(val, f)
        self.log = os.path.join(self.dir, "server.log")
        self.proc = None

    def start(self):
        lf = open(self.log, "ab")
        self.proc = subprocess.Popen(
            [sys.executable, os.path.join(TREE, "janus.py")],
            env=self.env, stdout=lf, stderr=subprocess.STDOUT)
        deadline = time.time() + 30
        while time.time() < deadline:
            if self.proc.poll() is not None:
                raise RuntimeError("janus exited rc=%s; log: %s"
                                   % (self.proc.returncode,
                                      open(self.log).read()[-1200:]))
            try:
                s, _b = req(self.port, "GET", "/ping")
                if s == 200:
                    return self
            except Exception:
                pass
            time.sleep(0.2)
        raise RuntimeError("janus did not come up; log: %s"
                           % open(self.log).read()[-1200:])

    def stop(self):
        if self.proc:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=10)
            except Exception:
                self.proc.kill()
            self.proc = None

    def sql(self, q, params=()):
        conn = sqlite3.connect("file:%s?mode=ro" % self.db, uri=True)
        try:
            return conn.execute(q, params).fetchall()
        finally:
            conn.close()

    def sqlw(self, q, params=()):
        conn = sqlite3.connect(self.db)
        try:
            conn.execute(q, params)
            conn.commit()
        finally:
            conn.close()


def audit_entries(A, kind=None):
    rows = A.sql("SELECT payload FROM audit"
                 + (" WHERE kind=?" if kind else "") + " ORDER BY seq",
                 (kind,) if kind else ())
    out = []
    for (p,) in rows:
        try:
            out.append(json.loads(p))
        except ValueError:
            pass
    return out


def chained(A, kind, agency_tag=None):
    return [e for e in audit_entries(A, kind)
            if agency_tag is None
            or e.get("agency_tag") == agency_tag]


# ---------------- scenario helpers ----------------

_nonce = [0]


def nonce():
    _nonce[0] += 1
    return "nonce-%d-%d" % (os.getpid(), _nonce[0])


def create_mou(A, tiers=(1, 2, 3), expiry=None, authorizer=AUTH_J,
               holder=SUP_C, tier3sup=SUP2_C,
               cameras=("CAM-C1", "CAM-C2")):
    eff = now_iso(datetime.now(timezone.utc) - timedelta(hours=1))
    exp = expiry or now_iso(datetime.now(timezone.utc)
                            + timedelta(days=30))
    s, b = req(A.port, "POST", "/mou/agreements", FDN, {
        "ext_agency": "jacksonville", "owner_agency": "cabot",
        "tiers": list(tiers), "cameras": list(cameras),
        "purposes": ["investigation", "welfare_check"],
        "effective_ts": eff, "expiry_ts": exp,
        "authorizer_user": authorizer, "authorizer_name": "A. Uthor",
        "city_key_holder": holder, "city_tier3_supervisor": tier3sup,
        "retention_days": 30})
    assert s == 200, (s, b)
    return b["id"]


def countersign_all(A, mid, authorizer=AUTH_J):
    s, det = req(A.port, "GET", "/mou/agreements/" + mid, FDN)
    assert s == 200, (s, det)
    c = det["canon"]
    out = {}
    for user in (FDN, SUP_C, authorizer):
        s, b = req(A.port, "POST",
                   "/mou/agreements/%s/countersign" % mid, user,
                   {"sig": sign(user, c)})
        out[user] = (s, b)
    return out


def activate_mou(A, **kw):
    mid = create_mou(A, **kw)
    out = countersign_all(A, mid,
                          authorizer=kw.get("authorizer", AUTH_J))
    last = out[kw.get("authorizer", AUTH_J)]
    assert last[1].get("status") == "ACTIVE", out
    return mid


def enroll(A, mid, user=EAU_J1, rank="detective"):
    return req(A.port, "POST", "/mou/users", AUTH_J, {
        "mou_id": mid, "username": user, "display_name": user,
        "rank_role": rank, "certs": ["cjis"]})


def file_tier2(A, mid, user=EAU_J1, case="JAX-2027-041", frag="XYZ",
               purpose="investigation", legal="case referral",
               exp_s=600, att_user=None, nonce_v=None):
    exp = now_iso(datetime.now(timezone.utc) + timedelta(seconds=exp_s))
    obj = {"mou": mid, "requester": user, "tier": 2, "frag": frag,
           "window_start": "", "window_end": "",
           "case_hash": case_hash(case), "purpose": purpose,
           "legal_basis": legal, "cameras": [],
           "nonce": nonce_v or nonce(), "exp": exp}
    att = sign(att_user or user, canon(obj))
    body = {"mou_id": mid, "tier": 2, "plate_fragment": frag,
            "case_ref": case, "purpose": purpose, "legal_basis": legal,
            "cameras": [], "nonce": obj["nonce"], "expires_ts": exp,
            "attestation": att}
    return req(A.port, "POST", "/mou/query", user, body), obj


def file_tier3(A, mid, user=EAU_J1, case="JAX-2027-042", frag="XYZ",
               why="historical pattern for the warrant",
               basis="warrant", instrument="W-2027-009", nonce_v=None,
               att_user=None):
    exp = now_iso(datetime.now(timezone.utc) + timedelta(days=3))
    obj = {"mou": mid, "requester": user, "tier": 3, "frag": frag,
           "case_hash": case_hash(case), "why_hash": why_hash(why),
           "basis_type": basis, "instrument_id": instrument,
           "nonce": nonce_v or nonce(), "exp": exp}
    att = sign(att_user or user, canon(obj))
    body = {"mou_id": mid, "plate_fragment": frag, "case_ref": case,
            "why": why, "basis_type": basis,
            "instrument_id": instrument, "nonce": obj["nonce"],
            "expires_ts": exp, "attestation": att}
    return req(A.port, "POST", "/mou/tier3", user, body), obj


def ingest(A, user, cam, plate):
    return req(A.port, "POST", "/reads", user,
               {"cam": cam, "plate": plate, "state": "AR", "conf": 0.9})


# ---------------- cases ----------------

def main():
    A = Boot("main").start()
    try:
        # Seed reads: cabot sees XYZ123; ward sees XYZ999.
        s, b = ingest(A, ING_C, "CAM-C1", "XYZ123")
        assert s in (200, 201), (s, b)
        s, b = ingest(A, ING_W, "CAM-W1", "XYZ999")
        assert s in (200, 201), (s, b)

        # mou01 — happy path, all three keys, scoped results, receipt
        mid = activate_mou(A)
        s, b = enroll(A, mid)
        report("mou01a_enroll", s == 200 and b.get("status") == "ACTIVE",
               b)
        (s, b), obj = file_tier2(A, mid)
        qid = b.get("id")
        report("mou01b_file", s == 200 and b.get("status") == "PENDING",
               b)
        # countersig signs the query_hash shown in the queue
        s, det = req(A.port, "GET", "/mou/pending", AUTH_J)
        qh = [q for q in det.get("queries", []) if q["id"] == qid][0][
            "query_hash"]
        s, b = req(A.port, "POST", "/mou/query/%s/countersign" % qid,
                   AUTH_J, {"countersig": sign(AUTH_J, qh)})
        ok = s == 200 and b.get("status") == "EXECUTED" \
            and b.get("receipt", {}).get("id")
        report("mou01c_countersign_executes", ok, b)
        rid = b.get("receipt", {}).get("id")
        s, b = req(A.port, "GET", "/mou/query/" + qid, EAU_J1)
        plates = [r["plate"] for r in b.get("results", {}).get(
            "reads", [])]
        report("mou01d_results_scoped_to_owner",
               s == 200 and "XYZ123" in plates and "XYZ999" not in
               plates, {"plates": plates})
        s, rc = req(A.port, "GET", "/mou/receipts/" + rid, FDN)
        s2, vb = req(A.port, "POST", "/mou/receipts/verify", FDN, rc)
        report("mou01e_receipt_verifies",
               s == 200 and vb.get("valid") is True
               and "plate" not in json.dumps(rc), vb)
        dual = chained(A, "MOU_QUERY_EXEC", "cabot") and \
            chained(A, "MOU_QUERY_EXEC", "jacksonville")
        report("mou01f_dual_chain", bool(dual), {})

        # mou02 — no MOU at all (benton, random id)
        (s, b), _o = file_tier2(A, "f" * 32, user=EAU_B)
        report("mou02_no_mou_denied", s == 403, (s, b))

        # mou03 — MOU exists but only 2 of 3 keys: filing denied
        mid3 = create_mou(A)
        s, det = req(A.port, "GET", "/mou/agreements/" + mid3, FDN)
        c = det["canon"]
        req(A.port, "POST", "/mou/agreements/%s/countersign" % mid3,
            FDN, {"sig": sign(FDN, c)})
        req(A.port, "POST", "/mou/agreements/%s/countersign" % mid3,
            SUP_C, {"sig": sign(SUP_C, c)})
        (s, b), _o = file_tier2(A, mid3)
        report("mou03_two_keys_not_enough", s == 403, (s, b))

        # mou04 — filed but never countersigned: no execution, EAU
        # cannot countersign their own query
        (s, b), _o = file_tier2(A, mid)
        q4 = b["id"]
        s, b = req(A.port, "POST", "/mou/query/%s/countersign" % q4,
                   EAU_J1, {"countersig": "x"})
        s2, det = req(A.port, "GET", "/mou/query/" + q4, AUTH_J)
        report("mou04_no_countersign_no_exec",
               s == 403 and det.get("status") == "PENDING"
               and "results" not in det, (s, det))

        # mou05 — missing case number
        (s, b), _o = file_tier2(A, mid, case="")
        report("mou05_missing_case_denied", s == 403, (s, b))
        # mou06 — banned catch-all case pattern
        (s, b), _o = file_tier2(A, mid, case="TEST-99")
        report("mou06_banned_case_denied", s == 403, (s, b))
        # mou07 — purpose outside MOU scope
        (s, b), _o = file_tier2(A, mid, purpose="fishing")
        report("mou07_purpose_out_of_scope", s == 403, (s, b))
        # mou08 — forged attestation / forged countersig
        (s, b), _o = file_tier2(A, mid, att_user=EAU_J2)
        report("mou08a_forged_attestation", s == 403, (s, b))
        (s, b), obj8 = file_tier2(A, mid)
        q8 = b["id"]
        s, det = req(A.port, "GET", "/mou/pending", AUTH_J)
        qh8 = [q for q in det["queries"] if q["id"] == q8][0][
            "query_hash"]
        s, b = req(A.port, "POST", "/mou/query/%s/countersign" % q8,
                   AUTH_J, {"countersig": sign(EAU_J1, qh8)})
        report("mou08b_forged_countersig", s == 403, (s, b))

        # mou09 — Authorizer's own query routes to the CITY key
        (s, b), _o = file_tier2(A, mid, user=AUTH_J)
        q9 = b.get("id")
        report("mou09a_authorizer_files_to_city",
               s == 200 and b.get("status") == "PENDING_CITY", b)
        s, det = req(A.port, "GET", "/mou/pending", SUP_C)
        qh9 = [q for q in det["queries"] if q["id"] == q9][0][
            "query_hash"]
        s, b = req(A.port, "POST",
                   "/mou/query/%s/countersign" % q9, AUTH_J,
                   {"countersig": sign(AUTH_J, qh9)})
        s2, b2 = req(A.port, "POST",
                     "/mou/query/%s/city-countersign" % q9, AUTH_J,
                     {"countersig": sign(AUTH_J, qh9)})
        report("mou09b_authorizer_cannot_self_approve",
               s == 403 and s2 == 403, (s, s2))
        s, b = req(A.port, "POST",
                   "/mou/query/%s/city-countersign" % q9, SUP_C,
                   {"countersig": sign(SUP_C, qh9)})
        report("mou09c_city_countersigns_authorizer_query",
               s == 200 and b.get("status") == "EXECUTED", b)

        # mou10 — Tier 3 needs judicial instrument + city second key
        (s, b), _o = file_tier3(A, mid, instrument="")
        report("mou10a_tier3_no_instrument", s == 403, (s, b))
        (s, b), _o = file_tier3(A, mid, basis="other",
                                instrument="VERBAL-OK")
        report("mou10b_tier3_non_judicial_basis", s == 403, (s, b))
        (s, b), _o = file_tier3(A, mid)
        t10 = b.get("id")
        s, det = req(A.port, "GET", "/mou/pending", AUTH_J)
        th10 = [q for q in det["tier3"] if q["id"] == t10][0][
            "query_hash"]
        s, b = req(A.port, "POST", "/mou/tier3/%s/approve" % t10,
                   SUP2_C, {"city_sig": sign(SUP2_C, th10),
                            "instrument_verified": True})
        report("mou10c_tier3_city_key_before_authorizer",
               s == 403, (s, b))
        s, b = req(A.port, "POST", "/mou/tier3/%s/countersign" % t10,
                   AUTH_J, {"countersig": sign(AUTH_J, th10)})
        ok = s == 200 and b.get("status") == "AUTHORIZED"
        s, b = req(A.port, "POST", "/mou/tier3/%s/approve" % t10,
                   SUP_C, {"city_sig": sign(SUP_C, th10),
                           "instrument_verified": True})
        wrong_sup = s == 403
        s, b = req(A.port, "POST", "/mou/tier3/%s/approve" % t10,
                   SUP2_C, {"city_sig": sign(SUP2_C, th10),
                            "instrument_verified": False})
        no_verify = s == 403
        s, b = req(A.port, "POST", "/mou/tier3/%s/approve" % t10,
                   SUP2_C, {"city_sig": sign(SUP2_C, th10),
                            "instrument_verified": True})
        report("mou10d_tier3_full_path",
               ok and wrong_sup and no_verify and s == 200
               and b.get("status") == "EXECUTED", b)
        s, b = req(A.port, "GET", "/mou/tier3/" + t10, EAU_J1)
        report("mou10e_tier3_results_to_requester",
               s == 200 and b.get("status") == "EXECUTED"
               and "results" in b, b.get("status"))

        # mou11 — Tier 3 filed BY the Authorizer: city holder must
        # countersign, Tier 3 supervisor still required (two city
        # officials, no key collapse)
        (s, b), _o = file_tier3(A, mid, user=AUTH_J)
        t11 = b.get("id")
        s, det = req(A.port, "GET", "/mou/pending", SUP_C)
        th11 = [q for q in det["tier3"] if q["id"] == t11][0][
            "query_hash"]
        s, b = req(A.port, "POST", "/mou/tier3/%s/countersign" % t11,
                   AUTH_J, {"countersig": sign(AUTH_J, th11)})
        self_cs = s == 403
        s, b = req(A.port, "POST", "/mou/tier3/%s/countersign" % t11,
                   SUP_C, {"countersig": sign(SUP_C, th11)})
        city_cs = s == 200
        s, b = req(A.port, "POST", "/mou/tier3/%s/approve" % t11,
                   SUP2_C, {"city_sig": sign(SUP2_C, th11),
                            "instrument_verified": True})
        report("mou11_authorizer_tier3_two_city_keys",
               self_cs and city_cs and s == 200
               and b.get("status") == "EXECUTED",
               (self_cs, city_cs, s))

        # mou12 — nonce replay + post-approval tamper
        n12 = nonce()
        (s, b), _o = file_tier2(A, mid, nonce_v=n12)
        q12 = b.get("id")
        (s2, b2), _o = file_tier2(A, mid, nonce_v=n12)
        replay = s2 == 403
        A.sqlw("UPDATE mou_queries SET frag='ZZZ' WHERE id=?", (q12,))
        s, det = req(A.port, "GET", "/mou/pending", AUTH_J)
        qh12 = [q for q in det["queries"] if q["id"] == q12][0][
            "query_hash"]
        s, b = req(A.port, "POST", "/mou/query/%s/countersign" % q12,
                   AUTH_J, {"countersig": sign(AUTH_J, qh12)})
        s2, det = req(A.port, "GET", "/mou/query/" + q12, AUTH_J)
        report("mou12_replay_and_tamper_refused",
               replay and s == 403 and det.get("status") == "REFUSED",
               (replay, s, det.get("status")))

        # mou13 — rank buys nothing: a captain EAU is countersigned
        # exactly like a detective; the captain cannot countersign
        s, b = enroll(A, mid, user=EAU_J2, rank="captain")
        (s, b), _o = file_tier2(A, mid, user=EAU_J2)
        q13 = b.get("id")
        s, det = req(A.port, "GET", "/mou/pending", AUTH_J)
        qh13 = [q for q in det["queries"] if q["id"] == q13][0][
            "query_hash"]
        s, b = req(A.port, "POST", "/mou/query/%s/countersign" % q13,
                   EAU_J2, {"countersig": sign(EAU_J2, qh13)})
        report("mou13_rank_exception_refused", s == 403, (s, b))

        # mou14 — Authorizer cannot be enrolled as their own EAU
        s, b = req(A.port, "POST", "/mou/users", AUTH_J, {
            "mou_id": mid, "username": AUTH_J, "display_name": "x",
            "rank_role": "detective", "certs": []})
        report("mou14_authorizer_not_eau", s == 403, (s, b))
        # unenrolled EAU cannot file
        (s, b), _o = file_tier2(A, mid, user=EAU_J3)
        report("mou14b_unenrolled_eau_denied", s == 403, (s, b))

        # mou15 — cross-agency invisibility + uniform denial shape
        s1, b1 = req(A.port, "GET", "/mou/agreements/" + mid, AUTH_B)
        s2, b2 = req(A.port, "GET", "/mou/query/" + qid, EAU_B)
        s3, b3 = req(A.port, "GET", "/mou/query/" + qid, SUP_W)
        s4, b4 = req(A.port, "GET", "/mou/query/" + "0" * 32, EAU_J1)
        s5, b5 = req(A.port, "GET", "/mou/query/" + qid, FDN)
        report("mou15_invisibility_and_uniform_denial",
               (s1, s2, s3, s4) == (403, 403, 403, 403)
               and b1 == b2 == b3 == b4 == {"error": "denied"}
               and s5 == 200 and "results" not in b5,
               (s1, s2, s3, s4, s5))

        # mou16 — portal-only fence: MOU roles have no Janus surface
        s, b = req(A.port, "GET",
                   "/search?plate=XYZ&case=2027-1001&why=x", EAU_J1)
        f1 = s == 403
        s, b = req(A.port, "POST", "/tier3/request", EAU_J1, {})
        f2 = s == 403
        s, b = req(A.port, "GET", "/mou/agreements/" + mid, DET_C)
        f3 = s == 403
        report("mou16_portal_only_fence", f1 and f2 and f3,
               (f1, f2, f3))

        # mou17 — Tier 1 interests: city-approved, stubs only
        s, b = req(A.port, "POST", "/mou/interests", EAU_J1,
                   {"mou_id": mid, "plate": "XYZ123"})
        iid = b.get("id")
        s, b = req(A.port, "GET", "/mou/stubs", EAU_J1)
        before = b.get("stubs") == []
        s, b = req(A.port, "POST", "/mou/interests/%s/approve" % iid,
                   SUP_C, {})
        appr = s == 200
        A.sqlw("INSERT INTO hits(ts, cam, read_plate, entry_plate, "
               "state, list_name, category, status, agency) VALUES "
               "(?, 'CAM-C1', 'XYZ123', 'XYZ123', 'AR', 'mou-test', "
               "'evidence', 'PENDING', 'cabot')",
               (now_iso(),))
        s, b = req(A.port, "GET", "/mou/stubs", EAU_J1)
        stub = b.get("stubs", [])
        report("mou17_tier1_stubs",
               before and appr and len(stub) == 1
               and set(stub[0]) == {"interest", "ts", "cam"},
               (before, appr, stub))

        # mou18 — kill switch: ONE key suspends; restart needs three
        (s, b), _o = file_tier2(A, mid)
        q18 = b.get("id")
        s, b = req(A.port, "POST", "/mou/agreements/%s/suspend" % mid,
                   FDN, {})
        susp = s == 200 and b.get("status") == "SUSPENDED"
        (s, b), _o = file_tier2(A, mid)
        denied_while = s == 403
        s, det = req(A.port, "GET", "/mou/query/" + q18, AUTH_J)
        voided = det.get("status") == "VOID"
        out = countersign_all(A, mid)
        s, det = req(A.port, "GET", "/mou/agreements/" + mid, FDN)
        back = det.get("status") == "ACTIVE"
        report("mou18_kill_switch_and_three_key_restart",
               susp and denied_while and voided and back,
               (susp, denied_while, voided, back))

        # mou19 — city per-EAU kill switch
        (s, b), _o = file_tier2(A, mid, user=EAU_J2)
        q19 = b.get("id")
        rows = A.sql("SELECT id FROM mou_eaus WHERE mou_id=? AND "
                     "username=?", (mid, EAU_J2))
        s, b = req(A.port, "POST", "/mou/users/%s/suspend" % rows[0][0],
                   SUP_C, {})
        cs = s == 200
        s, det = req(A.port, "GET", "/mou/pending", AUTH_J)
        qh19 = [q for q in det["queries"] if q["id"] == q19][0][
            "query_hash"]
        s, b = req(A.port, "POST", "/mou/query/%s/countersign" % q19,
                   AUTH_J, {"countersig": sign(AUTH_J, qh19)})
        report("mou19_city_per_eau_suspend_blocks_execution",
               cs and s == 403, (cs, s))

        # mou20 — expiry: a short-lived MOU dies on schedule, and a
        # query filed before death cannot execute after it
        mid20 = activate_mou(A, expiry=now_iso(
            datetime.now(timezone.utc) + timedelta(seconds=4)))
        s, b = req(A.port, "POST", "/mou/users", AUTH_J, {
            "mou_id": mid20, "username": EAU_J1, "display_name": "x",
            "rank_role": "detective", "certs": ["cjis"]})
        (s, b), _o = file_tier2(A, mid20)
        q20 = b.get("id")
        time.sleep(5)
        (s, b), _o = file_tier2(A, mid20)
        after = s == 403
        s, det = req(A.port, "GET", "/mou/pending", AUTH_J)
        row = [q for q in det["queries"] if q["id"] == q20]
        if row:
            s, b = req(A.port, "POST",
                       "/mou/query/%s/countersign" % q20, AUTH_J,
                       {"countersig": sign(AUTH_J, row[0]["query_hash"])})
            exec_after = s == 403
        else:
            exec_after = True  # queue no longer offers it: also dead
        report("mou20_hard_expiry", after and exec_after,
               (after, exec_after))

        # mou24 — QUEUED model: no execution before countersign,
        # and the standing keys (Foundation + City) take NO per-query
        # action — the Authorizer's signature alone releases a
        # queued Tier 2 under the standing grants
        (s, b), _o = file_tier2(A, mid)
        q24 = b.get("id")
        time.sleep(1)
        s, det = req(A.port, "GET", "/mou/query/" + q24, EAU_J1)
        still_queued = det.get("status") == "PENDING" \
            and "results" not in det
        s, det = req(A.port, "GET", "/mou/pending", AUTH_J)
        qh24 = [q for q in det["queries"] if q["id"] == q24][0][
            "query_hash"]
        s, b = req(A.port, "POST", "/mou/query/%s/countersign" % q24,
                   AUTH_J, {"countersig": sign(AUTH_J, qh24)})
        report("mou24_queued_execution_only_on_countersign",
               still_queued and s == 200
               and b.get("status") == "EXECUTED",
               (still_queued, s))

        # mou25 — revocation mid-queue blocks execution: the City
        # suspends alone; the queued request is VOID and a late
        # countersign is refused. Restart needs all three keys.
        (s, b), _o = file_tier2(A, mid)
        q25 = b.get("id")
        s, det = req(A.port, "GET", "/mou/pending", AUTH_J)
        qh25 = [q for q in det["queries"] if q["id"] == q25][0][
            "query_hash"]
        s, b = req(A.port, "POST", "/mou/agreements/%s/suspend" % mid,
                   SUP_C, {})
        city_solo = s == 200 and b.get("status") == "SUSPENDED"
        s, b = req(A.port, "POST", "/mou/query/%s/countersign" % q25,
                   AUTH_J, {"countersig": sign(AUTH_J, qh25)})
        blocked = s == 403
        s, det = req(A.port, "GET", "/mou/query/" + q25, AUTH_J)
        voided25 = det.get("status") == "VOID"
        countersign_all(A, mid)
        s, det = req(A.port, "GET", "/mou/agreements/" + mid, FDN)
        report("mou25_revocation_mid_queue_blocks",
               city_solo and blocked and voided25
               and det.get("status") == "ACTIVE",
               (city_solo, blocked, voided25, det.get("status")))

        # mou26 — standing-grant expiry mid-queue blocks a Tier 3
        # that was filed AND countersigned while the MOU was live:
        # the city's queued approval lands after expiry -> HELD
        mid26 = activate_mou(A, expiry=now_iso(
            datetime.now(timezone.utc) + timedelta(seconds=6)))
        s, b = req(A.port, "POST", "/mou/users", AUTH_J, {
            "mou_id": mid26, "username": EAU_J1, "display_name": "x",
            "rank_role": "detective", "certs": ["cjis"]})
        (s, b), _o = file_tier3(A, mid26)
        t26 = b.get("id")
        s, det = req(A.port, "GET", "/mou/pending", AUTH_J)
        th26 = [q for q in det["tier3"] if q["id"] == t26][0][
            "query_hash"]
        s, b = req(A.port, "POST", "/mou/tier3/%s/countersign" % t26,
                   AUTH_J, {"countersig": sign(AUTH_J, th26)})
        cs_ok = s == 200 and b.get("status") == "AUTHORIZED"
        time.sleep(7)
        s, b = req(A.port, "POST", "/mou/tier3/%s/approve" % t26,
                   SUP2_C, {"city_sig": sign(SUP2_C, th26),
                            "instrument_verified": True})
        held = s == 403
        s, det = req(A.port, "GET", "/mou/tier3/" + t26, AUTH_J)
        report("mou26_standing_expiry_mid_queue_holds_tier3",
               cs_ok and held and det.get("status") == "HELD",
               (cs_ok, held, det.get("status")))

        # mou21 — re-key: two parties, old key retired, fresh
        # three-key round restores ACTIVE under the new Authorizer
        rk = canon({"mou": mid, "new_authorizer_user": AUTH2_J,
                    "cause": "routine"})
        s, b = req(A.port, "POST", "/mou/agreements/%s/rekey" % mid,
                   FDN, {"new_authorizer_user": AUTH2_J,
                         "new_authorizer_name": "N. Ew",
                         "cause": "routine", "notice_sent": True,
                         "sig": sign(FDN, rk)})
        step1 = s == 200 and b.get("status") == "REKEY_PENDING"
        s, b = req(A.port, "POST", "/mou/agreements/%s/rekey" % mid,
                   SUP_C, {"new_authorizer_user": AUTH2_J,
                           "new_authorizer_name": "N. Ew",
                           "cause": "routine", "notice_sent": True,
                           "sig": sign(SUP_C, rk)})
        step2 = s == 200 and b.get("status") == "DRAFT"
        (s, b), _o = file_tier2(A, mid)
        dead_until_rekeyed = s == 403
        out = countersign_all(A, mid, authorizer=AUTH2_J)
        s, det = req(A.port, "GET", "/mou/agreements/" + mid, FDN)
        report("mou21_rekey_ceremony",
               step1 and step2 and dead_until_rekeyed
               and det.get("status") == "ACTIVE"
               and det.get("authorizer_user") == AUTH2_J,
               (step1, step2, dead_until_rekeyed, det.get("status")))

        # mou22 — scope: an MOU without Tier 3 refuses Tier 3
        mid22 = activate_mou(A, tiers=(2,))
        s, b = req(A.port, "POST", "/mou/users", AUTH_J, {
            "mou_id": mid22, "username": EAU_J1, "display_name": "x",
            "rank_role": "detective", "certs": ["cjis"]})
        (s, b), _o = file_tier3(A, mid22)
        report("mou22_tier_not_in_scope", s == 403, (s, b))

        # mou27 — countersign queue carries the DISPLAY fields the
        # signer must review (frag, purpose, instrument), and the
        # city holder's queue carries pending Tier 1 interests
        (s, b), _o = file_tier2(A, mid)
        q27 = b.get("id")
        # NB: since mou21, mid's Authorizer is AUTH2_J.
        s, det = req(A.port, "GET", "/mou/pending", AUTH2_J)
        item = [q for q in det["queries"] if q["id"] == q27][0]
        disp = item.get("frag") == "XYZ" \
            and item.get("purpose") == "investigation" \
            and "legal_basis" in item
        s, b = req(A.port, "POST", "/mou/interests", EAU_J1,
                   {"mou_id": mid, "plate": "QQQ777"})
        i27 = b.get("id")
        s, det = req(A.port, "GET", "/mou/pending", SUP_C)
        intq = [i for i in det.get("interests", [])
                if i["id"] == i27]
        report("mou27_queue_display_and_interest_queue",
               disp and len(intq) == 1
               and intq[0].get("plate") == "QQQ777",
               (disp, intq))

        # mou28 — the raw external case number is never stored:
        # the case_ref column carries the keyed hash only
        rows = A.sql("SELECT case_ref FROM mou_queries WHERE id=?",
                     (qid,))
        report("mou28_case_ref_keyed_only",
               rows and rows[0][0] == case_hash("JAX-2027-041")
               and rows[0][0] != "JAX-2027-041", rows)

        # mou29 — camera scope is a CEILING on every tier: an MOU
        # scoped to CAM-C1 never sees CAM-C2, even with an empty
        # per-query camera set
        ingest(A, ING_C, "CAM-C2", "XYZ777")
        mid29 = activate_mou(A, cameras=("CAM-C1",))
        s, b = req(A.port, "POST", "/mou/users", AUTH_J, {
            "mou_id": mid29, "username": EAU_J1, "display_name": "x",
            "rank_role": "detective", "certs": ["cjis"]})
        (s, b), _o = file_tier2(A, mid29)
        q29 = b.get("id")
        s, det = req(A.port, "GET", "/mou/pending", AUTH_J)
        qh29 = [q for q in det["queries"] if q["id"] == q29][0][
            "query_hash"]
        s, b = req(A.port, "POST", "/mou/query/%s/countersign" % q29,
                   AUTH_J, {"countersig": sign(AUTH_J, qh29)})
        s, b = req(A.port, "GET", "/mou/query/" + q29, EAU_J1)
        plates29 = [r["plate"] for r in b.get("results", {}).get(
            "reads", [])]
        t2_scope = "XYZ123" in plates29 and "XYZ777" not in plates29
        (s, b), _o = file_tier3(A, mid29)
        t29 = b.get("id")
        s, det = req(A.port, "GET", "/mou/pending", AUTH_J)
        th29 = [q for q in det["tier3"] if q["id"] == t29][0][
            "query_hash"]
        req(A.port, "POST", "/mou/tier3/%s/countersign" % t29,
            AUTH_J, {"countersig": sign(AUTH_J, th29)})
        s, b = req(A.port, "POST", "/mou/tier3/%s/approve" % t29,
                   SUP2_C, {"city_sig": sign(SUP2_C, th29),
                            "instrument_verified": True})
        s, b = req(A.port, "GET", "/mou/tier3/" + t29, EAU_J1)
        plates29t = [r["plate"] for r in b.get("results", {}).get(
            "reads", [])]
        t3_scope = "XYZ777" not in plates29t
        s, b = req(A.port, "POST", "/mou/interests", EAU_J1,
                   {"mou_id": mid29, "plate": "XYZ777"})
        i29 = b.get("id")
        req(A.port, "POST", "/mou/interests/%s/approve" % i29,
            SUP_C, {})
        A.sqlw("INSERT INTO hits(ts, cam, read_plate, entry_plate, "
               "state, list_name, category, status, agency) VALUES "
               "(?, 'CAM-C2', 'XYZ777', 'XYZ777', 'AR', 'mou-test', "
               "'evidence', 'PENDING', 'cabot')", (now_iso(),))
        s, b = req(A.port, "GET", "/mou/stubs", EAU_J1)
        stub_scope = all(st["cam"] != "CAM-C2"
                         for st in b.get("stubs", []))
        report("mou29_camera_ceiling_all_tiers",
               t2_scope and t3_scope and stub_scope,
               (t2_scope, t3_scope, stub_scope, plates29))

        # mou30 — executed results die with the grant: after a
        # suspension, even the requester cannot read them back
        s, b = req(A.port, "POST", "/mou/agreements/%s/suspend" % mid,
                   FDN, {})
        s, b = req(A.port, "GET", "/mou/query/" + qid, EAU_J1)
        dead = s == 403 and "results" not in b
        countersign_all(A, mid, authorizer=AUTH2_J)
        report("mou30_results_die_with_grant", dead, (s, b))

        # mou31 — Compact bypass closed: a dual-holding agency with
        # an ACTIVE MOU cannot query through /share/query
        A.sqlw("INSERT OR REPLACE INTO partners(agency, endpoint, "
               "audit_key_fingerprint, pubkey_pem, agreement_ref, "
               "status, added_by, added_ts) VALUES ('jacksonville', "
               "'', '', '', 'test', 'active', 'suite', ?)",
               (now_iso(),))
        s, b = req(A.port, "POST", "/share/query", PART_J, {
            "agency": "jacksonville", "plate_fragment": "XYZ",
            "case_ref": "JAX-2027-041", "why": "compact attempt",
            "basis_type": "court_order"})
        blocked_entries = [e for e in audit_entries(A, "SHARE_BLOCKED")
                           if e.get("missing")
                           == "mou_supersedes_compact"]
        report("mou31_compact_bypass_closed",
               s == 403 and len(blocked_entries) >= 1, (s, b))

        # mou23 — UI surface serves HTML
        r = urllib.request.Request(
            "http://127.0.0.1:%d/mou/ui" % A.port, method="GET")
        r.add_header("X-Noctua-User", EAU_J1)
        r.add_header("X-Noctua-Key", KEYS[EAU_J1])
        try:
            with urllib.request.urlopen(r, timeout=30) as resp:
                html = resp.read().decode()
                ct = resp.headers.get("Content-Type", "")
            ui_ok = resp.status == 200 and "text/html" in ct \
                and "External Agency Portal" in html
        except Exception as e:
            ui_ok = False
            html = str(e)
        report("mou23_portal_ui_serves", ui_ok, html[:80])
    finally:
        A.stop()
    fails = [n for n, ok in RESULTS if not ok]
    print("TOTAL %d/%d" % (len(RESULTS) - len(fails), len(RESULTS)))
    if fails:
        print("FAILURES: %s" % ", ".join(fails))
        return 1
    print("SUCCESS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
