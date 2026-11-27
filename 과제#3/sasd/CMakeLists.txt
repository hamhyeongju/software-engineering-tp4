cmake_minimum_required(VERSION 3.20)
project(rvc_controller LANGUAGES C CXX)

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

option(ENABLE_COVERAGE "Instrument C code for coverage" OFF)

add_library(rvc_core STATIC
    src/sensor_input.c
    src/avoidance.c
    src/turn_timer.c
    src/driving_controller.c
    src/powerup.c
    src/actuator_output.c
    src/rvc_controller.c
)
target_include_directories(rvc_core PUBLIC include)
target_compile_options(rvc_core PRIVATE -Wall -Wextra -Wpedantic)
if(ENABLE_COVERAGE)
    target_compile_options(rvc_core PRIVATE --coverage -O0)
    target_link_options(rvc_core PUBLIC --coverage)
endif()

# Main: simulator back-end driver (stdin/stdout line protocol)
add_executable(rvc_main src/main.c)
target_link_libraries(rvc_main PRIVATE rvc_core)

enable_testing()
find_package(GTest REQUIRED)
add_executable(rvc_unit_tests tests/test_modules.cpp tests/test_controller.cpp)
target_link_libraries(rvc_unit_tests PRIVATE rvc_core GTest::gtest GTest::gtest_main)
include(GoogleTest)
gtest_discover_tests(rvc_unit_tests DISCOVERY_MODE PRE_TEST)

if(ENABLE_COVERAGE)
    find_program(GCOVR gcovr REQUIRED)
    add_custom_target(coverage
        COMMAND ${CMAKE_CTEST_COMMAND} --output-on-failure
        COMMAND ${CMAKE_COMMAND} -E make_directory ${CMAKE_SOURCE_DIR}/artifacts/Implementation/coverage
        COMMAND ${GCOVR} -r ${CMAKE_SOURCE_DIR} --filter ${CMAKE_SOURCE_DIR}/src/ --exclude ${CMAKE_SOURCE_DIR}/src/main.c
                --txt ${CMAKE_SOURCE_DIR}/artifacts/Implementation/coverage/coverage.txt
                --txt-metric branch
                --html-details ${CMAKE_SOURCE_DIR}/artifacts/Implementation/coverage/index.html
                --print-summary
        WORKING_DIRECTORY ${CMAKE_BINARY_DIR}
        DEPENDS rvc_unit_tests)
endif()
