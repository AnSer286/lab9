"""Task 1 (variant 4): Python client for the Go /compute HTTP endpoint.

Uses only the standard library (urllib) so there are no third-party runtime
dependencies. The request travels over a real TCP/HTTP connection to the Go
server — nothing is stubbed.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Iterable


def compute_via_http(numbers: Iterable[int], base_url: str, timeout: float = 10.0) -> dict:
    """POST ``numbers`` to ``base_url``/compute and return the parsed statistics.

    Raises:
        urllib.error.HTTPError: the server answered with a 4xx/5xx status.
        urllib.error.URLError: the server could not be reached.
        json.JSONDecodeError: the server returned invalid JSON.
    """
    payload = json.dumps({"numbers": list(numbers)}).encode("utf-8")
    request = urllib.request.Request(
        url=base_url.rstrip("/") + "/compute",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read())


if __name__ == "__main__":
    import os

    url = os.getenv("BASE_URL", "http://127.0.0.1:8080")
    print(compute_via_http([1, 2, 3, 4, 5], url))
