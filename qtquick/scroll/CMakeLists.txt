# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# org.kde.skeuopear.scroll: the Qt Quick front-end of the shared scroll core (ScrollHandler), used by our
# Qt Quick Controls style's ScrollView in place of Kirigami.WheelHandler (R1F spec §2.3)
cmake_minimum_required(VERSION 3.22)
project(skeuopearquickscroll LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_AUTOMOC ON)
find_package(Qt6 REQUIRED COMPONENTS Core Gui Qml Quick)
add_subdirectory(${CMAKE_CURRENT_LIST_DIR}/../../scroll ${CMAKE_BINARY_DIR}/skeuoscroll)
qt_add_qml_module(skeuopearquickscroll URI org.kde.skeuopear.scroll VERSION 1.0 PLUGIN_TARGET skeuopearquickscroll
  SOURCES scrollhandler.h scrollhandler.cpp wheelpolicy.h wheelpolicy.cpp OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/qml/org/kde/skeuopear/scroll)
target_link_libraries(skeuopearquickscroll PRIVATE Qt6::Quick skeuoscroll)
install(TARGETS skeuopearquickscroll DESTINATION lib64/qt6/qml/org/kde/skeuopear/scroll)
install(FILES ${CMAKE_BINARY_DIR}/qml/org/kde/skeuopear/scroll/qmldir DESTINATION lib64/qt6/qml/org/kde/skeuopear/scroll)
install(DIRECTORY ${CMAKE_CURRENT_LIST_DIR}/../style/org/kde/skeuopear/ DESTINATION lib64/qt6/qml/org/kde/skeuopear FILES_MATCHING PATTERN "*.qml" PATTERN "qmldir")
