"""Approximate the integral of cos(x) using left-endpoint rectangles."""

from libc.math cimport cos


def integrate_cos(double start, double stop, Py_ssize_t steps):
    if steps <= 0:
        raise ValueError("steps must be positive")

    cdef double width = (stop - start) / steps
    cdef double total = 0.0
    cdef Py_ssize_t i
    for i in range(steps):
        total += cos(start + i * width)
    return total * width
