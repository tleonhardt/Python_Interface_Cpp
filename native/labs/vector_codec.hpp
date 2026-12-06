#pragma once

#include <cstddef>
#include <vector>

namespace lab {
std::vector<unsigned char> compress(const std::vector<unsigned char>& data);
std::vector<unsigned char> decompress(const std::vector<unsigned char>& data,
                                      std::size_t expected_size);
}
