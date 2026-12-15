# SPDX-License-Identifier: GPL-3.0-or-later
# skeuopear-keys — context-aware key remapper (ladder rung 3: our own program). evdev/uinput + focused app from KWin.
#   cmake -S . -B build && cmake --build build && ctest --test-dir build --output-on-failure   (or ./build/test_rules)
cmake_minimum_required(VERSION 3.20)
project(skeuopear-keys VERSION 0.1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)
include(GNUInstallDirs)

find_package(Qt6 6.8 REQUIRED COMPONENTS Core DBus)
find_package(PkgConfig REQUIRED)
pkg_check_modules(LIBEVDEV REQUIRED IMPORTED_TARGET libevdev)

# The daemon: device layer (main.cpp) + pure rules engine (rules.cpp).
qt_add_executable(skeuopear-keys src/main.cpp src/rules.cpp src/rules.h)
target_compile_definitions(skeuopear-keys PRIVATE
    SKK_VERSION="${PROJECT_VERSION}"
    SKK_SOURCE_DATA="${CMAKE_CURRENT_SOURCE_DIR}/data")
target_compile_options(skeuopear-keys PRIVATE -Wall -Wextra)
target_link_libraries(skeuopear-keys PRIVATE Qt6::Core Qt6::DBus PkgConfig::LIBEVDEV)

# The evidence: rules.cpp + the shipped data/rules.json, no devices, no D-Bus.
add_executable(test_rules tests/test_rules.cpp src/rules.cpp src/rules.h)
target_include_directories(test_rules PRIVATE src)
target_compile_definitions(test_rules PRIVATE SKK_RULES_JSON="${CMAKE_CURRENT_SOURCE_DIR}/data/rules.json")
target_compile_options(test_rules PRIVATE -Wall -Wextra)
target_link_libraries(test_rules PRIVATE Qt6::Core)

enable_testing()
add_test(NAME test_rules COMMAND test_rules)

install(TARGETS skeuopear-keys RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR})
install(FILES data/rules.json data/focus.js DESTINATION ${CMAKE_INSTALL_DATADIR}/skeuopear/keys)
install(FILES data/keys.conf DESTINATION ${CMAKE_INSTALL_FULL_SYSCONFDIR}/xdg/skeuopear)
install(FILES data/skeuopear-keys.service DESTINATION ${CMAKE_INSTALL_PREFIX}/lib/systemd/user)
install(FILES data/70-skeuopear-keys.rules DESTINATION ${CMAKE_INSTALL_PREFIX}/lib/udev/rules.d)
install(FILES data/uinput.conf DESTINATION ${CMAKE_INSTALL_PREFIX}/lib/modules-load.d RENAME skeuopear-uinput.conf)
