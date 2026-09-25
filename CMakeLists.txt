cmake_minimum_required(VERSION 3.20)
project(zlato2re LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

add_executable(trace_validate replay/trace_validate.cpp)
target_include_directories(trace_validate PRIVATE replay)
add_library(trace_recorder STATIC probe/trace_recorder.cpp)
target_include_directories(trace_recorder PUBLIC probe)
add_executable(recorder_smoke probe/recorder_smoke.cpp)
target_link_libraries(recorder_smoke PRIVATE trace_recorder)
target_include_directories(recorder_smoke PRIVATE probe)

# The in-process Win32/x86 probe is intentionally a separate build target.
# It must not impose x86 or Windows dependencies on this portable target.
