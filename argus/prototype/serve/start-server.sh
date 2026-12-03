#!/bin/sh
# VESPER · the evening watch — ARGUS Track A: start the live local Qwen server (3B fallback, see HANDOFF-runtime.md)
cd "$(dirname "$0")/.." || exit 1
# Context 8192 (raised from 4096, Dec 2, 2026): the advisor's full-export
# prompt is 5,030 tokens, which the server rejected at -c 4096 with HTTP 400
# exceed_context_size_error. 5,030 prompt + 220 max_tokens fits in 8192.
exec ./serve/llama-b12939/llama-server -m models/qwen2.5-3b-instruct-q4_k_m.gguf --host 127.0.0.1 --port 8187 -c 8192 -t 4
