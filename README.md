# Python Native Interfaces

Call the same Fibonacci function from Python through CFFI, Cython, SWIG, pybind11, nanobind, and PyO3. The examples also show how to pass byte buffers, expose a C struct, and call a Python override from C++. Every worked example builds into a Python environment and runs under pytest.

## Try it

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), a C/C++17 compiler, Rust with Cargo, and the zlib development headers. The default interpreter is CPython 3.15. Platform-specific instructions are in the [getting-started guide](docs/index.md).

```sh
uv sync --locked
uv run --locked python -c "from rust_fibonacci import compute_fibonacci; print(compute_fibonacci(20))"
uv run --locked python -m pytest
```

The Rust call prints `17711`. The original workshop starts its sequence at `1, 2, 3, 5`, so its index 20 corresponds to the conventional Fibonacci number F(22).

| To | Run |
| --- | --- |
| Build the extensions and run tests | `make test` |
| Compare timings on your machine | `make benchmark` |
| Install the prek Git hook | `make hooks` |
| Run code quality checks | `make check` |
| Serve the Zensical guide | `make docs` |
| Build the site with strict validation | `make docs-test` |

## Explore the code

- [C and C++ bindings](native/) share one scikit-build-core/CMake build. Compare the binding declarations and the native functions they call.
- [Rust extension](rust/) uses PyO3 and maturin. It exposes the same Python function as the C and C++ examples.
- [The guide to the bindings](docs/bindings.md) explains when each approach fits. [Workshop exercises](docs/exercises.md) walk through typed loops, buffers, vectors, and callbacks.
- [Benchmark instructions](docs/benchmark.md) describe the measurements and their limits.

The original [slides](Interfacing_C_C++_with_Python.pdf) and [lab handout](Interfacing_C_C++_with_Python-Exercises.pdf) accompany the [2019 workshop checkout](https://github.com/tleonhardt/Python_Interface_Cpp/tree/398eab0c6e7f5e0358edb6644c71b5fdc6b2606a). Its PyPy comparisons, Ruby extension, FastLZ exercises, and platform-specific build scripts are available there. For the current exercises, use the [Zensical guide](https://tleonhardt.github.io/Python_Interface_Cpp/).
