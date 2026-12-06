"""Expose zlib's one-shot C functions to contiguous Python byte buffers."""

from cpython.pyport cimport PY_SSIZE_T_MAX
from libc.limits cimport ULONG_MAX

cdef extern from "zlib.h":
    int Z_OK, Z_MEM_ERROR
    unsigned long compressBound(unsigned long source_size)
    int z_compress "compress"(unsigned char *dest, unsigned long *dest_size,
                              const unsigned char *source, unsigned long source_size)
    int uncompress(unsigned char *dest, unsigned long *dest_size,
                   const unsigned char *source, unsigned long source_size)


cdef unsigned long zlib_size(Py_ssize_t size) except? 0:
    if size < 0:
        raise ValueError("size must be nonnegative")
    if <size_t>size > ULONG_MAX:
        raise OverflowError("size exceeds zlib's unsigned long limit")
    return <unsigned long>size


def compress(const unsigned char[::1] data not None):
    cdef unsigned long size = zlib_size(data.shape[0])
    cdef unsigned long capacity = compressBound(size)
    if capacity < size or capacity > PY_SSIZE_T_MAX:
        raise OverflowError("compressed buffer would be too large")

    cdef bytearray output = bytearray(capacity)
    cdef const unsigned char *source = &data[0] if size else NULL
    cdef int status = z_compress(<unsigned char *>output, &capacity, source, size)
    if status == Z_MEM_ERROR:
        raise MemoryError()
    if status != Z_OK:
        raise RuntimeError("zlib compression failed")
    return bytes(memoryview(output)[:capacity])


def decompress(const unsigned char[::1] data not None, Py_ssize_t expected_size):
    cdef unsigned long size = zlib_size(data.shape[0])
    # Give zlib room to distinguish zero output bytes from one.
    cdef unsigned long written = max(1, zlib_size(expected_size))
    cdef bytearray output = bytearray(written)
    cdef const unsigned char *source = &data[0] if size else NULL
    cdef int status = uncompress(<unsigned char *>output, &written, source, size)
    if status == Z_MEM_ERROR:
        raise MemoryError()
    if status != Z_OK or written != expected_size:
        raise ValueError("invalid zlib stream or incorrect expected_size")
    return bytes(memoryview(output)[:written])
