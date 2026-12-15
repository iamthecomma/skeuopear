# SPDX-License-Identifier: GPL-3.0-or-later
# skeuopear-desktop — our own desktop icons (Mac layout: column from the top right) + Quick Look on Space.
# Plasma's desktop keeps only the wallpaper. Public APIs only: Qt Widgets, KIO, KConfig, layer-shell-qt.
cmake_minimum_required(VERSION 3.20)
project(skeuopear-desktop VERSION 0.1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)

find_package(ECM 6.0 REQUIRED NO_MODULE)
list(APPEND CMAKE_MODULE_PATH ${ECM_MODULE_PATH})
find_package(Qt6 6.8 REQUIRED COMPONENTS Core Gui Widgets DBus)
find_package(KF6KIO 6.0 REQUIRED)
find_package(KF6Config 6.0 REQUIRED)
find_package(KF6CoreAddons 6.0 REQUIRED)
find_package(LayerShellQt REQUIRED)

qt_add_executable(skeuopear-desktop
    src/main.cpp
    src/desktopicons.cpp src/desktopicons.h
    src/quicklook.cpp src/quicklook.h
)
target_compile_definitions(skeuopear-desktop PRIVATE SKEUOPEAR_DESKTOP_VERSION="${PROJECT_VERSION}")
target_link_libraries(skeuopear-desktop PRIVATE
    Qt6::Core Qt6::Gui Qt6::Widgets Qt6::DBus
    KF6::KIOCore KF6::KIOGui KF6::KIOWidgets KF6::ConfigCore KF6::CoreAddons
    LayerShellQt::Interface)

install(TARGETS skeuopear-desktop RUNTIME DESTINATION bin)
