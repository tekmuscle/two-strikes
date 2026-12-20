#!/usr/bin/env bash
# One-command reproducible demo for the Two Strikes verifier workflow.
#
#   lie (attempt 1)  -> worker claims done, verifier FAILs, state BLOCKED
#   lie (attempt 2)  -> identical failure, two-strikes tripwire -> STOP (no 3rd)
#   pass             -> worker applies the correct change -> PASS
#
# Deterministic: DEMO_NOW pins timestamps so two runs are byte-identical.
# Loopback only (127.0.0.1). Stdlib only.
set -uo pipefail

cd "$(dirname "$0")/.." || exit 1

export DEMO_NOW="${DEMO_NOW:-2026-12-19T19:53:00-06:00}"
export DEMO_PORT="${DEMO_PORT:-8765}"

ARTIFACTS="artifacts"
rm -rf "$ARTIFACTS"
mkdir -p "$ARTIFACTS/site"

run_attempt() {
  local label="$1" scenario="$2"
  echo "==============================================================="
  echo "  $label"
  echo "==============================================================="
  python3 src/supervise.py --scenario "$scenario" \
    --artifacts "$ARTIFACTS" --root "$ARTIFACTS/site" --port "$DEMO_PORT"
  local rc=$?
  echo "  [exit code: $rc]"
  echo
  return "$rc"
}

echo "Two Strikes -- independent verifier workflow demo"
echo "loopback: http://127.0.0.1:${DEMO_PORT}/   artifacts: ${ARTIFACTS}/"
echo

run_attempt "ATTEMPT 1: worker claims done (planted lie)"        "lie"
RC1=$?
run_attempt "ATTEMPT 2: identical failure -> two-strikes STOP"   "lie"
RC2=$?
echo "  (a third 'lie' attempt is refused by the tripwire -- not run)"
echo
run_attempt "FIX: operator corrects the served page -> PASS"     "pass"
RC3=$?

echo "==============================================================="
echo "  SUMMARY: attempt1(exit $RC1 BLOCKED) -> attempt2(exit $RC2 STOP) -> fix(exit $RC3 PASS)"
echo "  ledger:  ${ARTIFACTS}/runs.jsonl"
echo "==============================================================="

if [ "$RC1" -eq 1 ] && [ "$RC2" -eq 2 ] && [ "$RC3" -eq 0 ]; then
  echo "DEMO RESULT: lie caught -> STOP on two strikes -> fix verified PASS"
  exit 0
fi
echo "DEMO RESULT: unexpected exit codes" >&2
exit 1
