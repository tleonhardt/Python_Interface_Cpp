"""Compile the algorithm itself using Cython's native integer types."""


cpdef int compute_fibonacci(int n):
    if n < 0 or n > 44:
        raise ValueError("n must be between 0 and 44")

    cdef int current = 1
    cdef int previous = 1
    cdef int i
    for i in range(n):
        current, previous = current + previous, current
    return current
