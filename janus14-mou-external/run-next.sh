#!/bin/bash
# VESPER · the evening watch
# Runner for janus14-mou-external: runs the full cold test battery and logs it.
set -u
cd "$(dirname "$0")"
LOG="run-next-$(date +%Y%m%d-%H%M%S).log"
{
  echo "=== janus14-mou-external battery $(date -Is) ==="
  python3 -m py_compile src-base/janus.py src-base/mou.py && echo "COMPILE OK" || { echo "FAILURE: compile"; exit 1; }
  python3 tests/run_mou_cases.py
python3 tests/run_mou_fence_unit.py; RC1=$?
  (cd src-base && python3 tests/run_tests.py > /tmp/j14-regression.log 2>&1); RC2=$?
  tail -3 /tmp/j14-regression.log
  (cd src-base && python3 tests/run_multiagency_cases.py > /tmp/j14-multi.log 2>&1); RC3=$?
  tail -3 /tmp/j14-multi.log
  echo "mou=$RC1 regression=$RC2 multiagency=$RC3"
  if [ $RC1 -eq 0 ] && [ $RC2 -eq 0 ] && [ $RC3 -eq 0 ]; then echo "SUCCESS"; else echo "FAILURE"; exit 1; fi
} 2>&1 | tee "$LOG"
