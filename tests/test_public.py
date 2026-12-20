"""Sanitization tripwire + build hygiene + demo determinism."""

from __future__ import annotations

import subprocess
import sys
import unittest

import _helpers as H


class PublicSanitizationTest(unittest.TestCase):
    def test_check_public_zero_hits(self):
        result = subprocess.run(["bash", str(H.SCRIPTS / "check-public.sh")],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("zero private-pattern hits", result.stdout)


class BuildHygieneTest(unittest.TestCase):
    def test_compileall_clean(self):
        result = subprocess.run([sys.executable, "-m", "compileall", "-q", str(H.SRC)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


class DemoDeterminismTest(unittest.TestCase):
    def test_demo_runs_twice_identically(self):
        first = subprocess.run(["bash", str(H.SCRIPTS / "demo.sh")],
                               capture_output=True, text=True, env=H.demo_env())
        second = subprocess.run(["bash", str(H.SCRIPTS / "demo.sh")],
                                capture_output=True, text=True, env=H.demo_env())
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        self.assertIn("DEMO RESULT: lie caught", first.stdout)
        self.assertEqual(first.stdout, second.stdout, "demo output must be deterministic")


if __name__ == "__main__":
    unittest.main()
