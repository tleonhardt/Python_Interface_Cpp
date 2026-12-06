"""Approximate the integral of cos(x) using left-endpoint rectangles."""

from cpython.exc cimport PyErr_CheckSignals
from libc.math cimport cos


def integrate_cos(double start, double stop, Py_ssize_t steps):
    if steps <= 0:
        raise ValueError("steps must be positive")

    cdef double width = (stop - start) / steps
    cdef double total = 0.0
    cdef Py_ssize_t i, first = 0, end
    cdef Py_ssize_t chunk_size = 65_536
    while first < steps:
        end = first + min(steps - first, chunk_size)
        with nogil:
            for i in range(first, end):
                total += cos(start + i * width)
        PyErr_CheckSignals()
        first = end
    return total * width
