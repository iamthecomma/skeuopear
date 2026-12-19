# SPDX-License-Identifier: GPL-3.0-or-later
# Mac Features (FEAT1): Skeuopear's own switches in one window, two columns (pack R2-10 "formato" C). Qt Widgets, drawn
# by the Skeuopear style like any app; reads and writes ~/.config/skeuopearrc live through KConfig (public API only).
cmake_minimum_required(VERSION 3.20)
project(skeuopear-features LANGUAGES CXX)

find_package(ECM 6.0 REQUIRED NO_MODULE)
set(CMAKE_MODULE_PATH ${ECM_MODULE_PATH})
include(KDEInstallDirs)
include(KDECMakeSettings)
include(KDECompilerSettings NO_POLICY_SCOPE)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)

find_package(Qt6 6.6 REQUIRED COMPONENTS Core Gui Widgets DBus)
find_package(KF6 6.0 REQUIRED COMPONENTS Config)

add_executable(skeuopear-features
    src/main.cpp
    src/featureswindow.cpp
    src/featureswindow.h
    src/imagestatus.cpp
    src/imagestatus.h)
target_link_libraries(skeuopear-features PRIVATE Qt6::Widgets Qt6::DBus KF6::ConfigCore)

install(TARGETS skeuopear-features ${KDE_INSTALL_TARGETS_DEFAULT_ARGS})
install(FILES data/org.skeuopear.features.desktop DESTINATION ${KDE_INSTALL_APPDIR})
