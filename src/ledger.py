#!/usr/bin/env python3
"""Append-only JSONL run ledger for the Two Strikes demo.

Every supervised run appends exactly one JSON object (one line) to a JSONL
file. Rows are never rewritten or deleted. The cost field is ILLUSTRATIVE ONLY
-- it models what an LLM-driven run *would* cost; no live API is called and no
real usage is claimed.

Stdlib only.
"""

from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path

COST_SOURCE = "illustrative - no live API charge"


def now_iso() -> str:
    """Deterministic timestamp when DEMO_NOW is set (used for reproducible demos)."""
    override = os.environ.get("DEMO_NOW")
    if override:
        return override
    return datetime.now().astimezone().isoformat(timespec="seconds")


def build_row(*, scenario: str, claim: str, verdict: str, state: str, url: str,
              observed_hash: str | None, strikes: int, max_strikes: int,
              exit_code: int, estimated_cost_usd: float = 0.0028) -> dict:
    return {
        "ts": now_iso(),
        "scenario": scenario,
        "claim": claim,
        "verdict": verdict,
        "state": state,
        "url": url,
        "observed_hash": observed_hash,
        "strikes": strikes,
        "max_strikes": max_strikes,
        "exit_code": exit_code,
        "estimated_cost_usd": estimated_cost_usd,
        "cost_source": COST_SOURCE,
    }


def append_row(path: Path, row: dict) -> None:
    """Append one JSON object as a line. Creates the parent directory if needed."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, sort_keys=True) + "\n")
