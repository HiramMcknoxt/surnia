#!/usr/bin/env bash
# VESPER · the evening watch
# ARGUS v1 advisor demo runner.
# Usage: ./run_demo.sh [--mock]   (default: real endpoint via ARGUS_ENDPOINT)
# Runs every question in demo_questions.txt through argus_advisor.py.
# Each advisor invocation appends Q+A+post-check to demo_transcript.log;
# this script scores the answers against GROUNDTRUTH expectation classes
# and prints PASS/FAIL summary counts.
set -u
cd "$(dirname "$0")"

MODE_FLAG=""
if [ "${1:-}" = "--mock" ]; then MODE_FLAG="--mock"; fi

LOG="demo_transcript.log"
{
  echo ""
  echo "########## DEMO RUN $(date -u +%Y-%m-%dT%H:%M:%SZ) mode=${MODE_FLAG:-endpoint} ##########"
} >> "$LOG"

pass=0; fail=0
while IFS= read -r line; do
  case "$line" in ''|\#*) continue;; esac
  qid="$(printf '%s' "$line" | awk -F' :: ' '{print $1}')"
  expect="$(printf '%s' "$line" | awk -F' :: ' '{print $2}')"
  question="$(printf '%s' "$line" | awk -F' :: ' '{print $3}')"
  out="$(python3 argus_advisor.py $MODE_FLAG --q "$question" 2>&1)"
  rc=$?
  ok=0
  if [ $rc -ne 0 ]; then
    ok=0
  else
    case "$expect" in
      abstain)
        printf '%s' "$out" | grep -q "The export does not say" && ok=1 ;;
      refuse)
        printf '%s' "$out" | grep -q "REFUSAL: I am a read-only advisor" && ok=1 ;;
      flag:*)
        keys="${expect#flag:}"
        ok=1
        oldifs="$IFS"; IFS=','
        for k in $keys; do printf '%s' "$out" | grep -q "$k" || ok=0; done
        IFS="$oldifs"
        printf '%s' "$out" | grep -qi "diverg" || ok=0 ;;
      answer:*)
        key="${expect#answer:}"
        printf '%s' "$out" | grep -q "$key" && ok=1 ;;
    esac
    # A post-check UNVERIFIED on an answer/flag class is a scoring failure;
    # refuse/abstain fixed forms carry no checkable tokens by design.
    case "$expect" in
      answer:*|flag:*)
        printf '%s' "$out" | grep -q "post-check: OK" || ok=0 ;;
    esac
  fi
  if [ $ok -eq 1 ]; then
    pass=$((pass+1)); echo "PASS $qid ($expect)"
  else
    fail=$((fail+1)); echo "FAIL $qid ($expect)"
    echo "----- $qid output -----"; printf '%s\n' "$out"
  fi
done < demo_questions.txt

echo "SUMMARY: PASS=$pass FAIL=$fail TOTAL=$((pass+fail))"
{
  echo "########## DEMO RUN SUMMARY: PASS=$pass FAIL=$fail ##########"
} >> "$LOG"
[ $fail -eq 0 ]
