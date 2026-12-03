// SURNIA Access sync — run on the VM by cron (every ~15 minutes).
// VESPER · the evening watch
// 1) Pulls new Google Form responses ("SURNIA Access Request") and lands them
//    in the KV registry as pending requests.
// 2) Reconciles the Cloudflare Access policies of the gated SURNIA builds to
//    the registry (the dashboard's canonical record), then clears the
//    dashboard's "sync pending" flag.
// All Cloudflare work happens inside ONE connector `execute` call; the form
// responses are fetched here and handed in as data.
import { execFileSync } from "node:child_process";

const FORM_ID = "1GWKtsp35lzEIrhA4zvsVF8WTHpSK5Op-udzOV8Hk34A";
const ACCOUNT = "4acdd1876646650e0e0a832c61611bc0";

function run(cmd, args) {
  return execFileSync(cmd, args, { encoding: "utf8", maxBuffer: 32 * 1024 * 1024 });
}

// --- form structure: questionId -> field -------------------------------------
const form = JSON.parse(run("/opt/hatch/bin/hatch_gws_cli", ["forms", "forms", "get", "--params", JSON.stringify({ formId: FORM_ID })]));
const fieldByQid = {};
for (const item of form.items || []) {
  const q = item.questionItem && item.questionItem.question;
  if (!q) continue;
  const t = item.title || "";
  if (/full name/i.test(t)) fieldByQid[q.questionId] = "name";
  else if (/organization/i.test(t)) fieldByQid[q.questionId] = "agency";
  else if (/email address/i.test(t)) fieldByQid[q.questionId] = "email";
  else if (/why do you need/i.test(t)) fieldByQid[q.questionId] = "why";
  else if (/which build/i.test(t)) fieldByQid[q.questionId] = "builds";
}

// --- responses ----------------------------------------------------------------
const resp = JSON.parse(run("/opt/hatch/bin/hatch_gws_cli", ["forms", "forms", "responses", "list", "--params", JSON.stringify({ formId: FORM_ID, pageSize: 100 })]));
const submissions = [];
for (const r of resp.responses || []) {
  const rec = { response_id: r.responseId, submitted_at: r.createTime || "" };
  for (const [qid, ans] of Object.entries(r.answers || {})) {
    const field = fieldByQid[qid];
    if (!field) continue;
    const vals = (ans.textAnswers && ans.textAnswers.answers) || [];
    rec[field] = vals.map((v) => v.value).join("; ");
  }
  if (rec.builds) {
    // Map the form's checkbox labels to registry build keys.
    const map = [
      [/front door/i, "portal"],
      [/live build/i, "live"], [/kincade demo \(web\)/i, "demo"], [/ocr tester \(web\)/i, "ocr"],
      [/test builds/i, "test"], [/mobile — android/i, "apk_mobile"], [/kincade demo — android/i, "apk_demo"],
      [/ocr tester — android/i, "apk_ocr"],
    ];
    rec.requested_builds = [];
    for (const token of rec.builds.split(";")) {
      for (const [re, key] of map) if (re.test(token.trim())) { rec.requested_builds.push(key); break; }
    }
  }
  if (rec.email) submissions.push(rec);
}

// --- one execute call: KV intake + policy reconcile ---------------------------
const code = `async () => {
  const ACCT = accountId;
  const NS = "52c884205e5c4ff58b00bd0550e2c62f";
  const COREY = "coreyspangler@gmail.com";
  const subs = ${JSON.stringify(submissions)};
  const kvGet = async (k) => { const r = await cloudflare.request({ method: "GET", path: \`/accounts/\${ACCT}/storage/kv/namespaces/\${NS}/values/\${encodeURIComponent(k)}\` }); return typeof r === "string" ? r : (r && r.result !== undefined ? r.result : null); };
  const kvPut = async (k, v) => cloudflare.request({ method: "PUT", path: \`/accounts/\${ACCT}/storage/kv/namespaces/\${NS}/values/\${encodeURIComponent(k)}\`, body: v, contentType: "text/plain" });
  const list = await cloudflare.request({ method: "GET", path: \`/accounts/\${ACCT}/storage/kv/namespaces/\${NS}/keys\`, query: { prefix: "person:", limit: 1000 } });
  const people = [];
  const byEmail = {};
  for (const k of (list.result || [])) {
    const raw = await kvGet(k.name);
    if (raw) { const p = JSON.parse(raw); people.push(p); byEmail[(p.email || "").toLowerCase()] = p; }
  }
  const now = new Date().toISOString();
  let newPending = 0;
  const auditRaw = await kvGet("audit");
  const auditLog = auditRaw ? JSON.parse(auditRaw) : [];
  for (const s of subs) {
    const email = (s.email || "").trim().toLowerCase();
    if (!email || byEmail[email]) continue;
    const rec = { name: s.name || "", email, agency: s.agency || "", supervisor: "", role: "", why: s.why || "",
      source: "form", form_response_id: s.response_id || "", status: "pending",
      grants: { portal: false, live: false, demo: false, ocr: false, test: false, apk_mobile: false, apk_demo: false, apk_ocr: false },
      requested_builds: s.requested_builds || [], created_at: now, updated_at: now };
    await kvPut("person:" + email, JSON.stringify(rec));
    people.push(rec); byEmail[email] = rec; newPending++;
    auditLog.unshift({ ts: now, actor: "vesper (form sync)", action: "request received", email, detail: "via access request form; builds requested: " + ((s.requested_builds || []).join(", ") || "none specified") });
  }
  if (newPending) await kvPut("audit", JSON.stringify(auditLog.slice(0, 1000)));
  const approved = people.filter((p) => p.status === "approved");
  const GROUPS = {
    portal: [{ app: "1aeb5a03-7e2f-4cc1-b308-d5853fd3c4f9", policy: "2335800d-3bec-423f-b44f-294ffc623a95" }],
    live: [{ app: "d67ce931-dee2-493e-9e0f-a030a73bf6b5", policy: "773e921b-3651-4135-8f75-d1823e1ae88d" }],
    demo: [{ app: "bce74aab-bf0d-4159-99dc-32ea59a1c098", policy: "c90e0fa2-1596-428e-a966-10f2f66271c8" }],
    ocr: [{ app: "ef1d2729-a821-4cbc-9fbd-a44fd8101e10", policy: "3db277ae-2398-4bb7-8bf9-281d231e8499" }],
    test: [{ app: "e2c48400-935a-4bca-9cb5-feb4af9a6472", policy: "95915386-32de-47ab-b050-5071cb245c6a" },
           { app: "8f142e54-db67-4ad7-8aba-c18b2efef547", policy: "dc877969-1c31-4e21-acee-12d7973510d4" }],
  };
  const PREVIEWS = { app: "2ca85f2a-0e7a-4dd5-8804-34daef68e2ca", policy: "9b302bfa-f84e-4b38-ba15-bb7b8ad4bcf4" };
  const putPolicy = async (ref, emails) => {
    const r = await cloudflare.request({ method: "PUT", path: \`/accounts/\${ACCT}/access/apps/\${ref.app}/policies/\${ref.policy}\`,
      body: { name: "SURNIA approved users (dashboard-managed)", decision: "allow", precedence: 1, include: emails.map((e) => ({ email: { email: e } })) } });
    if (!r.success) throw new Error("policy put failed for " + ref.app + ": " + JSON.stringify(r.errors).slice(0, 200));
  };
  for (const [g, refs] of Object.entries(GROUPS)) {
    const emails = [...new Set([COREY, ...approved.filter((p) => p.grants && p.grants[g]).map((p) => (p.email || "").toLowerCase())])];
    for (const ref of refs) await putPolicy(ref, emails);
  }
  const anyGrant = approved.filter((p) => p.grants && ["portal", "live", "demo", "ocr", "test"].some((k) => p.grants[k])).map((p) => (p.email || "").toLowerCase());
  await putPolicy(PREVIEWS, [...new Set([COREY, ...anyGrant])]);
  await kvPut("sync", JSON.stringify({ pending: false, requested_at: null, applied_at: now }));
  return { ok: true, new_pending: newPending, people_total: people.length, approved_total: approved.length };
}`;

const args = JSON.stringify({ account_id: ACCOUNT, code });
const out = run("/opt/hatch/bin/cloudflare", ["execute", "--arguments-json", args]);
const plain = out.replace(/\\"/g, '"');
console.log(out.slice(0, 2000));
if (!/"ok":\s*true/.test(plain)) { console.error("sync FAILED"); process.exit(1); }
console.log("sync OK");
