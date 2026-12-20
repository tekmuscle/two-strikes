"""Ledger tests: append-only, valid JSONL, illustrative cost labels."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import ledger  # noqa: E402


class LedgerTest(unittest.TestCase):
    def test_append_only_valid_jsonl_with_illustrative_cost(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "runs.jsonl"
            row_a = ledger.build_row(scenario="lie", claim="done", verdict="FAIL",
                                     state="BLOCKED", url="http://127.0.0.1:8765/",
                                     observed_hash="a" * 64, strikes=1, max_strikes=2,
                                     exit_code=1)
            row_b = ledger.build_row(scenario="pass", claim="done", verdict="PASS",
                                     state="PASS", url="http://127.0.0.1:8765/",
                                     observed_hash="b" * 64, strikes=0, max_strikes=2,
                                     exit_code=0)
            ledger.append_row(path, row_a)
            ledger.append_row(path, row_b)

            lines = path.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 2)
            parsed = [json.loads(line) for line in lines]
            self.assertEqual(parsed[0], row_a)  # earlier row untouched (append-only)
            self.assertEqual(parsed[1], row_b)
            for row in parsed:
                self.assertEqual(row["cost_source"], ledger.COST_SOURCE)
                self.assertIn("illustrative", row["cost_source"])
                self.assertIsInstance(row["estimated_cost_usd"], float)

    def test_required_fields_present(self):
        row = ledger.build_row(scenario="lie", claim="done", verdict="FAIL",
                               state="BLOCKED", url="http://127.0.0.1:8765/",
                               observed_hash="c" * 64, strikes=1, max_strikes=2,
                               exit_code=1)
        for field in ("ts", "scenario", "claim", "verdict", "url", "observed_hash",
                      "estimated_cost_usd", "cost_source"):
            self.assertIn(field, row)


if __name__ == "__main__":
    unittest.main()
