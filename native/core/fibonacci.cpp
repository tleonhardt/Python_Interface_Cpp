#include "fibonacci.hpp"

#include <stdexcept>

int workshop::compute_fibonacci(int n)
{
    if (n < 0 || n > 44)
        throw std::invalid_argument("n must be between 0 and 44");

    int current = 1;
    int previous = 1;
    for (int i = 0; i < n; ++i) {
        int next = current + previous;
        previous = current;
        current = next;
    }
    return current;
}
