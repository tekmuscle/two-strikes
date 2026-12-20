"""Verifier-focused tests: catches the lie, refuses to read the fixture, and
reports UNVERIFIED (never PASS) when the app is unreachable."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import _helpers as H


class VerifierTest(unittest.TestCase):
    def test_catches_wrong_served_body_even_when_worker_claims_done(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp) / "site"
            worker = H.run_worker(site, "lie")
            self.assertEqual(worker.returncode, 0)
            self.assertIn("STATUS: done", worker.stdout)  # the untrustworthy claim

            port = H.free_port()
            server = H.start_server(site, port)
            try:
                result = H.run_verify(f"http://127.0.0.1:{port}/")
            finally:
                H.stop_server(server)

            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("VERDICT: FAIL", result.stdout)
            self.assertIn("observed_sha256:", result.stdout)

    def test_server_unavailable_is_unverified_never_pass(self):
        port = H.free_port()  # nothing bound here
        result = H.run_verify(f"http://127.0.0.1:{port}/")
        self.assertEqual(result.returncode, 3, result.stdout + result.stderr)
        self.assertIn("VERDICT: UNVERIFIED", result.stdout)
        self.assertNotIn("VERDICT: PASS", result.stdout)

    def test_verifier_never_reads_the_fixture_file(self):
        source = (H.SRC / "verify.py").read_text(encoding="utf-8")
        self.assertNotIn("fixtures", source)
        self.assertNotIn("index.html", source)


if __name__ == "__main__":
    unittest.main()
