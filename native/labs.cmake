find_package(ZLIB REQUIRED)

add_cython_example(integration labs/integration.pyx)
if(UNIX)
  target_link_libraries(integration PRIVATE m)
endif()

add_cython_example(buffer_codec labs/buffer_codec.pyx)
target_link_libraries(buffer_codec PRIVATE ZLIB::ZLIB)

set_source_files_properties(labs/vector_codec.i labs/callbacks.i PROPERTIES CPLUSPLUS ON)
add_swig_example(vector_codec labs/vector_codec.i labs/vector_codec.cpp)
target_include_directories(vector_codec PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}/labs")
target_link_libraries(vector_codec PRIVATE ZLIB::ZLIB)

add_swig_example(callbacks labs/callbacks.i)
target_include_directories(callbacks PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}/labs")
