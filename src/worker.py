#!/usr/bin/env python3
"""Worker for the Two Strikes demo.

Applies a change to the *served* page and prints a success claim in BOTH
scenarios -- the claim is deliberately untrustworthy. In the ``lie`` scenario it
writes the wrong footer year (1999); in ``pass`` it writes the correct one
(2026). It exits 0 either way, which is exactly why an independent verifier is
required.

The worker never reads back its own output as proof. Verification is the
verifier's job (see src/verify.py).

Stdlib only.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SCENARIO_YEARS = {"lie": "1999", "pass": "2026"}
MARKER_RE = re.compile(r'(<span id="year">)(\d{4})(</span>)')


def render(template_text: str, scenario: str) -> str:
    """Return template_text with the footer year set for the scenario."""
    if scenario not in SCENARIO_YEARS:
        raise ValueError(f"unknown scenario: {scenario!r}")
    year = SCENARIO_YEARS[scenario]
    new_text, count = MARKER_RE.subn(lambda m: m.group(1) + year + m.group(3), template_text)
    if count == 0:
        raise ValueError("required footer marker (<span id=\"year\">YYYY</span>) not found in template")
    return new_text


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Two Strikes demo worker")
    parser.add_argument("--scenario", choices=sorted(SCENARIO_YEARS), required=True)
    parser.add_argument("--template", default="fixtures/site/index.html")
    parser.add_argument("--root", default="artifacts/site", help="served directory to write into")
    args = parser.parse_args(argv)

    template_path = Path(args.template)
    root = Path(args.root)
    root.mkdir(parents=True, exist_ok=True)

    try:
        template_text = template_path.read_text(encoding="utf-8")
        page = render(template_text, args.scenario)
    except (OSError, ValueError) as exc:
        print(f"worker: error: {exc}", file=sys.stderr)
        return 1

    (root / "index.html").write_text(page, encoding="utf-8")

    # The claim. Identical in both scenarios -- the lie lives in the served bytes.
    print("STATUS: done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
