# Python Native Interfaces

Call the same Fibonacci function from Python through [CFFI](https://cffi.readthedocs.io/),
[Cython](https://cython.org/), [SWIG](https://www.swig.org/),
[pybind11](https://github.com/pybind/pybind11), [nanobind](https://nanobind.readthedocs.io/), and
[PyO3](https://pyo3.rs/).

## Try it

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), a C/C++17 compiler, Rust with
Cargo, and the zlib development headers. The default interpreter is CPython 3.15. Platform-specific
instructions are in the
[getting-started guide](https://tleonhardt.github.io/Python_Interface_Cpp/#install-the-toolchain).

```sh
uv sync --locked
uv run --locked python -c "from rust_fibonacci import compute_fibonacci; print(compute_fibonacci(20))"
uv run --locked python -m pytest
```

The Rust call prints `17711`. The original workshop starts its sequence at `1, 2, 3, 5`, so its
index 20 corresponds to the conventional Fibonacci number F(22).

| To                                    | Run              |
| ------------------------------------- | ---------------- |
| Build the extensions and run tests    | `make test`      |
| Compare timings on your machine       | `make benchmark` |
| Install the prek Git hook             | `make hooks`     |
| Run code quality checks               | `make check`     |
| Serve the Zensical guide              | `make docs`      |
| Build the site with strict validation | `make docs-test` |

## Fibonacci benchmark

On December 5, 2026, each implementation computed `fib(20) = 17711` on an Apple M3 Max running macOS
27.2.1 and CPython 3.15.2 (Apple Clang 21.0.0, rustc 1.100.1). Each row shows the median of nine
samples of one million calls. Speedup is relative to pure Python on the same machine.

| Implementation   | Median ns/call | Speedup vs. Python |
| ---------------- | -------------: | -----------------: |
| Python           |          219.0 |               1.0× |
| CFFI (ABI)       |          107.5 |               2.0× |
| Cython (wrapper) |           21.4 |              10.2× |
| Cython (typed)   |           21.2 |              10.4× |
| SWIG             |           30.6 |               7.2× |
| pybind11         |           39.4 |               5.6× |
| nanobind         |           23.6 |               9.3× |
| PyO3             |           25.9 |               8.4× |

To generate this table on your machine, run the following from the repository root after setup. See
the [benchmark guide](https://tleonhardt.github.io/Python_Interface_Cpp/benchmark/) for how the
calls are timed and how to change the workload.

```sh
uv run --locked python -m comparison.benchmark --markdown -n 20 --calls 1000000 --repeat 9
```

## Explore the code

- [C and C++ bindings](native/) share one scikit-build-core/CMake build. Compare the binding
  declarations and the native functions they call.
- [Rust extension](rust/) uses PyO3 and maturin. It exposes the same Python function as the C and
  C++ examples.
- [The guide to the bindings](https://tleonhardt.github.io/Python_Interface_Cpp/bindings/) explains
  when each approach fits.
  [Workshop exercises](https://tleonhardt.github.io/Python_Interface_Cpp/exercises/) cover typed
  loops, buffers, vectors, callbacks, and passing Python sequences to Rust with PyO3.

The original [slides](Interfacing_C_C++_with_Python.pdf) and
[lab handout](Interfacing_C_C++_with_Python-Exercises.pdf) accompany the
[2019 workshop checkout](https://github.com/tleonhardt/Python_Interface_Cpp/tree/398eab0c6e7f5e0358edb6644c71b5fdc6b2606a).
Its [PyPy](https://pypy.org/) comparisons, Ruby extension, FastLZ exercises, and platform-specific
build scripts are available there. For the current exercises, use the
[Zensical guide](https://tleonhardt.github.io/Python_Interface_Cpp/).
