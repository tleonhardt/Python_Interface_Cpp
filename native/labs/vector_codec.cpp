#include "vector_codec.hpp"

#include <limits>
#include <new>
#include <stdexcept>
#include <zlib.h>

namespace lab {
namespace {
uLong zlib_size(std::size_t size) {
    if (size > (std::numeric_limits<uLong>::max)()) {
        throw std::overflow_error("size exceeds zlib's unsigned long limit");
    }
    return static_cast<uLong>(size);
}
}

std::vector<unsigned char> compress(const std::vector<unsigned char>& data) {
    const uLong size = zlib_size(data.size());
    uLongf written = compressBound(size);
    if (written < size) {
        throw std::overflow_error("compressed buffer would be too large");
    }
    std::vector<unsigned char> output(written);
    const int status = ::compress(output.data(), &written, data.data(), size);
    if (status == Z_MEM_ERROR) {
        throw std::bad_alloc();
    }
    if (status != Z_OK) {
        throw std::runtime_error("zlib compression failed");
    }
    output.resize(written);
    return output;
}

std::vector<unsigned char> decompress(const std::vector<unsigned char>& data,
                                      std::size_t expected_size) {
    const uLong size = zlib_size(data.size());
    // Give zlib room to distinguish zero output bytes from one.
    uLongf written = expected_size ? zlib_size(expected_size) : 1;
    std::vector<unsigned char> output(written);
    const int status = uncompress(output.data(), &written, data.data(), size);
    if (status == Z_MEM_ERROR) {
        throw std::bad_alloc();
    }
    if (status != Z_OK || written != expected_size) {
        throw std::invalid_argument("invalid zlib stream or incorrect expected_size");
    }
    output.resize(written);
    return output;
}
}
