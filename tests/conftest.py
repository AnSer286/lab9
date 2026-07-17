"""Shared pytest fixtures for the lab 9 test-suite."""

from __future__ import annotations

import platform
import subprocess
import sys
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
