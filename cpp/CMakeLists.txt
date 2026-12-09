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
    src/board.cpp
    src/candidates.cpp
    src/config.cpp
    src/constants.cpp
    src/evaluator.cpp
    src/move_ordering.cpp
    src/search.cpp
    src/evaluation.cpp
    src/alignments.cpp
    src/central_position.cpp
)

target_compile_options(ai_engine PRIVATE
    -Wall
    -Wextra
    -Werror
)
target_include_directories(ai_engine PRIVATE include)
