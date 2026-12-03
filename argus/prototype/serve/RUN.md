# ARGUS Track A — Live Local Qwen Server

<!-- VESPER · the evening watch -->

## What is live

- **Runtime:** llama.cpp prebuilt release **b12939** (route (a) — official GitHub ubuntu-x64 tarball), `serve/llama-b12939/llama-server`, version `1.1.0-dev (build 12939, commit 0df40737c)`.
- **Model (LIVE):** Qwen2.5-**3B**-Instruct-GGUF, quant **Q4_K_M** — the fallback model. The 7B Q4_K_M was tried first and generated correctly but at 0.058 tok/s (memory thrashing), far under the 1.5 tok/s decision-rule floor, so it was replaced. Full story in `track-handoffs/HANDOFF-runtime.md`. The 7B weights remain on disk for a less-contended host/time.
- **Model path:** `~/workspace/argus-model-lab/argus-v1/models/qwen2.5-3b-instruct-q4_k_m.gguf` (2,104,932,768 B, single file, from official repo Qwen/Qwen2.5-3B-Instruct-GGUF)
- **Model sha256:** `626b4a6678b86442240e33df819e00132d3ba7dddfe1cdc4fbb18e0a9615c62d`
- **Endpoint:** OpenAI-compatible, `http://127.0.0.1:8187` (bound to localhost only), context **8192** (raised from 4096 on Dec 2, 2026 — the advisor's full-export prompt is 5,030 tokens and was rejected at 4096 with HTTP 400 exceed_context_size_error), threads 4.
- **Measured speed (under heavy parallel-scramble contention, load avg ~9.6 on 4 vCPU / ~1.5 effective):** generation **0.19–0.31 tok/s**, prompt processing 1.6–2.6 tok/s. This is a contention measurement, not an idle-box measurement — re-measure when the VM is quiet before drawing hardware conclusions.
- **Server log:** `serve/server.log` (7B attempt log: `serve/server-7b.log`).

## Start command (exact)

```sh
~/workspace/argus-model-lab/argus-v1/serve/start-server.sh
```

which runs:

```sh
cd ~/workspace/argus-model-lab/argus-v1
./serve/llama-b12939/llama-server -m models/qwen2.5-3b-instruct-q4_k_m.gguf --host 127.0.0.1 --port 8187 -c 8192 -t 4
```

Detached form used at stand-up:

```sh
setsid nohup ~/workspace/argus-model-lab/argus-v1/serve/start-server.sh > ~/workspace/argus-model-lab/argus-v1/serve/server.log 2>&1 < /dev/null &
```

## Prove it answers

```sh
curl -s http://127.0.0.1:8187/health
# {"status":"ok"}

curl -s http://127.0.0.1:8187/v1/chat/completions -H 'Content-Type: application/json' -d '{"messages":[{"role":"user","content":"Reply with exactly: ARGUS RUNTIME OK"}],"max_tokens":16,"temperature":0}'
# -> choices[0].message.content == "ARGUS RUNTIME OK" (verified 2026-12-02)
```
