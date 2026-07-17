"""Task 4 (variant 4): call the Go JSON calculator from Python.

Python serialises a request to JSON, feeds it to the compiled Go binary over
stdin and parses the JSON the binary writes back to stdout. The Go process is
invoked for real via :mod:`subprocess` — nothing is emulated in Python.
"""

from __future__ import annotations

import json
import platform
import subprocess
from pathlib import Path
from typing import Iterable, Optional, Union

# Windows binaries carry the .exe suffix; POSIX ones do not. Never hard-code it.
BINARY_EXT = ".exe" if platform.system() == "Windows" else ""

# Repository root = parent of this file's directory (…/mitp/lab9).
ROOT = Path(__file__).resolve().parent.parent


def go_binary_path() -> Path:
    """Return the expected path of the compiled ``jsoncalc`` binary."""
    return ROOT / "bin" / f"jsoncalc{BINARY_EXT}"


def compute_via_go(
    numbers: Iterable[int],
    binary: Optional[Union[str, Path]] = None,
    timeout: float = 10.0,
) -> dict:
    """Send ``numbers`` to the Go binary and return the parsed statistics.

    Raises:
        FileNotFoundError: the binary has not been built yet.
        RuntimeError: the Go process exited with a non-zero status.
        subprocess.TimeoutExpired: the process did not finish in ``timeout`` s.
        json.JSONDecodeError: the process produced invalid JSON.
    """
    binary = Path(binary) if binary is not None else go_binary_path()
    if not binary.exists():
        raise FileNotFoundError(
            f"Go binary not found: {binary}. Build it with "
            f"`go build -o {binary} ./jsoncalc` inside the go/ module."
        )

    payload = json.dumps({"numbers": list(numbers)}).encode("utf-8")
    proc = subprocess.run(
        [str(binary)],
        input=payload,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=timeout,
    )
    if proc.returncode != 0:
        message = proc.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(
            f"Go process exited with code {proc.returncode}: {message}"
        )
    return json.loads(proc.stdout)


if __name__ == "__main__":
    demo = [1, 2, 3, 4, 5]
    result = compute_via_go(demo)
    print(f"numbers = {demo}")
    print(f"result  = {result}")
