"""Time the same call across all implementations using a release build."""

import argparse
import platform
import sys
from statistics import median
from timeit import Timer

import rust_fibonacci
from native_examples import cffi_fib, cython_fib, cython_typed, nanobind_fib, pybind_fib, swig_fib

from . import reference


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "-n", type=int, default=20, metavar="INDEX", help="workshop index (0 to 44)"
    )
    parser.add_argument("--calls", type=int, default=100_000, help="calls per timing sample")
    parser.add_argument("--repeat", type=int, default=5, help="number of timing samples")
    args = parser.parse_args()
    if not 0 <= args.n <= 44 or min(args.calls, args.repeat) < 1:
        parser.error("use an index from 0 to 44 and positive sample sizes")

    expected = reference.compute_fibonacci(args.n)
    print(f"{sys.implementation.name} {platform.python_version()} on {platform.platform()}")
    print(f"fib({args.n}) = {expected}, median of {args.repeat} × {args.calls:,} calls")
    print(f"{'Implementation':<18} {'ns/call':>10} {'speedup':>9}")
    for name, module in (
        ("Python", reference),
        ("CFFI (ABI)", cffi_fib),
        ("Cython (wrapper)", cython_fib),
        ("Cython (typed)", cython_typed),
        ("SWIG", swig_fib),
        ("pybind11", pybind_fib),
        ("nanobind", nanobind_fib),
        ("PyO3", rust_fibonacci),
    ):
        fib = module.compute_fibonacci
        if fib(args.n) != expected:
            raise ValueError(f"{name} disagrees with the Python reference")
        timer = Timer("fib(n)", globals={"fib": fib, "n": args.n})
        seconds = median(timer.repeat(repeat=args.repeat, number=args.calls)) / args.calls
        if module is reference:
            baseline = seconds
        print(f"{name:<18} {seconds * 1e9:>10.1f} {baseline / seconds:>8.2f}x")


if __name__ == "__main__":
    main()
