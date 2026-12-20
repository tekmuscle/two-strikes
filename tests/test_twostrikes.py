"""Two-strikes tripwire: two identical failures STOP with exactly two worker
runs, and a third attempt is refused (no blind retry)."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import _helpers as H


def read_rows(artifacts: Path) -> list:
    import json

    path = artifacts / "runs.jsonl"
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


class TwoStrikesTest(unittest.TestCase):
    def test_two_identical_failures_stop_without_third_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            artifacts = Path(tmp)
            port = H.free_port()

            first = H.run_supervise(artifacts, "lie", port)
            self.assertEqual(first.returncode, 1, first.stdout + first.stderr)
            self.assertEqual(len(read_rows(artifacts)), 1)

            second = H.run_supervise(artifacts, "lie", port)
            self.assertEqual(second.returncode, 2, second.stdout + second.stderr)
            self.assertIn("STOP", second.stdout)
            self.assertIn("no blind retry", second.stdout)

            # A third 'lie' attempt must be refused: the worker is NOT run again.
            third = H.run_supervise(artifacts, "lie", port)
            self.assertEqual(third.returncode, 2, third.stdout + third.stderr)
            self.assertIn("worker not run", third.stdout)

            rows = read_rows(artifacts)
            worker_runs = [r for r in rows if r["claim"] == "done"]
            self.assertEqual(len(worker_runs), 2, "exactly two worker runs, no third")
            self.assertEqual([r["verdict"] for r in worker_runs], ["FAIL", "FAIL"])
            # The refusal is recorded but spent no worker attempt.
            self.assertEqual(rows[-1]["claim"], "not-run")
            self.assertEqual(rows[-1]["verdict"], "NOT_RUN")

    def test_pass_resets_strike_counter(self):
        with tempfile.TemporaryDirectory() as tmp:
            artifacts = Path(tmp)
            port = H.free_port()

            self.assertEqual(H.run_supervise(artifacts, "lie", port).returncode, 1)
            fixed = H.run_supervise(artifacts, "pass", port)
            self.assertEqual(fixed.returncode, 0, fixed.stdout + fixed.stderr)
            self.assertIn("strikes:            0/2", fixed.stdout)


if __name__ == "__main__":
    unittest.main()
