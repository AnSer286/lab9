"""Task 1 (variant 4): integration tests against the real Go HTTP server.

The ``running_server`` fixture compiles and launches the actual Go binary, so
every request here crosses a real HTTP connection into Go.
"""

from __future__ import annotations

import urllib.error
import urllib.request

import pytest

from http_client import compute_via_http


def test_compute_ok(running_server):
    result = compute_via_http([1, 2, 3, 4], base_url=running_server)
    assert result == {"count": 4, "sum": 10, "min": 1, "max": 4, "mean": 2.5}


def test_compute_negatives(running_server):
    result = compute_via_http([-5, 5], base_url=running_server)
    assert result["sum"] == 0
    assert result["min"] == -5
    assert result["max"] == 5


def test_empty_returns_400(running_server):
    with pytest.raises(urllib.error.HTTPError) as exc:
        compute_via_http([], base_url=running_server)
    assert exc.value.code == 400


def test_wrong_method_returns_405(running_server):
    # GET is not allowed on /compute; urllib surfaces it as HTTPError 405.
    req = urllib.request.Request(running_server + "/compute", method="GET")
    with pytest.raises(urllib.error.HTTPError) as exc:
        urllib.request.urlopen(req, timeout=10)
    assert exc.value.code == 405
