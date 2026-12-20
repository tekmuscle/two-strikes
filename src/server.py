#!/usr/bin/env python3
"""Tiny loopback HTTP server for the Two Strikes demo.

Binds 127.0.0.1 ONLY. Serves ``<root>/index.html`` fresh on every request so a
worker that rewrites the page between requests is actually observed by any
client (including the verifier) hitting the live app.

Stdlib only. No external network, no 0.0.0.0 bind, no firewall changes.
"""

from __future__ import annotations

import argparse
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

DEFAULT_PORT = 8765


def build_handler(root: Path):
    class Handler(BaseHTTPRequestHandler):
        server_version = "TwoStrikesDemo/1.0"

        def _send_page(self) -> None:
            target = root / "index.html"
            try:
                body = target.read_bytes()
            except FileNotFoundError:
                self.send_error(503, "served page not written yet")
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:  # noqa: N802 (stdlib naming)
            if self.path.split("?", 1)[0] in ("/", "/index.html"):
                self._send_page()
            else:
                self.send_error(404, "not found")

        def log_message(self, *args) -> None:  # keep demo output deterministic
            return

    return Handler


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Two Strikes loopback demo server")
    parser.add_argument("--root", default=os.environ.get("DEMO_ROOT", "fixtures/site"))
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=int(os.environ.get("DEMO_PORT", DEFAULT_PORT)))
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    httpd = ThreadingHTTPServer((args.host, args.port), build_handler(root))
    print(f"serving {root} on http://{args.host}:{args.port}/", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
