# SPDX-License-Identifier: GPL-3.0-or-later
# KEYS1: menu shortcut labels that follow the Mac keys (style/src/skeuopearmackeys.cpp), no display needed.
#   cmake -S style/tests/mackeys -B build && cmake --build build && build/test_mackeys
# labels.txt = shell/keyremap's labelRules() of the shipped rules.json (SKK_LABELS_OUT=... test_rules regenerates it).
cmake_minimum_required(VERSION 3.20)
project(test_mackeys LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 20)
find_package(Qt6 REQUIRED COMPONENTS Gui)
add_executable(test_mackeys test_mackeys.cpp ../../src/skeuopearmackeys.cpp)
target_include_directories(test_mackeys PRIVATE ../../src)
target_compile_definitions(test_mackeys PRIVATE LABELS="${CMAKE_CURRENT_SOURCE_DIR}/labels.txt")
target_compile_options(test_mackeys PRIVATE -Wall -Wextra)
target_link_libraries(test_mackeys PRIVATE Qt6::Gui)
