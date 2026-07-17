"""Task 9 (variant 4): compare Rust (PyO3) vs pure-Python execution speed.

Both implementations compute identical results; the Rust versions are invoked
for real through the compiled ``fastcalc`` extension module (built from
../rustlib with maturin). Run directly to print a comparison table:

    python python/benchmark.py
"""

from __future__ import annotations

import time
from typing import Callable

import fastcalc


def py_sum_of_squares(n: int) -> int:
    """Pure-Python twin of fastcalc.sum_of_squares."""
    total = 0
    for i in range(1, n + 1):
        total += i * i
    return total


def py_is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n < 4:
        return True
    if n % 2 == 0:
        return False
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def py_count_primes(limit: int) -> int:
    """Pure-Python twin of fastcalc.count_primes."""
    return sum(1 for n in range(2, limit + 1) if py_is_prime(n))


def _time_best(fn: Callable[[int], int], arg: int, repeat: int) -> tuple[float, int]:
    """Return the fastest of ``repeat`` runs together with the result."""
    best = float("inf")
    result = 0
    for _ in range(repeat):
        start = time.perf_counter()
        result = fn(arg)
        best = min(best, time.perf_counter() - start)
    return best, result


def compare(name, rust_fn, py_fn, arg: int, repeat: int = 3) -> dict:
    """Time Rust and Python on ``arg`` and assert they agree."""
    rust_time, rust_res = _time_best(rust_fn, arg, repeat)
    py_time, py_res = _time_best(py_fn, arg, repeat)
    if rust_res != py_res:
        raise AssertionError(
            f"{name}: Rust result {rust_res} != Python result {py_res}"
        )
    speedup = py_time / rust_time if rust_time > 0 else float("inf")
    return {
        "name": name,
        "arg": arg,
        "result": rust_res,
        "rust_s": rust_time,
        "py_s": py_time,
        "speedup": speedup,
    }


def run(repeat: int = 3) -> list[dict]:
    """Run the standard comparison set and return the measured rows."""
    return [
        compare("sum_of_squares", fastcalc.sum_of_squares, py_sum_of_squares, 5_000_000, repeat),
        compare("count_primes", fastcalc.count_primes, py_count_primes, 200_000, repeat),
    ]


def main() -> None:
    rows = run()
    header = f"{'function':<16}{'arg':>10}{'rust (s)':>12}{'python (s)':>13}{'speedup':>10}"
    print(header)
    print("-" * len(header))
    for r in rows:
        print(
            f"{r['name']:<16}{r['arg']:>10}"
            f"{r['rust_s']:>12.4f}{r['py_s']:>13.4f}{r['speedup']:>9.1f}x"
        )


if __name__ == "__main__":
    main()
