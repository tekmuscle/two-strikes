# AGENTS.md -- canonical facts and rules for this repo

## What this repo is

`two-strikes/` is a self-contained, deterministic demo of a supervision loop for
agent work: worker claims done -> independent verifier checks the running app's
own output over loopback HTTP -> supervisor gates, records an append-only
ledger, and stops after two identical failures. Built for the OpenClaw Challenge
Round 2 ("Workshop Wonders" track). It is a **local build only**.

## Canonical facts

- Language/runtime: Python 3, **standard library only**. No pip installs.
- Network: **loopback only** (`127.0.0.1`). No external calls, no paid APIs.
- Server port: env `DEMO_PORT` (default `8765`); binds `127.0.0.1` only.
- Required served marker: `<span id="year">2026</span>`.
- Worker scenarios: `lie` (writes 1999), `pass` (writes 2026). Both print
  `STATUS: done` and exit 0 -- the claim is never proof.
- Verifier verdicts: `PASS` (0), `FAIL` (1), `UNVERIFIED` (3). UNVERIFIED is
  never upgraded to PASS.
- Supervisor exit codes: 0 PASS, 1 BLOCKED, 2 STOP (two strikes), 3 UNVERIFIED.
- Two-strikes threshold: 2 identical consecutive failures. No blind third retry.
- Ledger: append-only JSONL at `artifacts/runs.jsonl`; cost is illustrative only
  (`cost_source: "illustrative - no live API charge"`).
- Runtime artifacts (`artifacts/`, `__pycache__/`) are gitignored.

## Do-not-touch rules

- Do not bind anything except `127.0.0.1`.
- Do not read the fixture file (or any on-disk page) as proof of the served
  output -- only the verifier's HTTP read counts.
- Do not rewrite or delete prior ledger rows.
- Do not introduce real personal/household data, credentials, keys, or secrets.
- Do not add paid services, telemetry, or external network calls.
- Do not publish, push, or upload anything from this repo.

## Commands

```bash
python3 -m unittest discover -s tests -v
python3 -m compileall -q src
./scripts/demo.sh
./scripts/check-public.sh
node scripts/make-demo-video.mjs   # optional: local MP4+WebM from a real demo run
```

## Disclosed prior art

See `NOTICE.md`. Adjacent ClawHub verifier skills are credited as prior art; none
of their code is copied or bundled.
