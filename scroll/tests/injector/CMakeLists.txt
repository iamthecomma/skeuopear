# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# R1F2 test aid (never shipped): a Qt generic plugin, loaded with QT_QPA_GENERIC_PLUGINS=r1f2inject, that feeds a
# scripted touchpad/wheel gesture through Qt's own input queue (QWindowSystemInterface) and records, per painted
# frame, where the content sits on screen. Same input for every style: stock Breeze, old Kvantum patch, ours.
cmake_minimum_required(VERSION 3.22)
project(r1f2inject LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_AUTOMOC ON)
find_package(Qt6 REQUIRED COMPONENTS Core Gui GuiPrivate Widgets Quick QuickWidgets)
qt_add_plugin(r1f2inject SHARED CLASS_NAME R1F2InjectPlugin inject.cpp)
target_link_libraries(r1f2inject PRIVATE Qt6::Core Qt6::Gui Qt6::GuiPrivate Qt6::Widgets Qt6::Quick Qt6::QuickWidgets)
set_target_properties(r1f2inject PROPERTIES LIBRARY_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/plugins/generic)
find_package(Qt6 REQUIRED COMPONENTS Qml QuickControls2)
add_executable(r1f2qml qmlrun.cpp)
target_link_libraries(r1f2qml PRIVATE Qt6::Widgets Qt6::Qml Qt6::QuickControls2)
