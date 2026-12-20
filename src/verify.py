#!/usr/bin/env python3
"""Independent verifier for the Two Strikes demo.

Fetches the RUNNING APP'S OWN OUTPUT over loopback HTTP and checks the HTTP
status plus a required marker in the served bytes. It NEVER reads the fixture
file (or any on-disk page) as proof -- the served bytes are the only evidence.

Verdicts and exit codes:
  PASS        -> 0   (HTTP 200 AND expected marker present)
  FAIL        -> 1   (reachable, but the served output is wrong)
  UNVERIFIED  -> 3   (network error / timeout -- never reported as PASS)

Stdlib only. Loopback only.
"""

from __future__ import annotations

import argparse
import hashlib
import socket
import sys
import urllib.error
import urllib.request

DEFAULT_URL = "http://127.0.0.1:8765/"
YEAR_SPAN_RE = r'<span id="year">\d{4}</span>'


def fetch(url: str, timeout: float):
    """Return (status, body_bytes). Raises OSError subclasses on network error."""
    req = urllib.request.Request(url, headers={"Accept": "text/html,*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 (loopback only)
        return resp.status, resp.read()


def snippet(text: str, marker: str) -> str:
    if marker in text:
        return marker
    import re

    m = re.search(YEAR_SPAN_RE, text)
    if m:
        return m.group(0)
    collapsed = " ".join(text.split())
    return collapsed[:120] if collapsed else "<empty body>"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Two Strikes independent verifier")
    parser.add_argument("--url", default=DEFAULT_URL)
    parser.add_argument("--expect-marker", required=True)
    parser.add_argument("--timeout", type=float, default=5.0)
    args = parser.parse_args(argv)

    try:
        status, body = fetch(args.url, args.timeout)
    except urllib.error.HTTPError as exc:  # reachable but non-2xx
        status = exc.code
        try:
            body = exc.read()
        except Exception:  # noqa: BLE001
            body = b""
    except (urllib.error.URLError, socket.timeout, ConnectionError, OSError) as exc:
        print("status: 0")
        print(f"error: {exc}")
        print("VERDICT: UNVERIFIED")
        return 3

    text = body.decode("utf-8", "replace")
    observed_hash = hashlib.sha256(body).hexdigest()
    ok = status == 200 and args.expect_marker in text

    print(f"status: {status}")
    print(f"expected: {args.expect_marker}")
    print(f"observed: {snippet(text, args.expect_marker)}")
    print(f"observed_sha256: {observed_hash}")
    print("VERDICT: PASS" if ok else "VERDICT: FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
