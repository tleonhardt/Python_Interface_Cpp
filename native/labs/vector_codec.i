%module vector_codec
%{
#include "vector_codec.hpp"
%}

// Python's sequence iterator calls checked integer indexing on each step.
#define SWIG_NO_EXPORT_ITERATOR_METHODS
%include <std_vector.i>
%include <exception.i>

%pythoncode %{
from collections.abc import Iterable as _Iterable


def _as_byte_vector(source):
    if isinstance(source, ByteVector):
        return source

    vector = ByteVector()
    for item in source:
        try:
            vector.append(item)
        except OverflowError as exc:
            raise TypeError("ByteVector elements must be integers from 0 to 255") from exc
    return vector
%}

// SWIG probes a Python iterable during overload resolution. Validate single-pass
// inputs as they arrive, then pass the native vector to the copy constructor.
%pythonprepend std::vector<unsigned char>::vector %{
    if len(args) == 1 and not isinstance(args[0], (int, ByteVector)):
        source = args[0]
        source_type = type(source)
        reusable = source_type in (list, tuple, bytes, bytearray, range, memoryview, str)
        if not reusable and (isinstance(source, _Iterable) or hasattr(source_type, "__getitem__")):
            args = (_as_byte_vector(source),)
%}

// Python indexing and pop() check bounds before accessing an element.
%ignore std::vector<unsigned char>::front;
%ignore std::vector<unsigned char>::back;
%ignore std::vector<unsigned char>::pop_back;
%ignore std::vector<unsigned char>::get_allocator;

// Keep the native integer overloads. Handle slices with Python's bounds and step rules.
%ignore std::vector<unsigned char>::__getitem__(SWIGPY_SLICEOBJECT *);
%ignore std::vector<unsigned char>::__setitem__(SWIGPY_SLICEOBJECT *);
%ignore std::vector<unsigned char>::__setitem__(
    SWIGPY_SLICEOBJECT *, const std::vector<unsigned char, std::allocator<unsigned char> >&);
%ignore std::vector<unsigned char>::__delitem__(SWIGPY_SLICEOBJECT *);

%feature("shadow") std::vector<unsigned char>::__getitem__ %{
def __getitem__(self, key):
    if isinstance(key, slice):
        return ByteVector(bytes(self[i] for i in range(*key.indices(len(self)))))
    return $action(self, key)
%}
%feature("shadow") std::vector<unsigned char>::__setitem__ %{
def __setitem__(self, key, value):
    if isinstance(key, slice):
        # The iterable may mutate self or export a multi-byte buffer.
        replacement = bytes(element for element in value)
        data = bytearray(self)
        data[key] = replacement
        self.swap(ByteVector(data))
    else:
        $action(self, key, value)
%}
%feature("shadow") std::vector<unsigned char>::__delitem__ %{
def __delitem__(self, key):
    if isinstance(key, slice):
        data = bytearray(self)
        del data[key]
        self.swap(ByteVector(data))
    else:
        $action(self, key)
%}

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
%pythonprepend lab::compress %{ data = _as_byte_vector(data) %}
%pythonprepend lab::decompress %{ data = _as_byte_vector(data) %}
%include "vector_codec.hpp"
