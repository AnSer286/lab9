//! fastcalc — a small Rust extension module exposed to Python via PyO3
//! (variant 4, task 9 — compare Rust vs pure-Python execution speed).
//!
//! Each exported function follows the `_impl` pattern: a pure Rust function
//! that carries the logic (unit-testable without a Python interpreter) plus a
//! thin `#[pyfunction]` wrapper that bridges it to Python.

use pyo3::prelude::*;

/// Sum of squares 1^2 + 2^2 + ... + n^2.
///
/// The loop counter stays `u64` for speed while the accumulator is `u128` so
/// large `n` cannot silently overflow — this keeps the result identical to
/// Python's arbitrary-precision integers.
fn sum_of_squares_impl(n: u64) -> u128 {
    let mut acc: u128 = 0;
    for i in 1..=n {
        let v = u128::from(i);
        acc += v * v;
    }
    acc
}

/// Trial-division primality test.
fn is_prime(n: u64) -> bool {
    if n < 2 {
        return false;
    }
    if n < 4 {
        return true;
    }
    if n % 2 == 0 {
        return false;
    }
    let mut d = 3u64;
    while d * d <= n {
        if n % d == 0 {
            return false;
        }
        d += 2;
    }
    true
}

/// Count the prime numbers in the inclusive range [2, limit].
fn count_primes_impl(limit: u64) -> u64 {
    (2..=limit).filter(|&n| is_prime(n)).count() as u64
}

#[pyfunction]
fn sum_of_squares(n: u64) -> u128 {
    sum_of_squares_impl(n)
}

#[pyfunction]
fn count_primes(limit: u64) -> u64 {
    count_primes_impl(limit)
}

/// The Python module. PyO3 0.23+ passes the module as `&Bound<'_, PyModule>`
/// (the modern bound API — not the deprecated `&PyModule`).
#[pymodule]
fn fastcalc(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(sum_of_squares, m)?)?;
    m.add_function(wrap_pyfunction!(count_primes, m)?)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn sum_of_squares_small() {
        assert_eq!(sum_of_squares_impl(0), 0);
        assert_eq!(sum_of_squares_impl(1), 1);
        assert_eq!(sum_of_squares_impl(3), 14); // 1 + 4 + 9
        assert_eq!(sum_of_squares_impl(5), 55);
    }

    #[test]
    fn sum_of_squares_no_overflow_large() {
        // n(n+1)(2n+1)/6 for n = 10_000; overflows u32 but fits u128.
        assert_eq!(sum_of_squares_impl(10_000), 333_383_335_000);
    }

    #[test]
    fn is_prime_basic() {
        assert!(!is_prime(0));
        assert!(!is_prime(1));
        assert!(is_prime(2));
        assert!(is_prime(3));
        assert!(!is_prime(4));
        assert!(is_prime(13));
        assert!(!is_prime(15));
        assert!(is_prime(7919)); // 1000th prime
    }

    #[test]
    fn count_primes_ranges() {
        assert_eq!(count_primes_impl(1), 0);
        assert_eq!(count_primes_impl(2), 1);
        assert_eq!(count_primes_impl(10), 4); // 2, 3, 5, 7
        assert_eq!(count_primes_impl(100), 25);
    }
}
