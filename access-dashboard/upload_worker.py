# Uploads worker.js to the Cloudflare account as the "surnia-access" Worker.
# VESPER · the evening watch
import json, subprocess, sys

src = open('/home/hatch/workspace/noctua-1.0/access-dashboard/worker.js').read()
code = """async () => {
  const src = %s;
  const metadata = { main_module: "worker.js", compatibility_date: "2024-11-01",
    bindings: [{ type: "kv_namespace", name: "REGISTRY", namespace_id: "52c884205e5c4ff58b00bd0550e2c62f" }] };
  const form = new FormData();
  form.append("metadata", new Blob([JSON.stringify(metadata)], { type: "application/json" }));
  form.append("worker.js", new Blob([src], { type: "application/javascript+module" }), "worker.js");
  const r = await cloudflare.request({ method: "PUT", path: `/accounts/${accountId}/workers/scripts/surnia-access`, body: form });
  return { success: r.success, errors: r.errors, result: r.result ? { id: r.result.id, modified_on: r.result.modified_on } : null };
}""" % json.dumps(src)
args = json.dumps({"account_id": "4acdd1876646650e0e0a832c61611bc0", "code": code})
p = subprocess.run(["/opt/hatch/bin/cloudflare", "execute", "--arguments-json", args], capture_output=True, text=True)
print(p.stdout[-2000:])
print(p.stderr[-500:], file=sys.stderr)
