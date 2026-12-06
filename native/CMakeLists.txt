cmake_minimum_required(VERSION 3.22)
project(native_examples LANGUAGES C CXX)

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(Python 3.11 REQUIRED COMPONENTS Interpreter Development.Module)
find_package(pybind11 CONFIG REQUIRED)
find_package(nanobind CONFIG REQUIRED)
find_package(SWIG REQUIRED)
include(UseSWIG)

function(install_example target)
    install(TARGETS ${target}
        LIBRARY DESTINATION native_examples
        RUNTIME DESTINATION native_examples)
endfunction()

# Compile each .pyx into an importable CPython extension.
function(add_cython_example module source)
    set(generated "${CMAKE_CURRENT_BINARY_DIR}/${module}.c")
    add_custom_command(OUTPUT "${generated}"
        COMMAND Python::Interpreter -m cython -3 --depfile
            -o "${generated}" "${CMAKE_CURRENT_SOURCE_DIR}/${source}"
        DEPENDS "${source}"
        DEPFILE "${generated}.dep"
        VERBATIM)
    Python_add_library(${module} MODULE WITH_SOABI "${generated}" ${ARGN})
    install_example(${module})
endfunction()

# SWIG generates both the Python proxy and the extension that it imports.
function(add_swig_example module interface)
    set(proxy_dir "${CMAKE_CURRENT_BINARY_DIR}/${module}_proxy")
    set_source_files_properties("${interface}" PROPERTIES USE_SWIG_DEPENDENCIES TRUE)
    swig_add_library(${module} TYPE MODULE LANGUAGE python
        OUTPUT_DIR "${proxy_dir}" SOURCES "${interface}" ${ARGN})
    set_property(TARGET ${module} PROPERTY SWIG_USE_TARGET_INCLUDE_DIRECTORIES TRUE)
    target_link_libraries(${module} PRIVATE Python::Module)
    install_example(${module})
    install(FILES "${proxy_dir}/${module}.py" DESTINATION native_examples)
endfunction()

# CFFI opens a regular shared library, without linking it to CPython.
add_library(fibonacci SHARED core/fibonacci.c)
set_target_properties(fibonacci PROPERTIES WINDOWS_EXPORT_ALL_SYMBOLS ON)
install_example(fibonacci)
file(GENERATE OUTPUT "${CMAKE_CURRENT_BINARY_DIR}/cffi_fib.py"
    INPUT "${CMAKE_CURRENT_SOURCE_DIR}/bindings/cffi_fib.py.in")
install(FILES "${CMAKE_CURRENT_BINARY_DIR}/cffi_fib.py" DESTINATION native_examples)

add_cython_example(cython_fib bindings/cython_fib.pyx core/fibonacci.c)
target_include_directories(cython_fib PRIVATE core)
add_cython_example(cython_typed bindings/cython_typed.pyx)

add_swig_example(swig_fib bindings/swig_fib.i core/fibonacci.c core/metadata.c)
target_include_directories(swig_fib PRIVATE core)

# Both C++ bindings expose the same implementation and exception contract.
add_library(fibonacci_cpp STATIC core/fibonacci.cpp)
set_target_properties(fibonacci_cpp PROPERTIES POSITION_INDEPENDENT_CODE ON)
target_include_directories(fibonacci_cpp PUBLIC core)

pybind11_add_module(pybind_fib bindings/pybind_fib.cpp)
target_link_libraries(pybind_fib PRIVATE fibonacci_cpp)
install_example(pybind_fib)

nanobind_add_module(nanobind_fib bindings/nanobind_fib.cpp)
target_link_libraries(nanobind_fib PRIVATE fibonacci_cpp)
install_example(nanobind_fib)

include(labs.cmake)
