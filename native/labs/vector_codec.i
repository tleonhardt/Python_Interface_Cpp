%module vector_codec
%{
#include "vector_codec.hpp"
%}

%include <std_vector.i>
%include <exception.i>
%template(ByteVector) std::vector<unsigned char>;

%exception {
    try {
        $action
    } catch (const std::invalid_argument& e) {
        SWIG_exception(SWIG_ValueError, e.what());
    } catch (const std::overflow_error& e) {
        SWIG_exception(SWIG_OverflowError, e.what());
    } catch (const std::bad_alloc& e) {
        SWIG_exception(SWIG_MemoryError, e.what());
    } catch (const std::exception& e) {
        SWIG_exception(SWIG_RuntimeError, e.what());
    }
}
%include "vector_codec.hpp"
