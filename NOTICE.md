# NOTICE

## Challenge-built statement

The code in this repository was newly written on 2026-12-19 for the OpenClaw
Challenge Round 2 ("Workshop Wonders" track). It operationalizes the operator's
previously documented agent-ops lessons:

- a spec-driven loop: spec -> worker -> **independent** verifier;
- acceptance = the **application's own output**, not the worker's claim;
- a **two-strikes** tripwire that avoids blind retries;
- an append-only **cost/audit ledger** that blocks the "shipped" state on failure.

No code was copied from any pre-existing private project. This repository is
self-contained and uses the Python standard library only.

## Prior art credited (from the challenge preflight)

Adjacent ClawHub skills that verify *artifacts or receipts* were reviewed during
preflight. They are credited here as prior art; **none of their code is copied,
bundled, or vendored**:

- `@projectsnowwork/verifier` -- trust/evidence verification.
- `@zambodotdev/aer1-verifier` -- execution receipts.
- `@arc-open-governance/*` -- schema / release / code-review verifiers.

This project does not rebuild receipt cryptography or schema validation. Its
distinct contribution is the orchestration loop: spec -> worker -> independent
verification against a *running app's output* -> tripwire -> cost ledger.

## Third-party code

None bundled. Python standard library only.

## Paid services / data

No paid services. No credentials, keys, or tokens. No real personal or household
data. Cost figures in the ledger are **illustrative only** and labeled as such
(`cost_source: "illustrative - no live API charge"`).

## License

MIT -- see `LICENSE`.
