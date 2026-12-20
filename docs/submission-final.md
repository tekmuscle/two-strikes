<!-- DRAFT — DO NOT PUBLISH. Mike approves publishing separately. -->
<!-- Replace [PUBLIC_REPO_URL] and attach docs/demo-video.webm before submission. -->
---
title: "My agent said 'done.' The site was broken. Here's the loop that caught it."
published: false
tags: openclawchallenge, devchallenge, openclaw, python, automation
---

*This is a submission for the [OpenClaw Challenge: Round 2](https://dev.to/challenges/openclaw-2026-12-16).*

## What it does

I got tired of green checkmarks lying to me.

**Two Strikes** is a small supervision loop for agent work. An operator hands over a deterministic job ("update the demo site's footer year"). A worker applies a change and prints `STATUS: done`. In the planted-failure scenario, that claim is a lie: the served page says `1999` where it should say `2026`.

An independent verifier then fetches the **running application's own output** over loopback HTTP. It does not read the worker's file, its database, or its status line. It reports `FAIL` with the expected value, the observed value, and a SHA-256 of the served body. A supervisor blocks the "shipped" state, appends a row to an audit/cost ledger, and on a second identical failure trips a two-strikes wire so no blind third retry is spent. The operator fixes the page; the same verifier returns `PASS`.

The point is not the footer year. The point is that "the agent said it worked" and "the app proves it worked" are different claims, and only one of them should ship.

## How it works

The workflow is shipped as an installable OpenClaw **skill** (`SKILL.md`) plus a copy-pasteable [agent session prompt](docs/agent-session-prompt.md). That matters for the challenge: OpenClaw is not just writing code here. In a real session it:

1. reads the skill and the job spec;
2. invokes the worker tool and records its claim as *untrusted*;
3. invokes the independent verifier tool against `http://127.0.0.1:8765/`;
4. interprets the verdict honestly (`PASS`, `FAIL`, or `UNVERIFIED` — an unreachable app is never a pass);
5. drives the supervisor, which persists two-strikes state and appends a JSONL ledger row;
6. reports the receipt and stops on the second identical failure.

The deterministic core is Python standard library only: `src/worker.py`, `src/server.py` (loopback-bound), `src/verify.py`, `src/supervise.py`, and `src/ledger.py`. Exit codes are explicit: `0` PASS, `1` BLOCKED, `2` STOP, `3` UNVERIFIED. The cost figure in each ledger row is labeled **illustrative — no live API charge**; it is not a measured bill.

This is a governance primitive, not a product demo: small enough to install in a few minutes, but it encodes the pattern I've ended up using for real agent operations — independent acceptance, evidence over self-report, an append-only receipt, and a circuit breaker for repeated failure.

## Demo

A 28-second silent video (`docs/demo-video.webm`, with an MP4 companion at
`docs/demo-video.mp4`) shows a real local run of `./scripts/demo.sh`, using mock
data in a sandbox. It shows:

1. worker prints `STATUS: done` while serving the wrong page;
2. verifier returns `FAIL` with `expected 2026` / `observed 1999` and the served-body hash;
3. supervisor: `state: BLOCKED`, `strikes: 1/2`, exit 1;
4. a second identical failure: `STOP: two strikes -- no blind retry`, no third attempt, exit 2;
5. the fix: `verifier verdict: PASS`, exit 0.

The same run is reproducible in one command:

```bash
./scripts/demo.sh
```

It is deterministic: two consecutive runs produce byte-identical output.

## Track

**Workshop Wonders.** This is a practical, reusable operator tool for software development and operations: it turns an agent's self-report into verifiable evidence, adds a cost/audit receipt, and prevents retry churn. It was built during the challenge window (Dec 19, 2026) specifically for Round 2. It is the kind of thing that makes an agent workflow safe enough to show your boss.

## Setup

Public repository: `[PUBLIC_REPO_URL]` (added at submission time). A shareable ClawHub skill is optional; the repo is self-contained.

Requirements: Python 3 standard library only. No keys, no accounts, no external network — the app binds `127.0.0.1`.

```bash
git clone [PUBLIC_REPO_URL]
cd two-strikes
python3 -m unittest discover -s tests -v   # 12 tests
./scripts/demo.sh                          # whole story in one command
./scripts/check-public.sh                  # private-data sanitization gate
```

To use the skill with your own OpenClaw agent, symlink the repo into a scratch skills directory (see `README.md`) and run the paste-ready prompt in `docs/agent-session-prompt.md`. **Do not** install it into a shared production skills directory just to try it.

## Agent Session

A real OpenClaw agent invoked the skill with tool calls: it read `SKILL.md`, ran `./scripts/demo.sh`, read the append-only ledger, and reported the observed evidence. The short curated transcript is in `docs/agent-session-transcript.md`; `[AGENT_SESSION_EMBED — upload/curate at https://dev.to/agent_sessions/new before publishing]`. The session used a free local `ollama/qwen-worker:7b` model, so no hosted model was needed for the demo run. No transcript was fabricated.

## Disclosure

- **AI / models:** OpenClaw was used to build and to run this workflow, as the challenge permits. The repository was built with assistance from an OpenRouter DeepSeek V4.1 Flash session and orchestrated/verified on DeepInfra Hy4. The demo Agent Session ran on a local Ollama `qwen-worker:7b`. No hosted model is required to reproduce any part of the demo; the deterministic core is stdlib Python.
- **Third-party code:** none bundled. Python standard library only. Playwright and an installed Chrome were used on the build machine to render the demo slides as static screenshots, and ffmpeg (libx264/libvpx) inside a local Docker image encoded the MP4/WebM; none of these are part of the project runtime.
- **Pre-existing work:** the operating pattern (spec → independent verifier, acceptance = the app's own output, two-strikes tripwire, cost ledger) comes from the operator's own previously documented agent-ops practice. Adjacent ClawHub skills that verify artifacts or receipts — `@projectsnowwork/verifier`, `@zambodotdev/aer1-verifier`, and `@arc-open-governance/*` — are credited as prior art in `NOTICE.md`. No code was copied, vendored, or bundled from them or from any private project. All code here was newly written for this challenge.
- **Paid services:** none required. Ledger cost figures are illustrative and explicitly labeled as such.
- **Private data:** none. `scripts/check-public.sh` scans every tracked file for private patterns and passes with zero hits. No credentials, keys, tokens, or personal data are in the repo.
- **Verification:** 12/12 tests pass; `compileall` clean; demo output byte-identical across two runs; sanitizer zero hits.

Tag: `#openclawchallenge`.
