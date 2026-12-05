#include <nanobind/nanobind.h>

#include "fibonacci.hpp"

NB_MODULE(nanobind_fib, module)
{
    module.def("compute_fibonacci", &workshop::compute_fibonacci, nanobind::arg("n"));
}
