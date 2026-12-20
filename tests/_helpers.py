"""Shared helpers for the Two Strikes test suite (stdlib only)."""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
SRC = PROJECT / "src"
SCRIPTS = PROJECT / "scripts"

FIXED_NOW = "2026-12-19T19:53:00-06:00"
EXPECT_MARKER = '<span id="year">2026</span>'


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def demo_env() -> dict:
    env = dict(os.environ)
    env["DEMO_NOW"] = FIXED_NOW
    return env


def run_supervise(artifacts: Path, scenario: str, port: int,
                  extra: list | None = None) -> subprocess.CompletedProcess:
    cmd = [sys.executable, str(SRC / "supervise.py"), "--scenario", scenario,
           "--artifacts", str(artifacts), "--port", str(port)]
    if extra:
        cmd += extra
    return subprocess.run(cmd, capture_output=True, text=True, env=demo_env())


def run_worker(root: Path, scenario: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SRC / "worker.py"), "--scenario", scenario,
         "--template", str(PROJECT / "fixtures" / "site" / "index.html"),
         "--root", str(root)],
        capture_output=True, text=True, env=demo_env(),
    )


def run_verify(url: str, expect_marker: str = EXPECT_MARKER) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SRC / "verify.py"), "--url", url,
         "--expect-marker", expect_marker, "--timeout", "2"],
        capture_output=True, text=True, env=demo_env(),
    )


def wait_for_port(port: int, timeout: float = 10.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(0.25)
            try:
                sock.connect(("127.0.0.1", port))
                return True
            except OSError:
                time.sleep(0.1)
    return False


def start_server(root: Path, port: int) -> subprocess.Popen:
    proc = subprocess.Popen(
        [sys.executable, str(SRC / "server.py"), "--root", str(root),
         "--host", "127.0.0.1", "--port", str(port)],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    wait_for_port(port)
    return proc


def stop_server(proc: subprocess.Popen) -> None:
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=5)
    if proc.stdout is not None:
        proc.stdout.close()
