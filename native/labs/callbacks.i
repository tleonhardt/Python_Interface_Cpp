%module(directors="1") callbacks
%{
#include "callbacks.hpp"
%}

%include <std_string.i>
%feature("director") Logger;
%feature("director:except") Logger::log {
    if ($error != NULL) {
        throw Swig::DirectorMethodException();
    }
}
%exception {
    try {
        $action
    } catch (const Swig::DirectorException&) {
        // The director left the original exception in Python's error indicator.
        SWIG_fail;
    }
}
%include "callbacks.hpp"
