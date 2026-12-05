%module swig_fib

%{
#include "fibonacci.h"
#include "metadata.h"
%}

%include "stdint.i"

%exception compute_fibonacci {
    $action
    if (result < 0)
        SWIG_exception_fail(SWIG_ValueError, "n must be between 0 and 44");
}

%include "fibonacci.h"
%include "metadata.h"
