%module vector_codec
%{
#include "vector_codec.hpp"
%}

%include <std_vector.i>
%include <exception.i>
// Python indexing and pop() check bounds before accessing an element.
%ignore std::vector<unsigned char>::front;
%ignore std::vector<unsigned char>::back;
%ignore std::vector<unsigned char>::pop_back;

%exception {
    try {
        $action
    } catch (const std::out_of_range& e) {
        SWIG_exception(SWIG_IndexError, e.what());
    } catch (const std::length_error& e) {
        SWIG_exception(SWIG_OverflowError, e.what());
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
%template(ByteVector) std::vector<unsigned char>;

// Copy the contiguous result directly into a single Python bytes object.
%typemap(out) std::vector<unsigned char> {
    const std::vector<unsigned char>& bytes = $1;
    if (bytes.size() > static_cast<std::size_t>(PY_SSIZE_T_MAX)) {
        SWIG_exception(SWIG_OverflowError, "result exceeds the Python bytes size limit");
    }
    $result = PyBytes_FromStringAndSize(reinterpret_cast<const char*>(bytes.data()),
                                        static_cast<Py_ssize_t>(bytes.size()));
}
%include "vector_codec.hpp"
