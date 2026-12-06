"""One contract for Python and every compiled binding taught in the guide."""

from importlib import import_module

import pytest

MODULES = (
    "comparison.reference",
    "native_examples.cffi_fib",
    "native_examples.cython_fib",
    "native_examples.cython_typed",
    "native_examples.swig_fib",
    "native_examples.pybind_fib",
    "native_examples.nanobind_fib",
    "rust_fibonacci",
)


@pytest.fixture(params=MODULES)
def fibonacci(request):
    return import_module(request.param).compute_fibonacci


def test_workshop_sequence(fibonacci):
    previous, current = 1, 1
    for n in range(45):
        assert fibonacci(n) == current
        previous, current = current, previous + current


@pytest.mark.parametrize("n", [-1, 45])
def test_outside_native_range(fibonacci, n):
    with pytest.raises(ValueError):
        fibonacci(n)


def test_wrapped_struct():
    from native_examples.swig_fib import populate_struct

    message = populate_struct(7, 42, 1024)
    assert (message.type, message.job, message.size) == (7, 42, 1024)
