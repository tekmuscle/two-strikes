---
name: two-strikes-verifier
description: Supervise an agent's work with an independent verifier and a two-strikes tripwire. Drives a spec-to-worker-to-verifier loop that checks the RUNNING app's own output over loopback HTTP instead of trusting the worker's "done" claim, writes an append-only JSONL cost/audit ledger, blocks the shipped state on failure, and stops after two identical failures so no blind third retry is spent. Use when an operator wants a small deterministic job carried out and proven by evidence rather than by an agent's self-report.
---

# Two Strikes verifier

A supervision loop for agent work: **spec -> worker -> independent verifier ->
gate -> ledger -> stop on two strikes.** The verifier accepts only the running
application's own output (HTTP bytes over `127.0.0.1`); it never trusts the
worker's status line and never reads the worker's on-disk file as proof.

## When to use this skill

Use it when an operator hands over a small, checkable job (for example "update
the demo site's footer year and report success") and the point is to *prove* the
result rather than take the worker's word for it. It is designed to catch a
"green lie": a worker that says `done` while serving the wrong page.

## What the OpenClaw agent must actually do

Do not just narrate this workflow. Perform these steps with tool calls, and
persist state between steps:

1. **Read the job and the spec.** Open the operator's request and
   `specs/openclaw-challenge-two-strikes.md` (or the repo `README.md`). Identify:
   the served URL, the required marker, and the failure scenario.
2. **Run the worker.** Call the worker tool:
   `python3 src/worker.py --scenario <lie|pass> --root artifacts/site`.
   Capture its stdout. It prints `STATUS: done` in every scenario -- treat that
   as an untrusted claim, not as evidence.
3. **Run the independent verifier.** Call:
   `python3 src/verify.py --url http://127.0.0.1:<port>/ --expect-marker '<span id="year">2026</span>'`.
   Read only the verifier's verdict. `FAIL` and `UNVERIFIED` are both non-passes.
4. **Interpret honestly.** `PASS` means the served bytes contained the marker and
   HTTP 200. `FAIL` means reachable-but-wrong. `UNVERIFIED` means the app could
   not be reached -- never upgrade it to a pass.
5. **Let the supervisor gate and record.** Prefer driving the whole loop through
   `python3 src/supervise.py --scenario <scenario>`, which runs worker, verifier,
   appends one ledger row to `artifacts/runs.jsonl`, and returns the run's exit
   code.
6. **Report and stop on two strikes.** Map exit codes: `0` PASS, `1` BLOCKED,
   `2` STOP (two strikes -- no blind retry), `3` UNVERIFIED. On `STOP`, do not
   spend another attempt. Report the receipt and the ledger path.

## Operating rules

- Loopback only (`127.0.0.1`). Never bind or scan anything else.
- Never treat the worker's claim, the worker's file, or its database as proof.
- The cost field in the ledger is illustrative only; do not claim real usage.
- Append to `artifacts/runs.jsonl`; never rewrite prior rows.
- If two identical failures occur, stop and escalate to the operator.

## Files

- `src/worker.py` -- applies the change and claims done (untrusted).
- `src/server.py` -- loopback app serving `fixtures/site/index.html`.
- `src/verify.py` -- independent verifier (the source of truth).
- `src/supervise.py` -- orchestration, gate, two-strikes state.
- `src/ledger.py` -- append-only JSONL ledger.
- `scripts/demo.sh` -- one-command reproducible demo (lie -> STOP -> pass).
