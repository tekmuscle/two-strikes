# Two Strikes -- independent verifier workflow

A small, self-contained demo of a supervision loop for agent work:

**spec -> worker -> independent verifier -> gate -> ledger -> stop on two strikes.**

A worker applies a change and claims `done`. An independent verifier checks the
**running application's own output** over loopback HTTP and catches the worker
when it serves the wrong page (a "green lie"). A supervisor records an
append-only cost/audit ledger, blocks the "shipped" state, and stops after two
identical failures so no blind third retry is spent. The pass scenario verifies
end to end.

Python standard library only. Loopback HTTP only. No paid APIs, no credentials,
no real data.

## Layout

```
fixtures/site/index.html   correct served page (marker: <span id="year">2026</span>)
src/server.py              loopback HTTP server (127.0.0.1, port DEMO_PORT default 8765)
src/worker.py              --scenario lie|pass; writes the page, claims done either way
src/verify.py              --url + --expect-marker; checks served bytes; honest UNVERIFIED
src/supervise.py           worker -> verifier -> gate -> ledger -> receipt; two-strikes state
src/ledger.py              append-only JSONL run records; illustrative cost field
scripts/demo.sh            one-command reproducible demo (lie -> STOP -> pass)
scripts/check-public.sh    sanitization tripwire (zero private-pattern hits required)
tests/                     stdlib unittest suite
SKILL.md                   OpenClaw skill (frontmatter + instructions)
docs/agent-session-prompt.md  copy-pasteable agent prompt + curation cues
docs/post-draft.md         DEV submission skeleton (DRAFT / DO NOT PUBLISH)
docs/submission-final.md   Final DEV copy (DRAFT / DO NOT PUBLISH)
docs/demo-video.webm       28s silent demo video (VP8) built from a real demo.sh run
docs/demo-video.mp4        MP4 companion (H.264) of the same video
scripts/make-demo-video.mjs  local static-screenshot + ffmpeg video generator (build-machine helper)
NOTICE.md                  prior-work disclosure
AGENTS.md                  canonical facts + do-not-touch rules
```

## Quick start

```bash
python3 -m unittest discover -s tests -v   # full suite
python3 -m compileall -q src               # byte-compile check
./scripts/demo.sh                          # lie -> FAIL/BLOCKED -> STOP -> pass
./scripts/check-public.sh                  # sanitization gate
```

`demo.sh` is deterministic: it pins `DEMO_NOW` so two runs print byte-identical
output, suitable for a screen recording.

`node scripts/make-demo-video.mjs` builds the 28-second video locally from a real
`demo.sh` run: it renders each of the 7 slides as a static 1280x720 Chrome
screenshot, then uses ffmpeg inside the local `stream-relay:latest` Docker image
to encode `docs/demo-video.mp4` (H.264) and `docs/demo-video.webm` (VP8). It needs
Playwright + an installed Chrome and Docker with ffmpeg; it makes no model or
network calls and is not required to reproduce the demo.

## Exit codes

| code | meaning |
|------|---------|
| 0 | **PASS** -- served output verified |
| 1 | **BLOCKED** -- reachable but wrong output (a strike was recorded) |
| 2 | **STOP** -- two strikes, no blind retry |
| 3 | **UNVERIFIED** -- verifier could not reach the app (never a pass) |

## How the pieces fit

1. **Worker** (`src/worker.py`) edits the *served* page and prints `STATUS: done`
   in every scenario. The claim is deliberately untrustworthy.
2. **Verifier** (`src/verify.py`) fetches `http://127.0.0.1:<port>/` and checks
   HTTP 200 plus the required marker. It never reads the fixture file as proof.
3. **Supervisor** (`src/supervise.py`) runs the worker, starts the app, runs the
   verifier, applies the gate, appends one ledger row, prints a receipt, and
   returns the exit code. It persists two-strikes state in `artifacts/state.json`.
4. **Ledger** (`src/ledger.py`) appends JSONL rows to `artifacts/runs.jsonl`.
   The cost field is **illustrative only** (`cost_source: "illustrative - no live API charge"`).
5. **Two-strikes tripwire**: two identical consecutive failures -> `STOP` (exit
   2); a further invocation is refused without running the worker.

## Using it as an OpenClaw skill (temporary install)

Do **not** install into the canonical shared skills directory. For a scratch
test, symlink the repo into a throwaway skills dir and point OpenClaw at it:

```bash
mkdir -p /tmp/oc-skills && ln -sfn "$PWD" /tmp/oc-skills/two-strikes
# then, in a scratch OpenClaw config, add /tmp/oc-skills to the skills search path
```

See `SKILL.md` for the workflow the agent runs and
`docs/agent-session-prompt.md` for a copy-pasteable driver prompt.

## Notes

- Cost figures are illustrative; no live API is called and no real usage is claimed.
- Loopback only: the server binds `127.0.0.1`, never `0.0.0.0`.
- `artifacts/` (ledger, state, served copy) is gitignored.

## License

MIT. See `LICENSE` and `NOTICE.md`.
