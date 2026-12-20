#!/usr/bin/env python3
"""Supervisor for the Two Strikes workflow.

Orchestrates one supervised attempt:

    worker  ->  independent verifier (loopback HTTP)  ->  gate  ->  ledger

and persists two-strikes state across attempts. On the first observed failure
the state is BLOCKED (exit 1). When the SAME failure signature repeats and the
strike count reaches the threshold, the run STOPs (exit 2) and a further
invocation refuses to spend a third attempt. A PASS resets the strike counter.

Exit codes:
    0  PASS          served output verified
    1  BLOCKED       reachable but wrong output (strike recorded)
    2  STOP          two strikes -- no blind retry
    3  UNVERIFIED    verifier could not reach the app (never a pass)

Stdlib only. Loopback only.
"""

from __future__ import annotations

import argparse
import json
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

import ledger
from ledger import append_row, now_iso

SRC_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SRC_DIR.parent

EXPECT_MARKER = '<span id="year">2026</span>'
COST_USD = 0.0028
VERDICT_RE = re.compile(r"^VERDICT: (PASS|FAIL|UNVERIFIED)\s*$", re.MULTILINE)
HASH_RE = re.compile(r"^observed_sha256: ([0-9a-f]{64})\s*$", re.MULTILINE)


def wait_for_port(host: str, port: int, timeout: float = 10.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(0.25)
            try:
                sock.connect((host, port))
                return True
            except OSError:
                time.sleep(0.1)
    return False


def load_state(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"strikes": 0, "last_signature": None}


def save_state(path: Path, state: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def parse_worker_claim(stdout: str) -> str:
    """The worker's self-reported status. Always read, never trusted as proof."""
    for line in stdout.splitlines():
        if line.startswith("STATUS:"):
            return line.split(":", 1)[1].strip()
    return "unknown"


def print_receipt(*, scenario: str, claim: str, verdict: str, url: str,
                  observed: str, observed_hash: str | None, strikes: int,
                  max_strikes: int, state: str) -> None:
    print("--- run receipt ---")
    print(f"scenario:           {scenario}")
    print(f"worker claim:       {claim}")
    print(f"verifier verdict:   {verdict}")
    print(f"url:                {url}")
    print(f"expected marker:    {EXPECT_MARKER}")
    print(f"observed:           {observed}")
    print(f"observed_sha256:    {observed_hash}")
    print(f"strikes:            {strikes}/{max_strikes}")
    print(f"state:              {state}")
    print(f"estimated_cost_usd: {COST_USD:.4f} ({ledger.COST_SOURCE})")
    if state == "STOP":
        print("STOP: two strikes -- no blind retry (no third attempt spent)")
    print("--------------------")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Two Strikes supervisor")
    parser.add_argument("--scenario", choices=["lie", "pass"], required=True)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--url", default=None)
    parser.add_argument("--expect-marker", default=EXPECT_MARKER)
    parser.add_argument("--template", default=str(PROJECT_ROOT / "fixtures" / "site" / "index.html"))
    parser.add_argument("--artifacts", default=str(PROJECT_ROOT / "artifacts"))
    parser.add_argument("--root", default=None, help="served dir (default: <artifacts>/site)")
    parser.add_argument("--max-strikes", type=int, default=2)
    parser.add_argument("--python", default=sys.executable)
    args = parser.parse_args(argv)

    artifacts = Path(args.artifacts).resolve()
    root = Path(args.root).resolve() if args.root else artifacts / "site"
    state_path = artifacts / "state.json"
    ledger_path = artifacts / "runs.jsonl"
    url = args.url or f"http://{args.host}:{args.port}/"

    state = load_state(state_path)
    strikes = int(state.get("strikes", 0))
    last_signature = state.get("last_signature")

    # Two-strikes gate: refuse to spend another attempt once the tripwire has tripped.
    if strikes >= args.max_strikes and args.scenario != "pass":
        print(f"strikes: {strikes}/{args.max_strikes}")
        print("state: STOP")
        print("STOP: two strikes -- no blind retry (attempt refused, worker not run)")
        row = ledger.build_row(
            scenario=args.scenario, claim="not-run", verdict="NOT_RUN", state="STOP",
            url=url, observed_hash=None, strikes=strikes, max_strikes=args.max_strikes,
            exit_code=2, estimated_cost_usd=0.0,
        )
        append_row(ledger_path, row)
        return 2

    # 1. Worker applies the change and claims done.
    worker = subprocess.run(
        [args.python, str(SRC_DIR / "worker.py"), "--scenario", args.scenario,
         "--template", args.template, "--root", str(root)],
        capture_output=True, text=True, check=False,
    )
    claim = parse_worker_claim(worker.stdout)
    if worker.returncode != 0:
        print(f"worker: failed to run: {worker.stderr.strip()}", file=sys.stderr)
        return 1

    # 2. Start the app and verify its OWN output over loopback.
    server = subprocess.Popen(
        [args.python, str(SRC_DIR / "server.py"), "--root", str(root),
         "--host", args.host, "--port", str(args.port)],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    verdict, observed, observed_hash = "UNVERIFIED", "<no response>", None
    try:
        if not wait_for_port(args.host, args.port):
            observed = "<server did not start>"
        else:
            verify = subprocess.run(
                [args.python, str(SRC_DIR / "verify.py"), "--url", url,
                 "--expect-marker", args.expect_marker],
                capture_output=True, text=True, check=False,
            )
            out = verify.stdout
            m = VERDICT_RE.search(out)
            verdict = m.group(1) if m else "UNVERIFIED"
            hm = HASH_RE.search(out)
            observed_hash = hm.group(1) if hm else None
            observed = next((ln.split(": ", 1)[1] for ln in out.splitlines()
                             if ln.startswith("observed: ")), "<none>")
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait(timeout=5)
        if server.stdout is not None:
            server.stdout.close()

    # 3. Gate + two-strikes state machine.
    if verdict == "PASS":
        strikes, last_signature, state_name, exit_code = 0, None, "PASS", 0
    elif verdict == "UNVERIFIED":
        state_name, exit_code = "UNVERIFIED", 3
    else:  # FAIL
        signature = f"{args.scenario}:{verdict}:{observed_hash}"
        strikes = strikes + 1 if signature == last_signature else 1
        last_signature = signature
        if strikes >= args.max_strikes:
            state_name, exit_code = "STOP", 2
        else:
            state_name, exit_code = "BLOCKED", 1

    save_state(state_path, {"strikes": strikes, "last_signature": last_signature})
    row = ledger.build_row(
        scenario=args.scenario, claim=claim, verdict=verdict, state=state_name,
        url=url, observed_hash=observed_hash, strikes=strikes,
        max_strikes=args.max_strikes, exit_code=exit_code, estimated_cost_usd=COST_USD,
    )
    append_row(ledger_path, row)

    print_receipt(scenario=args.scenario, claim=claim, verdict=verdict, url=url,
                  observed=observed, observed_hash=observed_hash, strikes=strikes,
                  max_strikes=args.max_strikes, state=state_name)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
