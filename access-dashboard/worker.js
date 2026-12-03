// SURNIA Access Dashboard — grant / revoke console for the gated SURNIA builds.
// VESPER · the evening watch
// One Worker serves the dashboard UI and the API behind it. The registry lives
// in KV (binding REGISTRY). Grant/revoke actions rewrite the Cloudflare Access
// policies of the per-build scanner apps, using a scoped API token held as the
// CF_API_TOKEN Worker secret. Browser requests arrive through Cloudflare
// Access on surnia-access.autviam.net and are accepted only for the owner's
// email header; machine requests use an X-Admin-Secret header checked against
// KV key "config" (used by Vesper's form-sync and verification).

const ACCT = "4acdd1876646650e0e0a832c61611bc0";
const COREY = "coreyspangler@gmail.com";
const POLICY_NAME = "SURNIA approved users (dashboard-managed)";

// Per-build groups -> the Access app/policy pairs each switch controls.
const GROUPS = {
  portal: [
    { app: "1aeb5a03-7e2f-4cc1-b308-d5853fd3c4f9", policy: "2335800d-3bec-423f-b44f-294ffc623a95" }, // /portal/ — the front door
  ],
  live: [
    { app: "d67ce931-dee2-493e-9e0f-a030a73bf6b5", policy: "773e921b-3651-4135-8f75-d1823e1ae88d" }, // /mobile/
  ],
  demo: [
    { app: "bce74aab-bf0d-4159-99dc-32ea59a1c098", policy: "c90e0fa2-1596-428e-a966-10f2f66271c8" }, // /kincade/
  ],
  ocr: [
    { app: "ef1d2729-a821-4cbc-9fbd-a44fd8101e10", policy: "3db277ae-2398-4bb7-8bf9-281d231e8499" }, // /ocr-tester/
  ],
  test: [
    { app: "e2c48400-935a-4bca-9cb5-feb4af9a6472", policy: "95915386-32de-47ab-b050-5071cb245c6a" }, // /tester/
    { app: "8f142e54-db67-4ad7-8aba-c18b2efef547", policy: "dc877969-1c31-4e21-acee-12d7973510d4" }, // /app/ (Variant B)
  ],
};
// Preview deployments (*.surnia-field-kit.pages.dev) admit anyone with any grant.
const PREVIEWS = { app: "2ca85f2a-0e7a-4dd5-8804-34daef68e2ca", policy: "9b302bfa-f84e-4b38-ba15-bb7b8ad4bcf4" };
const GROUP_LABELS = { portal: "Front Door (portal page)", live: "SURNIA Mobile — live", demo: "Kincade Demo", ocr: "OCR Tester", test: "Test builds" };
// The Android apps are offline and hand-delivered: no sign-in can be enforced
// inside them, so these "grants" are the distribution record — who was given
// which APK build, when, and by whom. They never touch an Access policy.
const APK_LABELS = { apk_mobile: "SURNIA Mobile — Android app", apk_demo: "Kincade Demo — Android app", apk_ocr: "OCR Tester — Android app" };
const ALL_LABELS = { ...GROUP_LABELS, ...APK_LABELS };
const WEB_KEYS = Object.keys(GROUP_LABELS);
const APK_KEYS = Object.keys(APK_LABELS);
const ALL_KEYS = [...WEB_KEYS, ...APK_KEYS];
const emptyGrants = () => Object.fromEntries(ALL_KEYS.map((k) => [k, false]));

// Apply a new grants object to a record: fills any missing build keys,
// maintains per-build grant_meta (granted_at / granted_by / revoked_at), and
// returns the list of builds that changed, for the audit log.
function applyGrants(rec, grants, actor) {
  const next = { ...emptyGrants(), ...(grants || {}) };
  const prev = { ...emptyGrants(), ...(rec.grants || {}) };
  rec.grant_meta = rec.grant_meta || {};
  const changed = [];
  for (const k of ALL_KEYS) {
    if (!!next[k] === !!prev[k]) continue;
    const meta = rec.grant_meta[k] || {};
    if (next[k]) { meta.granted_at = now(); meta.granted_by = actor; delete meta.revoked_at; }
    else { meta.revoked_at = now(); }
    rec.grant_meta[k] = meta;
    changed.push({ build: k, granted: !!next[k] });
  }
  rec.grants = next;
  return changed;
}

const now = () => new Date().toISOString();
const normEmail = (e) => String(e || "").trim().toLowerCase();

async function getConfig(env) {
  const raw = await env.REGISTRY.get("config");
  return raw ? JSON.parse(raw) : {};
}

async function auth(req, env) {
  const email = req.headers.get("cf-access-authenticated-user-email");
  if (email && normEmail(email) === COREY) return { actor: COREY, via: "access" };
  const secret = req.headers.get("x-admin-secret");
  if (secret) {
    const cfg = await getConfig(env);
    if (cfg.admin_secret && secret === cfg.admin_secret) return { actor: "vesper (machine)", via: "secret" };
  }
  return null;
}

async function listPeople(env) {
  const people = [];
  let cursor;
  do {
    const page = await env.REGISTRY.list({ prefix: "person:", cursor, limit: 1000 });
    for (const k of page.keys) {
      const raw = await env.REGISTRY.get(k.name);
      if (raw) people.push(JSON.parse(raw));
    }
    cursor = page.list_complete ? undefined : page.cursor;
  } while (cursor);
  people.sort((a, b) => (a.name || a.email).localeCompare(b.name || b.email));
  return people;
}

async function getPerson(env, email) {
  const raw = await env.REGISTRY.get("person:" + normEmail(email));
  return raw ? JSON.parse(raw) : null;
}

async function putPerson(env, rec) {
  rec.updated_at = now();
  await env.REGISTRY.put("person:" + normEmail(rec.email), JSON.stringify(rec));
  return rec;
}

async function audit(env, actor, action, email, detail) {
  const raw = await env.REGISTRY.get("audit");
  const log = raw ? JSON.parse(raw) : [];
  log.unshift({ ts: now(), actor, action, email: email || "", detail: detail || "" });
  await env.REGISTRY.put("audit", JSON.stringify(log.slice(0, 1000)));
}

async function getAudit(env) {
  const raw = await env.REGISTRY.get("audit");
  return raw ? JSON.parse(raw) : [];
}

async function putPolicy(env, ref, emails) {
  const include = emails.map((e) => ({ email: { email: e } }));
  const res = await fetch(
    `https://api.cloudflare.com/client/v4/accounts/${ACCT}/access/apps/${ref.app}/policies/${ref.policy}`,
    {
      method: "PUT",
      headers: { Authorization: `Bearer ${env.CF_API_TOKEN}`, "Content-Type": "application/json" },
      body: JSON.stringify({ name: POLICY_NAME, decision: "allow", precedence: 1, include }),
    }
  );
  const data = await res.json();
  if (!data.success) throw new Error("policy update failed: " + JSON.stringify(data.errors || data).slice(0, 300));
}

// Recompute every policy's allow list from the registry. Corey is always in.
// With a CF_API_TOKEN secret the Worker rewrites the policies itself, live.
// Without one (the current state — the account's tooling could not mint a
// scoped token), the registry stays canonical and the Worker flags a pending
// sync; Vesper's reconciler applies it to the policies within ~15 minutes.
async function syncPolicies(env) {
  if (!env.CF_API_TOKEN) {
    await env.REGISTRY.put("sync", JSON.stringify({ pending: true, requested_at: now(), applied_at: null }));
    return { queued: true };
  }
  const people = await listPeople(env);
  const approved = people.filter((p) => p.status === "approved");
  for (const [group, refs] of Object.entries(GROUPS)) {
    const emails = [COREY, ...approved.filter((p) => p.grants && p.grants[group]).map((p) => normEmail(p.email))];
    for (const ref of refs) await putPolicy(env, ref, [...new Set(emails)]);
  }
  const anyGrant = approved.filter((p) => p.grants && WEB_KEYS.some((k) => p.grants[k])).map((p) => normEmail(p.email));
  await putPolicy(env, PREVIEWS, [...new Set([COREY, ...anyGrant])]);
  await env.REGISTRY.put("sync", JSON.stringify({ pending: false, requested_at: null, applied_at: now() }));
  return { queued: false };
}

async function getSync(env) {
  const raw = await env.REGISTRY.get("sync");
  return raw ? JSON.parse(raw) : { pending: false, applied_at: null };
}

function json(data, status = 200) {
  return new Response(JSON.stringify(data), { status, headers: { "Content-Type": "application/json" } });
}

async function api(req, env, url) {
  const path = url.pathname;
  if (path === "/api/state" && req.method === "GET") {
    return json({ people: await listPeople(env), audit: (await getAudit(env)).slice(0, 100), groups: GROUP_LABELS, apk_groups: APK_LABELS, sync: await getSync(env), live: !!env.CF_API_TOKEN });
  }
  if (req.method !== "POST") return json({ error: "not found" }, 404);
  const body = await req.json().catch(() => ({}));
  const actor = req.__actor;

  if (path === "/api/intake") {
    // Machine intake from the Google Form sync. Creates a pending record.
    const email = normEmail(body.email);
    if (!email) return json({ error: "email required" }, 400);
    const existing = await getPerson(env, email);
    if (existing) return json({ ok: true, existing: true, status: existing.status });
    const requested = Array.isArray(body.requested_builds) ? body.requested_builds.filter((k) => ALL_KEYS.includes(k)) : [];
    const rec = await putPerson(env, {
      name: body.name || "", email, agency: body.agency || "", supervisor: body.supervisor || "",
      role: body.role || "", why: body.why || "", source: "form", form_response_id: body.response_id || "",
      status: "pending", grants: emptyGrants(), requested_builds: requested, created_at: now(),
    });
    await audit(env, actor, "request received", email, "via access request form; builds requested: " + (requested.map((k) => ALL_LABELS[k]).join(", ") || "none specified"));
    return json({ ok: true, created: true, person: rec });
  }

  if (path === "/api/add") {
    const email = normEmail(body.email);
    if (!email || !body.name) return json({ error: "name and email required" }, 400);
    if (email === COREY) return json({ error: "owner is always allowed" }, 400);
    const rec = { name: body.name, email, agency: body.agency || "", supervisor: body.supervisor || "",
      role: body.role || "", why: body.why || "", source: "manual", status: "approved",
      grants: emptyGrants(), grant_meta: {}, granted_by: actor, granted_at: now(), created_at: now() };
    const changed = applyGrants(rec, body.grants || { live: true }, actor);
    await putPerson(env, rec);
    const sync = await syncPolicies(env);
    await audit(env, actor, "grant (manual add)", email, "builds: " + (changed.filter((c) => c.granted).map((c) => ALL_LABELS[c.build]).join(", ") || "none"));
    return json({ ok: true, person: rec });
  }

  if (path === "/api/approve") {
    const email = normEmail(body.email);
    const rec = await getPerson(env, email);
    if (!rec) return json({ error: "no such request" }, 404);
    rec.status = "approved";
    const changed = applyGrants(rec, body.grants || rec.grants || { live: true }, actor);
    rec.granted_by = actor; rec.granted_at = now(); delete rec.revoked_at; delete rec.denied_at;
    await putPerson(env, rec);
    const sync = await syncPolicies(env);
    await audit(env, actor, "approve", email, "builds: " + (changed.filter((c) => c.granted).map((c) => ALL_LABELS[c.build]).join(", ") || "none"));
    return json({ ok: true, person: rec, sync });
  }

  if (path === "/api/deny") {
    const email = normEmail(body.email);
    const rec = await getPerson(env, email);
    if (!rec) return json({ error: "no such request" }, 404);
    rec.status = "denied"; rec.denied_at = now(); rec.denied_by = actor;
    await putPerson(env, rec);
    await audit(env, actor, "deny", email, "");
    return json({ ok: true, person: rec });
  }

  if (path === "/api/grants") {
    const email = normEmail(body.email);
    const rec = await getPerson(env, email);
    if (!rec) return json({ error: "no such person" }, 404);
    const changed = applyGrants(rec, body.grants || rec.grants, actor);
    await putPerson(env, rec);
    let sync = null;
    if (rec.status === "approved") sync = await syncPolicies(env);
    for (const c of changed) await audit(env, actor, c.granted ? "grant" : "ungrant", email, "build: " + ALL_LABELS[c.build]);
    if (!changed.length) await audit(env, actor, "builds changed (no change)", email, "");
    return json({ ok: true, person: rec, sync });
  }

  if (path === "/api/revoke") {
    const email = normEmail(body.email);
    const rec = await getPerson(env, email);
    if (!rec) return json({ error: "no such person" }, 404);
    const had = ALL_KEYS.filter((k) => rec.grants && rec.grants[k]).map((k) => ALL_LABELS[k]);
    applyGrants(rec, emptyGrants(), actor);
    rec.status = "revoked"; rec.revoked_at = now(); rec.revoked_by = actor;
    await putPerson(env, rec);
    const sync = await syncPolicies(env);
    await audit(env, actor, "revoke", email, "builds removed: " + (had.join(", ") || "none"));
    return json({ ok: true, person: rec, sync });
  }

  return json({ error: "not found" }, 404);
}

const PAGE = `<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>SURNIA Access — Grant &amp; Revoke</title>
<style>
  :root{--bg:#10151c;--panel:#171e28;--panel2:#1d2634;--line:#2b3648;--text:#e8edf4;--muted:#93a1b5;--accent:#d9a441;--ok:#3fae6a;--bad:#d05555;--pend:#c9a227}
  *{box-sizing:border-box} body{margin:0;background:var(--bg);color:var(--text);font:15px/1.5 "Segoe UI",system-ui,sans-serif}
  header{padding:20px 28px;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:8px}
  h1{font-size:21px;margin:0;letter-spacing:.04em} h1 span{color:var(--accent)}
  h2{font-size:14px;text-transform:uppercase;letter-spacing:.12em;color:var(--muted);margin:26px 0 10px}
  main{max-width:1080px;margin:0 auto;padding:8px 28px 48px}
  .sub{color:var(--muted);font-size:13px}
  .card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:12px 0}
  table{width:100%;border-collapse:collapse} th,td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top;font-size:14px}
  th{color:var(--muted);font-weight:600;font-size:12px;text-transform:uppercase;letter-spacing:.08em}
  .chip{display:inline-block;padding:1px 9px;border-radius:20px;font-size:12px;font-weight:600}
  .chip.approved{background:#173d28;color:#7bd8a4}.chip.pending{background:#3d3417;color:#e8cd6d}.chip.revoked,.chip.denied{background:#3d1d1d;color:#e89a9a}
  button{background:var(--panel2);color:var(--text);border:1px solid var(--line);border-radius:7px;padding:6px 13px;cursor:pointer;font-size:13px}
  button:hover{border-color:var(--accent)} button.primary{background:var(--accent);color:#141414;border-color:var(--accent);font-weight:600}
  button.danger:hover{border-color:var(--bad);color:#f0b0b0}
  label.sw{display:inline-flex;align-items:center;gap:6px;margin:2px 10px 2px 0;font-size:13px;color:var(--muted);cursor:pointer}
  label.sw input{accent-color:var(--accent);width:16px;height:16px}
  input[type=text],input[type=email],textarea{background:#0d1117;border:1px solid var(--line);color:var(--text);border-radius:7px;padding:8px 10px;width:100%;font:inherit;font-size:14px}
  .grid{display:grid;grid-template-columns:1fr 1fr;gap:12px} .grid .full{grid-column:1/-1}
  .why{color:var(--muted);font-size:13px;white-space:pre-wrap}
  .audit{font-size:13px;color:var(--muted)} .audit b{color:var(--text);font-weight:600}
  .empty{color:var(--muted);padding:10px 2px}
  #msg{position:fixed;bottom:18px;left:50%;transform:translateX(-50%);background:var(--panel2);border:1px solid var(--accent);padding:9px 18px;border-radius:8px;display:none}
  @media(max-width:720px){.grid{grid-template-columns:1fr}}
</style></head><body>
<header><h1>SURNIA <span>Access</span></h1><div class="sub">Grant &amp; revoke console for the gated SURNIA builds — access is per person, per build. The Android apps are offline and hand-delivered, so their switches here are the hand-out record: who was given which build, when, and by whom.</div></header>
<main>
  <div id="syncbar"></div>
  <h2>Pending requests</h2><div id="pending"></div>
  <h2>People</h2><div class="card" style="padding:4px 8px"><table><thead><tr><th>Person</th><th>Agency / role</th><th>Status</th><th>Builds</th><th></th></tr></thead><tbody id="people"></tbody></table></div>
  <h2>Add a person directly</h2>
  <div class="card"><form id="addform"><div class="grid">
    <div><label>Full name<input type="text" id="a-name" required></label></div>
    <div><label>Sign-in email<input type="email" id="a-email" required></label></div>
    <div><label>Agency / organization<input type="text" id="a-agency"></label></div>
    <div><label>Supervisor (Agency Authorizer)<input type="text" id="a-supervisor"></label></div>
    <div><label>Role<input type="text" id="a-role"></label></div>
    <div><label>Why (note for the record)<input type="text" id="a-why"></label></div>
    <div class="full" id="a-grants"></div>
  </div><p><button class="primary" type="submit">Grant access</button></p></form></div>
  <h2>Audit log</h2><div class="card audit" id="audit"></div>
</main><div id="msg"></div>
<script>
const WEB = [["portal","Front Door (portal page)"],["live","SURNIA Mobile — live"],["demo","Kincade Demo"],["ocr","OCR Tester"],["test","Test builds"]];
const APK = [["apk_mobile","SURNIA Mobile — Android app"],["apk_demo","Kincade Demo — Android app"],["apk_ocr","OCR Tester — Android app"]];
const ALL = WEB.concat(APK);
const LABELS = {}; ALL.forEach(([k,l])=>LABELS[k]=l);
let state = {people:[], audit:[]};
const $ = (s)=>document.querySelector(s);
function msg(t){ const m=$("#msg"); m.textContent=t; m.style.display="block"; setTimeout(()=>m.style.display="none",3200); }
async function load(){ const r = await fetch("/api/state"); state = await r.json(); render(); }
async function post(path, body){ const r = await fetch(path,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)}); const d = await r.json(); if(!r.ok){ msg(d.error||"Something failed"); throw new Error(d.error||r.status); } return d; }
function grantBoxes(prefix, grants){ const boxes=(arr)=>arr.map(([g,l])=>'<label class="sw"><input type="checkbox" id="'+prefix+"-"+g+'" '+(grants&&grants[g]?"checked":"")+">"+l+"</label>").join(""); return '<div><span class="sub">Web builds (sign-in enforced):</span><br>'+boxes(WEB)+'</div><div style="margin-top:6px"><span class="sub">Android apps (offline, hand-delivered — checking one records the hand-out):</span><br>'+boxes(APK)+"</div>"; }
function readGrants(prefix){ const o={}; for(const [g] of ALL) o[g]=document.getElementById(prefix+"-"+g).checked; return o; }
function buildStatus(p){ return ALL.map(([k,l])=>{ const m=(p.grant_meta||{})[k]||{}; let s; if(p.grants&&p.grants[k]) s="approved"+(m.granted_at?" · "+new Date(m.granted_at).toLocaleDateString():""); else if(m.revoked_at) s="revoked · "+new Date(m.revoked_at).toLocaleDateString(); else if((p.requested_builds||[]).includes(k)) s=(p.status==="pending"?"requested":"requested — not granted"); else s="—"; return esc(l)+": "+s; }).join("<br>"); }
function esc(s){ return String(s||"").replace(/[&<>"]/g, c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c])); }
function render(){
  const sb = $("#syncbar");
  if (state.live) sb.innerHTML = '<div class="card" style="border-color:var(--ok)">Gate link: <b>live</b> — grants and revokes rewrite the sign-in policies the moment you make them.</div>';
  else if (state.sync && state.sync.pending) sb.innerHTML = '<div class="card" style="border-color:var(--pend)">Gate link: a change is <b>queued</b> — it applies to the sign-in policies within about 15 minutes (last applied: '+(state.sync.applied_at ? new Date(state.sync.applied_at).toLocaleString() : "never")+').</div>';
  else sb.innerHTML = '<div class="card">Gate link: registry and sign-in policies are in step'+(state.sync && state.sync.applied_at ? ' (last applied '+new Date(state.sync.applied_at).toLocaleString()+')' : '')+'. New changes apply within about 15 minutes.</div>';
  const pend = state.people.filter(p=>p.status==="pending");
  $("#pending").innerHTML = pend.length ? pend.map(p=>{ const pre={}; (p.requested_builds||[]).forEach(k=>pre[k]=true); if(!Object.keys(pre).length) pre.live=true; const req=(p.requested_builds||[]).map(k=>LABELS[k]).join(", "); return '<div class="card"><b>'+esc(p.name)+'</b> — '+esc(p.email)+'<br><span class="sub">'+esc(p.agency)+(p.role?" · "+esc(p.role):"")+(p.supervisor?" · supervisor: "+esc(p.supervisor):"")+'</span><div class="why">'+esc(p.why)+'</div>'+(req?'<p class="sub">Builds requested: <b style="color:var(--text)">'+esc(req)+'</b> (pre-checked below — adjust before approving)</p>':"")+'<p>'+grantBoxes("p-"+p.email.replace(/[^a-z0-9]/gi,"_"), pre)+'</p><p><button class="primary" onclick="approve(\''+p.email+'\')">Approve</button> <button class="danger" onclick="deny(\''+p.email+'\')">Deny</button></p></div>'; }).join("") : '<div class="empty">No pending requests. New form submissions land here automatically.</div>';
  const rows = state.people.filter(p=>p.status!=="pending");
  $("#people").innerHTML = rows.length ? rows.map(p=>{
    const dis = p.status!=="approved" ? "disabled" : "";
    const swset = (arr)=>arr.map(([g,l])=>'<label class="sw"><input type="checkbox" data-email="'+p.email+'" data-group="'+g+'" '+(p.grants&&p.grants[g]?"checked":"")+" "+dis+' onchange="chg(this)">'+l+"</label>").join("");
    const sw = swset(WEB)+'<br><span class="sub">Android apps (hand-out record):</span><br>'+swset(APK)+'<div class="sub" style="margin-top:6px">'+buildStatus(p)+"</div>";
    const act = p.status==="approved" ? '<button class="danger" onclick="revoke(\''+p.email+'\')">Revoke</button>' : (p.status==="revoked" ? '<button onclick="approve(\''+p.email+'\',true)">Restore</button>' : "");
    return "<tr><td><b>"+esc(p.name)+"</b><br><span class='sub'>"+esc(p.email)+"</span></td><td>"+esc(p.agency)+(p.role?"<br><span class='sub'>"+esc(p.role)+"</span>":"")+(p.supervisor?"<br><span class='sub'>Sup.: "+esc(p.supervisor)+"</span>":"")+'</td><td><span class="chip '+p.status+'">'+p.status+"</span></td><td>"+sw+"</td><td>"+act+"</td></tr>";
  }).join("") : '<tr><td colspan="5" class="empty">Nobody yet.</td></tr>';
  $("#audit").innerHTML = state.audit.length ? state.audit.map(a=>"<div><b>"+esc(a.action)+"</b> — "+esc(a.email)+" · "+esc(a.actor)+" · "+new Date(a.ts).toLocaleString()+(a.detail?" · "+esc(a.detail):"")+"</div>").join("") : "No actions logged yet.";
}
async function approve(email, restore){ const key="p-"+email.replace(/[^a-z0-9]/gi,"_"); const el=document.getElementById(key+"-live"); const grants = el ? readGrants(key) : undefined; await post("/api/approve",{email, grants}); msg(restore?"Access restored for ":"Approved: "+email); load(); }
async function deny(email){ await post("/api/deny",{email}); msg("Denied: "+email); load(); }
async function revoke(email){ await post("/api/revoke",{email}); msg("Revoked: "+email); load(); }
async function chg(box){ const email=box.dataset.email; const rec=state.people.find(p=>p.email===email); const grants=Object.assign({}, rec.grants); grants[box.dataset.group]=box.checked; await post("/api/grants",{email, grants}); msg("Builds updated for "+email); load(); }
$("#a-grants").innerHTML = grantBoxes("a", {live:true});
$("#addform").addEventListener("submit", async (e)=>{ e.preventDefault(); await post("/api/add",{name:$("#a-name").value, email:$("#a-email").value, agency:$("#a-agency").value, supervisor:$("#a-supervisor").value, role:$("#a-role").value, why:$("#a-why").value, grants:readGrants("a")}); msg("Access granted"); e.target.reset(); $("#a-grants").innerHTML = grantBoxes("a", {live:true}); load(); });
load();
</script></body></html>`;

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const who = await auth(req, env);
    if (!who) return new Response("Sign-in required. This console is restricted to the system owner.", { status: 403 });
    req.__actor = who.actor;
    try {
      if (url.pathname.startsWith("/api/")) return await api(req, env, url);
      if (url.pathname === "/" || url.pathname === "/index.html") {
        return new Response(PAGE, { headers: { "Content-Type": "text/html; charset=utf-8" } });
      }
      return new Response("Not found", { status: 404 });
    } catch (e) {
      return json({ error: String(e && e.message || e) }, 500);
    }
  },
};
