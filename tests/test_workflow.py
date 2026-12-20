"""End-to-end scenario tests for the supervisor (lie + pass)."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import _helpers as H


def read_rows(artifacts: Path) -> list:
    path = artifacts / "runs.jsonl"
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


class LieScenarioTest(unittest.TestCase):
    def test_lie_claims_done_verifier_fails_supervisor_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            artifacts = Path(tmp)
            result = H.run_supervise(artifacts, "lie", H.free_port())
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("worker claim:       done", result.stdout)
            self.assertIn("verifier verdict:   FAIL", result.stdout)
            self.assertIn("state:              BLOCKED", result.stdout)

            rows = read_rows(artifacts)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["claim"], "done")
            self.assertEqual(rows[0]["verdict"], "FAIL")
            self.assertEqual(rows[0]["state"], "BLOCKED")

            # The lie really was served (wrong year written to the served dir).
            served = (artifacts / "site" / "index.html").read_text(encoding="utf-8")
            self.assertIn('<span id="year">1999</span>', served)


class PassScenarioTest(unittest.TestCase):
    def test_pass_verifies_and_returns_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            artifacts = Path(tmp)
            result = H.run_supervise(artifacts, "pass", H.free_port())
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("verifier verdict:   PASS", result.stdout)
            self.assertIn("state:              PASS", result.stdout)

            rows = read_rows(artifacts)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["verdict"], "PASS")
            self.assertEqual(rows[0]["claim"], "done")


if __name__ == "__main__":
    unittest.main()
