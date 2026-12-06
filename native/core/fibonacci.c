#include "fibonacci.h"

int compute_fibonacci(int n)
{
    if (n < 0 || n > 44)
        return -1;

    int current = 1;
    int previous = 1;
    for (int i = 0; i < n; ++i) {
        int next = current + previous;
        previous = current;
        current = next;
    }
    return current;
}
