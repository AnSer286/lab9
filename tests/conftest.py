"""Shared pytest fixtures for the lab 9 test-suite."""

from __future__ import annotations

import contextlib
import os
import platform
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PYTHON_DIR = ROOT / "python"
GO_DIR = ROOT / "go"

# Make the plain modules under python/ importable from the tests.
if str(PYTHON_DIR) not in sys.path:
    sys.path.insert(0, str(PYTHON_DIR))

BINARY_EXT = ".exe" if platform.system() == "Windows" else ""


@pytest.fixture(scope="session")
def go_binary() -> Path:
    """Compile the jsoncalc Go binary once per test session and return its path."""
    binary = ROOT / "bin" / f"jsoncalc{BINARY_EXT}"
    binary.parent.mkdir(parents=True, exist_ok=True)
    build = subprocess.run(
        ["go", "build", "-o", str(binary), "./jsoncalc"],
        cwd=str(GO_DIR),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if build.returncode != 0:
        pytest.fail(
            "go build failed: " + build.stderr.decode("utf-8", errors="replace")
        )
    return binary


def _build_go_binary(name: str) -> Path:
    """Compile ./<name> from the go module into bin/<name>[.exe]."""
    binary = ROOT / "bin" / f"{name}{BINARY_EXT}"
    binary.parent.mkdir(parents=True, exist_ok=True)
    build = subprocess.run(
        ["go", "build", "-o", str(binary), f"./{name}"],
        cwd=str(GO_DIR),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if build.returncode != 0:
        pytest.fail(
            f"go build ./{name} failed: "
            + build.stderr.decode("utf-8", errors="replace")
        )
    return binary


def _free_port() -> int:
    """Reserve and immediately release a free TCP port on the loopback."""
    with contextlib.closing(socket.socket(socket.AF_INET, socket.SOCK_STREAM)) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _wait_until_serving(host: str, port: int, timeout: float = 10.0) -> None:
    """Block until the TCP port accepts connections or raise on timeout."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        with contextlib.closing(
            socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        ) as sock:
            sock.settimeout(0.5)
            if sock.connect_ex((host, port)) == 0:
                return
        time.sleep(0.1)
    raise TimeoutError(f"server did not start on {host}:{port} within {timeout}s")


@pytest.fixture(scope="session")
def httpserver_binary() -> Path:
    """Compile the httpserver Go binary once per session."""
    return _build_go_binary("httpserver")


@pytest.fixture
def running_server(httpserver_binary):
    """Start the Go HTTP server on a free port and yield its base URL.

    The subprocess is always terminated in teardown so no server leaks between
    tests, even if the test body raises.
    """
    host = "127.0.0.1"
    port = _free_port()
    proc = subprocess.Popen(
        [str(httpserver_binary)],
        env={**os.environ, "ADDR": f"{host}:{port}"},
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        _wait_until_serving(host, port)
        yield f"http://{host}:{port}"
    finally:
        proc.terminate()
        with contextlib.suppress(subprocess.TimeoutExpired):
            proc.wait(timeout=5)
        if proc.poll() is None:
            proc.kill()
            proc.wait(timeout=5)
