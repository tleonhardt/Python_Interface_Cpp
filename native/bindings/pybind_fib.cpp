#include <pybind11/pybind11.h>

#include "fibonacci.hpp"

PYBIND11_MODULE(pybind_fib, module)
{
    module.def("compute_fibonacci", &workshop::compute_fibonacci, pybind11::arg("n"));
}
