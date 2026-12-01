cmake_minimum_required(VERSION 3.15)

project(ai_engine LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

find_package(Python COMPONENTS Interpreter Development.Module REQUIRED)
find_package(pybind11 CONFIG REQUIRED)

pybind11_add_module(
    ai_engine
    bindings.cpp
    src/constants.cpp
    src/evaluation.cpp
    src/alignments.cpp
    src/captures.cpp
    src/central_position.cpp
)

target_include_directories(ai_engine PRIVATE include)
