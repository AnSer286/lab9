"""Task 4 (variant 4): Python <-> Go over JSON via subprocess.

These tests build and invoke the real Go binary; the exchange is never faked.
"""

from __future__ import annotations

import json
import subprocess

import pytest

from caller import compute_via_go


def test_basic(go_binary):
    result = compute_via_go([1, 2, 3, 4, 5], binary=go_binary)
    assert result == {
        "count": 5,
        "sum": 15,
        "sum_squares": 55,
        "min": 1,
        "max": 5,
        "mean": 3.0,
    }


def test_negatives(go_binary):
    result = compute_via_go([-2, -1, 0, 3], binary=go_binary)
    assert result["sum"] == 0
    assert result["sum_squares"] == 14
    assert result["min"] == -2
    assert result["max"] == 3
    assert result["count"] == 4


def test_single_element(go_binary):
    result = compute_via_go([7], binary=go_binary)
    assert result["mean"] == 7.0
    assert result["min"] == result["max"] == 7


def test_empty_raises_runtime_error(go_binary):
    # Go exits non-zero on empty input; the caller surfaces it as RuntimeError.
    with pytest.raises(RuntimeError):
        compute_via_go([], binary=go_binary)


def test_missing_binary_raises_file_not_found(tmp_path):
    ghost = tmp_path / "does_not_exist"
    with pytest.raises(FileNotFoundError):
        compute_via_go([1, 2, 3], binary=ghost)


def test_roundtrip_matches_manual_json(go_binary):
    # Cross-check the subprocess path against a hand-driven invocation.
    payload = json.dumps({"numbers": [10, 20, 30]}).encode("utf-8")
    proc = subprocess.run(
        [str(go_binary)],
        input=payload,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    assert proc.returncode == 0
    manual = json.loads(proc.stdout)
    assert manual == compute_via_go([10, 20, 30], binary=go_binary)
