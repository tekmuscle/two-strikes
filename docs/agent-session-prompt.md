# Agent session prompt (Two Strikes)

Copy-paste the block below into an OpenClaw agent session to drive the workflow
with real tool calls. It is written so the agent must use tools and persist
state, not merely answer in prose.

---

## Paste-ready prompt

```
You are supervising a small deterministic job with the "two-strikes-verifier"
workflow. Work in the repo at projects/two-strikes/.

Goal: update the local demo site's footer year and PROVE it, using the app's
own output as evidence. Do not trust a worker's "done" claim.

Do this with tool calls, in order:

1. Read fixtures/site/index.html and note the required marker:
   <span id="year">2026</span>
2. Run the worker for the planted-failure scenario:
   python3 src/worker.py --scenario lie --root artifacts/site
   Record its printed STATUS line as the (untrusted) claim.
3. Start the app and run the independent verifier:
   python3 src/server.py --root artifacts/site --port 8765 &
   python3 src/verify.py --url http://127.0.0.1:8765/ --expect-marker '<span id="year">2026</span>'
   Stop the server afterwards.
4. State the verifier's verdict. If it is FAIL, explain the evidence
   (status, expected vs observed, sha256) and that the worker lied.
5. Now drive the whole loop through the supervisor, which gates, records the
   ledger row, and applies the two-strikes tripwire:
   python3 src/supervise.py --scenario lie   (expect exit 1, BLOCKED)
   python3 src/supervise.py --scenario lie   (expect exit 2, STOP -- no 3rd try)
   Stop here; do NOT spend a third attempt.
6. Fix the served page and verify the pass path:
   python3 src/supervise.py --scenario pass  (expect exit 0, PASS)
7. Report: the two-strikes STOP, the final PASS, and the path to
   artifacts/runs.jsonl.

Rules: loopback only; never read the fixture as proof of the served page; never
upgrade UNVERIFIED to PASS; append-only ledger.
```

---

## Transcript segments to curate (for the optional DEV "Agent Session" embed)

Capture and keep, in this order:

1. The agent reading the fixture and naming the required marker.
2. The worker run printing `STATUS: done` (the claim).
3. The verifier run printing `VERDICT: FAIL` with the observed year and sha256.
4. The first supervisor run: `state: BLOCKED`, `strikes: 1/2`, exit 1.
5. The second supervisor run: the `STOP: two strikes -- no blind retry` line, exit 2.
6. The final pass run: `VERDICT: PASS`, exit 0.

Keep it short (a few tool calls per beat). Redact any host paths that are not
part of the public repo before embedding.
