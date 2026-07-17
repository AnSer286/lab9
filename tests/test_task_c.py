"""Task 9 (variant 4): Rust (PyO3) correctness, cross-checked against Python.

``fastcalc`` is the compiled Rust extension module. If it has not been built
yet the whole module is skipped with a clear reason (see README for the build
command); every test that does run calls real Rust code.
"""

from __future__ import annotations

import pytest

fastcalc = pytest.importorskip(
    "fastcalc",
    reason="build/install the Rust module first: `maturin build --release` in rustlib/",
)

from benchmark import compare, py_count_primes, py_sum_of_squares  # noqa: E402


@pytest.mark.parametrize("n", [0, 1, 2, 3, 5, 10, 100, 1000, 5000])
def test_sum_of_squares_matches_python(n):
    assert fastcalc.sum_of_squares(n) == py_sum_of_squares(n)


@pytest.mark.parametrize("limit", [0, 1, 2, 3, 10, 100, 1000, 5000])
def test_count_primes_matches_python(limit):
    assert fastcalc.count_primes(limit) == py_count_primes(limit)


def test_sum_of_squares_known_value():
    assert fastcalc.sum_of_squares(5) == 55


def test_count_primes_known_value():
    assert fastcalc.count_primes(100) == 25


def test_large_input_no_overflow():
    # The Rust accumulator is u128, so it stays exact for large n like Python.
    n = 1_000_000
    assert fastcalc.sum_of_squares(n) == py_sum_of_squares(n)


def test_compare_harness_agrees():
    # The benchmark comparator returns a valid, agreeing measurement.
    row = compare("sum_of_squares", fastcalc.sum_of_squares, py_sum_of_squares, 1000, repeat=1)
    assert row["result"] == py_sum_of_squares(1000)
    assert row["rust_s"] >= 0.0
    assert row["py_s"] >= 0.0
    assert row["speedup"] > 0.0


@pytest.mark.parametrize("func", [
    lambda: fastcalc.sum_of_squares(-1),
    lambda: fastcalc.count_primes(-5),
])
def test_negative_input_rejected(func):
    # The Rust signatures take u64; PyO3 refuses negative integers.
    with pytest.raises(OverflowError):
        func()


@pytest.mark.parametrize("func", [
    lambda: fastcalc.sum_of_squares(3.5),
    lambda: fastcalc.count_primes(3.5),
])
def test_non_integer_input_rejected(func):
    # A float cannot be coerced to the u64 argument.
    with pytest.raises(TypeError):
        func()
