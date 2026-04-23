cmake_minimum_required(VERSION 3.16)
project(TexasSolverConsole CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_INCLUDE_CURRENT_DIR ON)
set(CMAKE_AUTOMOC OFF)

if(NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release)
endif()

set(CMAKE_CXX_FLAGS_RELEASE "-O2")

find_package(Qt5 REQUIRED COMPONENTS Core)
find_package(OpenMP REQUIRED)

include_directories(${CMAKE_SOURCE_DIR})

file(GLOB_RECURSE SOLVER_SOURCES
    src/*.cpp
)

add_executable(texassolver ${SOLVER_SOURCES})

target_link_libraries(texassolver
    PRIVATE
    Qt5::Core
    OpenMP::OpenMP_CXX
)
