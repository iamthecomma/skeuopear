# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# R3W: GTK 3 module libskeuopear-wheel-focus.so -> /usr/lib64/gtk-3.0/modules (GTK_MODULES=skeuopear-wheel-focus)
cmake_minimum_required(VERSION 3.22)
project(skeuopear-wheel-focus C)
find_package(PkgConfig REQUIRED)
pkg_check_modules(GTK3 REQUIRED IMPORTED_TARGET gtk+-3.0)
add_library(skeuopear-wheel-focus MODULE skeuopear-wheel-focus.c)
target_link_libraries(skeuopear-wheel-focus PRIVATE PkgConfig::GTK3)
target_compile_options(skeuopear-wheel-focus PRIVATE -Wall -Wextra)
install(TARGETS skeuopear-wheel-focus DESTINATION lib64/gtk-3.0/modules)
