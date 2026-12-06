"""Expose an existing C function through its header."""

cdef extern from "fibonacci.h":
    int c_compute_fibonacci "compute_fibonacci"(int n)


def compute_fibonacci(int n):
    cdef int result = c_compute_fibonacci(n)
    if result < 0:
        raise ValueError("n must be between 0 and 44")
    return result
