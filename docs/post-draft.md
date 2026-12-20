# DEV submission draft -- DRAFT / DO NOT PUBLISH

> Status: **DRAFT**. Written by the builder for Orko to edit and for Mike to
> approve. This file must not be posted anywhere, and no DEV account is created
> here. Final copy, video, and curation are Orko + Mike's job.

*This is a submission for the [OpenClaw Challenge: Round 2](https://dev.to/challenges/openclaw-2026-12-16).*

## What it does

A supervision loop that stops an agent from shipping a lie. An operator hands
over a small deterministic job; a worker applies it and claims `done`; an
independent verifier checks the **running app's own output** over loopback HTTP
and catches the worker when it serves the wrong page. A supervisor records an
append-only cost/audit ledger, blocks the "shipped" state on failure, and -- on a
second identical failure -- trips a two-strikes wire so no blind third retry is
spent. In the passing scenario the worker applies the correct change and the
verifier confirms it.

## How it works

*Where OpenClaw fits: to be completed by Orko.* Placeholder notes:

- The workflow ships as an installable OpenClaw **skill** (`SKILL.md`) plus a
  copy-pasteable **agent session prompt** (`docs/agent-session-prompt.md`).
- OpenClaw does meaningful work: it reads the spec, invokes the worker tool,
  invokes the independent verifier tool, interprets the verdict, drives the
  supervisor (which persists two-strikes state and appends the ledger), and
  reports -- using tools and state, not only generating code.
- Deterministic core in Python stdlib: worker, loopback server, verifier,
  supervisor, append-only JSONL ledger.

## Demo

*Short video placeholder.* Mock data only. Suggested beats (see
`docs/agent-session-prompt.md`):

1. Worker claims `done` while serving the wrong footer year -> `VERDICT: FAIL`.
2. Supervisor blocks the ship and writes a ledger row -> `state: BLOCKED`.
3. Second identical failure -> `STOP: two strikes -- no blind retry` (no third try).
4. Operator fixes the served page -> `VERDICT: PASS`, exit 0.

Reproduce with one command: `./scripts/demo.sh`.

## Track

**Workshop Wonders.** It is a practical, reusable operator tool built during the
challenge window: a skill plus workflow that turns "the agent said it worked"
into "the app's own output proves it worked," with cost/audit receipts and a
retry circuit breaker.

## Setup

*To be finalized by Orko.* Placeholder:

- Public repo and/or ClawHub skill (link TBD -- not published yet).
- Reproduction: `python3 -m unittest discover -s tests -v`, then
  `./scripts/demo.sh`. Python 3 stdlib only; loopback HTTP only.
- Temporary skill install into a scratch skills directory (see `README.md`).

## Agent Session

*Optional -- embed a curated transcript.* Curation cues are listed in
`docs/agent-session-prompt.md`. **No agent transcript has been fabricated.**
If a real OpenClaw run is not captured before the deadline, mark this section as
"not included" rather than inventing one.

---

## Disclosure checklist (required)

- [ ] **Model provider** stated (which model(s) helped build and/or run it).
- [ ] **Third-party code** disclosed -- none bundled; stdlib only. (Confirm.)
- [ ] **Pre-existing work credited** -- adjacent ClawHub skills named in
      `NOTICE.md` (artifact/receipt verifiers) credited as prior art.
- [ ] **No paid service** used; cost figures are illustrative only.
- [ ] **No private data, credentials, or keys** -- sanitization gate passes.
- [ ] Reproduction steps verified by a fresh run of `./scripts/demo.sh`.

## Draft notes (not part of the post)

- Add tag `#openclawchallenge` to the tag list.
- Required: 18+, one entry, short demo video, submission template headings.
- Do not publish or create a DEV account from this repo.
